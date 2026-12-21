#!/usr/bin/env python3
"""Build one editable four-second dolly shot. Blender 4.5 / bpy, no external assets."""

import sys
from math import atan, cos, exp, pi, sin, tau
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector

FRAMES = 96
rng = Random(831)
meshes = {}


def rgb(hex_color):
    return tuple((int(hex_color[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)


def group(name):
    collection = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(collection)
    return collection


def obj(name, data, collection, location=(0, 0, 0), parent=None):
    item = bpy.data.objects.new(name, data)
    collection.objects.link(item)
    item.parent, item.location = parent, location
    return item


def surface(name, points, faces, material, collection, parent=None, smooth=False):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    mesh.materials.append(material)
    if smooth:
        mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
    mesh.update()
    return obj(name, mesh, collection, parent=parent)


def grid(nx, ny, point, wrap=False):
    columns = nx if wrap else nx + 1
    points = [point(i / nx, j / ny) for j in range(ny + 1) for i in range(columns)]
    faces = []
    for j in range(ny):
        for i in range(nx):
            a, b = j * columns + i, j * columns + (i + 1) % columns
            faces.append((a, b, b + columns, a + columns))
    return points, faces


def rod(name, a, b, radius, material, collection, parent=None, taper=1, sides=12):
    # Share one cylinder mesh per profile and material, including the tapered pylons.
    key = (material.name, taper, sides)
    if key not in meshes:
        p, f = grid(
            sides,
            1,
            lambda u, v: (cos(u * tau) * (1 + v * (taper - 1)), sin(u * tau) * (1 + v * (taper - 1)), v),
            True,
        )
        f += [tuple(reversed(range(sides))), tuple(range(sides, 2 * sides))]
        mesh = meshes[key] = bpy.data.meshes.new(name)
        mesh.from_pydata(p, [], f)
        mesh.materials.append(material)
    item = obj(name, meshes[key], collection, a, parent)
    delta = Vector(b) - Vector(a)
    item.rotation_euler = delta.to_track_quat("Z", "Y").to_euler()
    item.scale = (radius, radius, delta.length)
    return item


def gradient(tree, socket, stops):
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1])
    for i, (at, color) in enumerate(stops):
        el = ramp.color_ramp.elements.new(at) if i else ramp.color_ramp.elements[0]
        el.position, el.color = at, rgb(color)
    tree.links.new(socket, ramp.inputs[0])
    return ramp.outputs[0]


def material(name, color, metal=0, glow=0, texture=None):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgb(color)
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgb(color)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = 0.77 - 0.44 * metal
    if glow:
        bsdf.inputs["Emission Color"].default_value = rgb(color)
        bsdf.inputs["Emission Strength"].default_value = glow
    if texture:
        scale, depth, stops = texture
        coords = tree.nodes.new("ShaderNodeNewGeometry")
        stretch = tree.nodes.new("ShaderNodeVectorMath")
        stretch.operation = "MULTIPLY"
        stretch.inputs[1].default_value = scale
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 1
        noise.inputs["Detail"].default_value = 5
        noise.inputs["Roughness"].default_value = 0.62
        tree.links.new(coords.outputs["Position"], stretch.inputs[0])
        tree.links.new(stretch.outputs[0], noise.inputs[0])
        tree.links.new(gradient(tree, noise.outputs[0], stops), bsdf.inputs["Base Color"])
        bump = tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.34
        bump.inputs["Distance"].default_value = depth
        tree.links.new(noise.outputs[0], bump.inputs["Height"])
        tree.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    # Depth haze for the beauty pass. Keep it off secondary rays.
    if name not in ("Cobalt", "Ice"):
        camera = tree.nodes.new("ShaderNodeCameraData")
        mist = tree.nodes.new("ShaderNodeMapRange")
        mist.clamp = True
        for slot, value in zip((1, 2, 3, 4), (13, 137, 0, 0.74)):
            mist.inputs[slot].default_value = value
        tree.links.new(camera.outputs["View Distance"], mist.inputs[0])
        layer = tree.nodes.new("ShaderNodeMath")
        layer.operation = "MULTIPLY"
        tree.links.new(mist.outputs[0], layer.inputs[0])
        tree.links.new(tree.nodes.new("ShaderNodeLightPath").outputs["Is Camera Ray"], layer.inputs[1])
        air = tree.nodes.new("ShaderNodeEmission")
        air.inputs["Color"].default_value = rgb("ffae84")
        combine = tree.nodes.new("ShaderNodeMixShader")
        tree.links.new(layer.outputs[0], combine.inputs[0])
        tree.links.new(bsdf.outputs[0], combine.inputs[1])
        tree.links.new(air.outputs[0], combine.inputs[2])
        tree.links.new(combine.outputs[0], tree.nodes.get("Material Output").inputs[0])
        mat.cycles.emission_sampling = "NONE"
    return mat


def terrain(x, y):
    # The wind flattens the route between two dune fields.
    x -= 6 * sin((y - 6) / 16) - 1
    ridge = 0.5 + 0.5 * sin(0.25 * y - 0.12 * x + 1.4 * sin(x * 0.19 + 0.013 * y))
    edge = 1 - exp(-((x / 13) ** 4))
    return (
        -0.32
        + 0.12 * sin(0.39 * y + x * 0.21)
        + 0.09 * sin(x * 0.86 - 0.12 * y)
        + edge * (5.5 * ridge**1.7 + 0.84 * sin(x * 0.5 + y * 0.05) + 1.25)
    )


def landscape():
    land = group("01 • Dunes")
    sand = material(
        "Copper sand",
        "d98553",
        texture=((1.95, 8.6, 3.25), 0.042, [(0.24, "b85a38"), (0.59, "e98d58"), (0.8, "f3b678")]),
    )
    p, f = grid(220, 240, lambda u, v: (x := 160 * u - 80, y := 150 * v - 40, terrain(x, y)))
    surface("Aeolian dunes", p, f, sand, land, smooth=True)
    rock = material(
        "Ferric sandstone",
        "8c4630",
        texture=(
            (1.2, 1.2, 7.8),
            0.18,
            [(0.25, "371e24"), (0.43, "984a32"), (0.58, "ba633f"), (0.74, "e18f5b")],
        ),
    )

    # A continuous vaulted passage, with different erosion along both faces.
    def vault(u, v):
        a, b = tau * u, pi * v
        layer = 0.22 * sin(108 * v + 2 * sin(a * 5)) + 0.2 * sin(43 * v - 3 * a)
        r = (
            4.7
            + 0.54 * cos(3 * a + 13 * v)
            + 0.34 * sin(7 * a + v * 19)
            + layer
            + 0.11 * sin(83 * a + 17 * v) * cos(235 * v - a * 16)
            + rng.uniform(-0.052, 0.052)
        )
        x = -3.95 + (11.7 + r * cos(a)) * cos(b) - 0.83 * sin(3 * b)
        z = -3 + (14.85 + (r - 1) * cos(a)) * sin(b) + 0.45 * cos(7 * b)
        return x, 0.8 * cos(2 * b) + 1.2 * r * sin(a), z

    surface("Strata • vaulted gate", *grid(84, 208, vault, True), rock, land, smooth=True)
    for row, (y0, tint, width) in enumerate(((90, "ac6453", 13), (125, "d99065", 24))):
        stone = material("Buttes in haze", tint, glow=0.24 + row * 0.3)
        for n in range(19):
            x, y = rng.uniform(-120, 120), y0 + rng.uniform(-22, 18)
            h = rng.uniform(6, 26) * (0.22 if abs(x) < 28 else 1)
            seed = rng.random() * 11

            def mesa(u, v, width=width, seed=seed, x=x, y=y, h=h):
                a = u * tau
                r = (
                    width
                    * (1 + 0.11 * cos(5 * a + seed) + 0.18 * sin(3 * a + v))
                    * (
                        0.47 * (1 - v) ** 5
                        + 0.52
                        - 0.27 * v
                        + 0.04 * sin(27 * v)
                        + 0.018 * cos(73 * v + 2 * a)
                    )
                )
                return x + r * cos(a), y + r * sin(a), -6 + (h + 6) * v + 0.55 * sin(5 * a + seed)

            pts, faces = grid(32, 26, mesa, True)
            faces.append(tuple(range(len(pts) - 24, len(pts))))
            surface("Mesa", pts, faces, stone, land, smooth=True)


def beacons(alloy, gold, light):
    port = group("02 • Pilot station")
    # Both towers lie on the same sightline at the opening. Neither is animated.
    for index, (x, y, height) in enumerate(((7, 47, 12.4), (14.6, 75, 11.8))):
        name = ("Near", "Far")[index]
        z0 = terrain(x, y)
        anchor = obj(name, None, port, (x, y, z0))

        def post(x0, y0, z, x1, y1, top, radius, mat, taper=1, anchor=anchor, name=name):
            return rod("Pilot " + name, (x0, y0, z), (x1, y1, top), radius, mat, port, anchor, taper, 8)

        post(0, 0, -2, 0, 0, height, 1.22, alloy, 0.28)
        post(0, 0, height, 0, 0, height + 1.65, 0.085, gold, 0.31)
        # Thin galleries behind the heavy buttresses establish scale.
        for j in range(1, 24):
            z = j * height / 25
            radius = 1.17 - 0.85 * z / height
            post(0, 0, z, 0, 0, z + 0.042, radius, gold)
        for level in (0.12, 0.32, 0.53, 0.74, 0.94):
            z, rad = height * level, 1.32 - level * 0.9
            post(0, 0, z, 0, 0, z + 0.27, rad, gold, 0.94)
            post(0, 0, z + 0.27, 0, 0, z + 0.39, rad * 0.92, light)
        for k in range(6):
            a = k / 6 * tau
            c, s = cos(a), sin(a)
            post(2.2 * c, 2.2 * s, -1.6, 0.41 * c, 0.41 * s, height + 0.75, 0.31, alloy, 0.2)
            foot = terrain(x + 3.8 * c, y + 3.8 * s) - z0 - 0.28
            post(3.8 * c, 3.8 * s, foot, 0.41 * c, 0.41 * s, height * 0.91, 0.028, gold)
            post(0.43 * c, 0.43 * s, height - 1, 0.45 * c, 0.45 * s, height + 0.18, 0.051, light)


def skiff(alloy, gold, light):
    vessel = group("03 • Windrunner")
    body = obj("Skiff", None, vessel)
    silk = material("Ivory silk", "fff3d3", glow=0.12)
    silk.node_tree.nodes.get("Principled BSDF").inputs["Sheen Weight"].default_value = 0.47
    red = material("Vermilion selvedge", "c33f20", glow=0.07)
    parent = body

    def pole(a, b, radius, mat, taper=1):
        return rod("Rigging", a, b, radius, mat, vessel, parent, taper)

    # Keel, runners and a pair of outrigger struts.
    def hull(u, v):
        a, beam = u * tau, 0.32 + 0.28 * sin(v * pi) - 0.27 * v
        return beam * cos(a), v * 3.55 - 1.47, 0.32 + 0.42 * v**3 + 0.245 * sin(a)

    surface("Keel", *grid(24, 32, hull, True), alloy, vessel, body, True)
    for y, radius, mat in (
        (-1.5, 0.24, gold),
        (-1.58, 0.212, alloy),
        (-1.61, 0.157, light),
        (-1.65, 0.14, alloy),
        (-1.66, 0.068, light),
    ):
        pole((0, y, 0.32), (0, y + 0.11, 0.32), radius, mat)
    for side in (0, 0.5):
        for v in range(12):
            pole(hull(side, v / 12), hull(side, (v + 1) / 12), 0.026, gold)
    pole((0, -1.39, 0.58), (0, -0.14, 0.63), 0.075, gold)
    stays = []
    for sign in (-1, 1):
        x = sign * 0.91
        pole((x, -1.32, 0.08), (x, -0.49, 0.08), 0.073, alloy)
        pole((x, -1.34, 0.08), (x, -1.32, 0.08), 0.049, light)
        pole((x, -1.28, 0.07), (x, 1.02, 0.06), 0.057, gold)
        pole((x, 1.02, 0.06), (x, 1.4, 0.22), 0.057, gold, 0.1)
        for y in (-0.78, 0.61):
            pole((0, y, 0.31), (x, y - 0.26, 0.1), 0.058, gold, 0.45)
        stays.append(pole((x, -0.96, 0.12), (0, 0.24, 3.68), 0.009, gold))
    rig = obj("Gimbal", None, vessel, parent=body)
    parent = rig
    pole((0, 0, 0.32), (0, 0.26, 3.95), 0.047, alloy, 0.37)

    def seam(edge, thickness):
        # Follow every vertex on the cloth instead of cutting across its folds.
        curve = bpy.data.curves.new("Panel seam", "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth, curve.bevel_resolution = thickness, 1
        line = curve.splines.new("POLY")
        line.points.add(len(edge) - 1)
        for p, (x, y, z) in zip(line.points, edge):
            p.co = (x, y - 0.008, z, 1)
        curve.materials.append(gold)
        obj("Seam", curve, vessel, parent=rig)

    for sign, width in ((-1, 1.1), (1, 1.76)):

        def sheet(u, v, sign=sign, width=width):
            notch = max(0, 1 - abs(v - 0.4) * 23) * 0.12 if sign == 1 else 0
            x = sign * u * width * (1 - 0.995 * v) ** 0.83 * (1 - notch)
            z = 0.53 + 3.2 * v + u * (1 - v) * (0.17 if sign == 1 else 0.51)
            y = 0.07 * z + (1 - v) * (
                -0.8 * u + 0.52 * sin(pi * u) + (0.012 * sin(65 * v) + 0.024 * sin(v * 23)) * u
            )
            return x, y, z

        points, faces = grid(24, 40, sheet)
        wing = surface("Sail", points, faces, silk, vessel, rig, smooth=True)
        wing.data.materials.append(red)
        for face in wing.data.polygons:
            j, i = divmod(face.index, 24)
            face.material_index = int(j in (2, 3, 7, 35, 36, 37) or i == 23)
        pole(sheet(0, 0), sheet(1, 0), 0.017, gold)
        for j in (9, 18, 28):
            seam(points[j * 25 : (j + 1) * 25], 0.007)
        for i in (6, 12, 18):
            seam(points[i::25], 0.004)
        if sign == 1:
            for radius in (0.165, 0.12):

                def badge(a, radius=radius, sheet=sheet):
                    p = Vector(sheet(0.52 + radius * cos(a), 0.35 + radius * 0.40 * sin(a)))
                    p.y -= 0.012
                    return p

                for k in range(24):
                    pole(badge(tau * k / 24), badge(tau * (k + 1) / 24), 0.015, red)
    return body, rig, stays


def sky(scene):
    lights = group("04 • Dusk")
    world = scene.world = bpy.data.worlds.new("Apricot hour")
    world.use_nodes = True
    world.cycles.sampling_method = "MANUAL"
    world.cycles.sample_map_resolution = 128
    tree = world.node_tree
    coords = tree.nodes.new("ShaderNodeTexCoord")
    elevation = tree.nodes.new("ShaderNodeVectorMath")
    elevation.operation = "DOT_PRODUCT"
    elevation.inputs[1].default_value = (0, 0, 2.05)
    tree.links.new(coords.outputs["Generated"], elevation.inputs[0])
    color = gradient(
        tree,
        elevation.outputs["Value"],
        [(0, "ffd495"), (0.21, "fb9762"), (0.46, "6a729b"), (0.82, "112546"), (1, "060e24")],
    )
    mix = tree.nodes.new("ShaderNodeMixRGB")
    mix.inputs[1].default_value = rgb("6386b3")
    tree.links.new(tree.nodes.new("ShaderNodeLightPath").outputs["Is Camera Ray"], mix.inputs[0])
    sunward = tree.nodes.new("ShaderNodeVectorMath")
    sunward.operation = "DOT_PRODUCT"
    sunward.inputs[1].default_value = Vector((-0.46, 1.0, 0.108)).normalized()
    tree.links.new(coords.outputs["Generated"], sunward.inputs[0])
    for power, gain in ((24, 1.45), (340, 3.2), (6000, 5.8)):
        beam = tree.nodes.new("ShaderNodeMath")
        beam.operation, beam.use_clamp = "POWER", True
        beam.inputs[1].default_value = power
        tree.links.new(sunward.outputs["Value"], beam.inputs[0])
        blend = tree.nodes.new("ShaderNodeMixRGB")
        blend.blend_type = "ADD"
        blend.inputs[2].default_value = (gain, gain * 0.47, gain * 0.15, 1)
        tree.links.new(beam.outputs[0], blend.inputs[0])
        tree.links.new(color, blend.inputs[1])
        color = blend.outputs[0]
    tree.links.new(color, mix.inputs[2])
    tree.links.new(mix.outputs[0], tree.nodes["Background"].inputs[0])
    tree.nodes["Background"].inputs[1].default_value = 1.15
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy, sun.angle, sun.color = 7.4, 0.051, (1.0, 0.63, 0.36)
    obj("Sun", sun, lights).rotation_euler = (
        Vector((0.64, -0.72, -0.28)).to_track_quat("-Z", "Y").to_euler()
    )
    blue = material(
        "Cobalt",
        "316ba2",
        glow=0.08,
        texture=(
            (0.0028, 0.0028, 0.22),
            0.02,
            [(0.18, "152043"), (0.45, "224273"), (0.58, "448ac5"), (0.85, "ccedff")],
        ),
    )
    globe = obj("Planet axis", None, lights, (358, 1010, 258))
    globe.rotation_euler = (0.07, -0.25, 0)
    space = blue.node_tree
    normal = space.nodes.new("ShaderNodeNewGeometry")
    limb = space.nodes.new("ShaderNodeVectorMath")
    limb.operation = "DOT_PRODUCT"
    space.links.new(normal.outputs["Normal"], limb.inputs[0])
    space.links.new(normal.outputs["Incoming"], limb.inputs[1])
    rim = gradient(
        space, limb.outputs["Value"], [(0, "c4f3ff"), (0.13, "41bdf9"), (0.43, "22568e"), (1, "192a54")]
    )
    shader = space.nodes.get("Principled BSDF")
    space.links.new(rim, shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = 0.8
    # The lower limb is seen through more airborne dust than the zenith.
    height = space.nodes.new("ShaderNodeSeparateXYZ")
    space.links.new(normal.outputs["Position"], height.inputs[0])
    veil = space.nodes.new("ShaderNodeMapRange")
    for slot, value in zip((1, 2, 3, 4), (95, 309, 0.69, 0.02)):
        veil.inputs[slot].default_value = value
    space.links.new(height.outputs["Z"], veil.inputs[0])
    haze = space.nodes.new("ShaderNodeEmission")
    haze.inputs["Color"].default_value = rgb("dea69e")
    layers = space.nodes.new("ShaderNodeMixShader")
    space.links.new(veil.outputs[0], layers.inputs[0])
    space.links.new(shader.outputs[0], layers.inputs[1])
    space.links.new(haze.outputs[0], layers.inputs[2])
    space.links.new(layers.outputs[0], space.nodes.get("Material Output").inputs[0])
    blue.cycles.emission_sampling = "NONE"

    def sphere(u, v):
        a, b = tau * u, pi * (v - 0.5)
        return 158 * cos(a) * cos(b), 158 * sin(a) * cos(b), 158 * sin(b)

    planet = surface("Cobalt", *grid(96, 56, sphere, True), blue, lights, globe, smooth=True)
    planet.visible_shadow = False
    rings = material("Ice", "a2bddc", glow=0.23)
    for a, b in [(202, 204), (208, 224), (225, 227), (235, 237), (244, 245)]:

        def band(u, v, a=a, b=b):
            r = a * (1 - v) + b * v
            return r * cos(tau * u), -r * sin(tau * u), 0

        ring = surface("Ice ring", *grid(144, 1, band, True), rings, lights, globe)
        ring.visible_shadow = False


def course(t):
    return -10.7 + 23 * t - 7.3 * t * t, -13 + 46 * t


def wake():
    # Ballistic grains detach from the two runners. One mesh, baked per frame.
    sand = material("Spray", "ffbc77", glow=0.48)
    particles = [
        (
            rng.choice((-1, 1)),
            rng.random(),
            rng.uniform(0.29, 0.74),
            rng.uniform(0.19, 1.5),
            rng.uniform(0.004, 0.021),
        )
        for _ in range(250)
    ]

    def positions(t):
        for side, offset, lifetime, drift, width in particles:
            travel_seconds = (FRAMES - 1) / 24
            age = (travel_seconds * t + offset) % lifetime
            start = t - age / travel_seconds
            x, y = course(start)
            yaw = -atan((23 - 14.6 * start) / 46)
            x += side * (0.91 * cos(yaw) + age * drift) + 1.2 * sin(yaw)
            y += side * 0.91 * sin(yaw) - 1.2 * cos(yaw) + age * 2
            z = terrain(x, y) + 0.05 + 4.9 * age * (lifetime - age)
            size = width * sin(pi * age / lifetime)
            yield x - size, y, z
            yield x, y - size * 3, z + size
            yield x + size, y, z - size

    faces = [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(particles))]
    flecks = surface("Spindrift", list(positions(0)), faces, sand, group("06 • Wake"))
    for k in range(FRAMES):
        shape = flecks.shape_key_add(name=f"t{k:03}", from_mix=False)
        keys = flecks.data.shape_keys
        keys.use_relative = False
        shape.interpolation = "KEY_LINEAR"
        for p, xyz in zip(shape.data, positions(k / (FRAMES - 1))):
            p.co = xyz
        keys.eval_time = shape.frame
        keys.keyframe_insert("eval_time", frame=k + 1)


def dolly(scene, vessel):
    body, rig, stays = vessel
    photography = group("05 • Photography")
    lens = bpy.data.cameras.new("25 mm")
    lens.lens, lens.clip_end = 25, 2200
    camera = scene.camera = obj("Follow", lens, photography)
    # Compare the reveal, the sail's heel and the runner's contact on one clock.
    for name, mm, eye, target in (
        ("SailCam", 34, (-4.2, -7.0, 2.2), (0, 0, 1.9)),
        ("RunnerCam", 48, (2.85, -2.8, 0.85), (1.2, 0.05, 0.19)),
    ):
        optics = bpy.data.cameras.new(name)
        optics.lens, optics.clip_end = mm, 2200
        alt = obj(name, optics, photography, eye, body)
        alt.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    for frame in range(1, FRAMES + 1):
        t = (frame - 1) / (FRAMES - 1)
        x, y = course(t)
        body.location = (x, y, terrain(x, y) + 0.125)
        body.rotation_euler = (
            0.019 * sin(18 * t),
            -0.024 + 0.021 * sin(7 * t),
            -atan((23 - 14.6 * t) / 46),
        )
        # Pitch and bank the runners with the local slope.
        yaw = body.rotation_euler.z
        dx = (terrain(x + 0.85, y) - terrain(x - 0.85, y)) / 1.7
        dy = (terrain(x, y + 1) - terrain(x, y - 1)) / 2
        body.rotation_euler.x += atan(dy * cos(yaw) - dx * sin(yaw))
        body.rotation_euler.y -= atan(dx * cos(yaw) + dy * sin(yaw))
        rig.rotation_euler = (0, -0.15 + 0.12 * sin(7 * t) + 0.02 * sin(22 * t), 0.14 * cos(8 * t))
        rig.keyframe_insert(data_path="rotation_euler", frame=frame)
        tip = rig.rotation_euler.to_matrix() @ Vector((0, 0.24, 3.68))
        for stay in stays:
            delta = tip - stay.location
            stay.rotation_euler = delta.to_track_quat("Z", "Y").to_euler()
            stay.scale.z = delta.length
            stay.keyframe_insert(data_path="rotation_euler", frame=frame)
            stay.keyframe_insert(data_path="scale", frame=frame)
        turn = t * t * (3 - 2 * t)
        camera.location = (-12 + 21 * t, -23 + 44 * t, 1.96 - 0.68 * sin(pi * t) + 0.13 * t * t)
        camera.rotation_euler = (
            pi / 2 + 0.052 + 0.076 * turn,
            0.038 * sin(tau * t),
            -atan(0.34 - 0.34 * turn),
        )
        for item in (body, camera):
            item.keyframe_insert(data_path="location", frame=frame)
            item.keyframe_insert(data_path="rotation_euler", frame=frame)


def main(path):
    if path.exists() or path.suffix.lower() != ".blend":
        raise ValueError("choose a new .blend path")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end, scene.render.fps = 1, FRAMES, 24
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.render.resolution_percentage = 100
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.max_bounces = 24, 3
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    alloy = material("Blue steel", "27364a", 0.68)
    gold = material("Bronze", "dda155", 0.65)
    light = material("Pilot lights", "ffaf51", glow=6)
    landscape()
    beacons(alloy, gold, light)
    sky(scene)
    dolly(scene, skiff(alloy, gold, light))
    wake()
    scene.frame_set(1)
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(path.resolve()), compress=True)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: harbor.py <new.blend>")
    main(Path(sys.argv[1]))
