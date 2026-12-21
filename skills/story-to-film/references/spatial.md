# 三维试镜

先写一句观众能从运动中看见的变化。比如《赤沙港》穿出岩拱时，观众会发现远处的一座塔其实是两座。把两座塔放在同一条初始视线上，固定坐标，横移摄影机。用侧视或俯视确认空间关系，再用主镜头判断揭晓的时机。

## 搭景和取舍

- 遇到绕拍、穿越、反射、接触或需要反复回访的地点，先建能换机位的空间。把前景遮挡、主体动作和远方目标放在同一尺度下，标出世界原点、上方向、主体尺寸、运动路径和接触面。产品实操和文字仍用原有流程。
- 先用简单体块找构图。环境、可动主体、灯光和摄影机分组。相同物件共用网格和材质。主体的运动与摄影机分开调整。受力和惯性要落在接触点上。模拟先缓存，外部资产打包或保留可迁移的相对路径。
- 让相机试两条路径。固定同一声轨、时长和故事落点，分别观察前景扫过的速度、遮挡发生的时刻和重新看清主体的时间。要靠挪动静物才能交代方位时，先调整机位。若平面设计已能直接表达动作，沿用矢量或着色器。
- 本例用米和 Z 轴向上。船沿 Y 轴前进。两座塔、沙丘和岩拱共享同一世界。换题时先换空间关系和事件，再决定是否借用沙地、帆船和星球的造型。

## 在独立工程试跑

制作新片时直接使用自己的单镜头 `.blend`。需要可改编的示例时，复制[赤沙港三维镜头](../assets/spatial/harbor.py)到工作区，改副本。示例只拍原分镜的第 3 镜，共 96 帧。工具不调用外部服务或写回源工程。

以下命令在新的项目目录执行。`SKILL_DIR` 指向本 Skill 的目录。可复用带 [Blender 4.5 Python 模块](https://pypi.org/project/bpy/4.5.18/)、Pillow 和 NumPy 的 Python 3.11 环境。连续片段还需要 FFmpeg，复查需要 FFprobe。

```bash
S="$SKILL_DIR/scripts"
uv venv --python 3.11 .venv
P=".venv/bin/python"
uv pip install --python "$P" 'bpy==4.5.*' 'numpy<2' 'pillow>=10.1'
cp "$SKILL_DIR/assets/spatial/harbor.py" build.py
"$P" build.py shot.blend
```

给每次输出使用新目录。下面帧号以 `.blend` 时间线的第一帧为 0，结束帧不计入片段。默认取首、中、末三帧。只对单个动作使用下面的四步，按上一轮结果决定是否继续。

### 1. 检查遮挡和接触

```bash
"$P" "$S/spatial.py" shot.blend views angles --target Skiff --span 19 --section 4.6 --at 0 27 50 95
```

查看 `views-01.png`。每行在同一时刻拍主机位、沿 X 轴看向主体的侧视和沿 Z 轴向下的俯视。后两列跟随 `--target` 指向的物体原点或空物体，`--span` 是可见宽度。优先看无遮挡的全景。前景挡住目标时再用 `--section` 指定目标前后各保留多深的剖面，标有 SECTION 的画面会裁开遮挡物。切片仅用于检查，主机位保持原样。近距离检查穿模时缩小范围，涉及碰撞再检查实际几何间距。

### 比较同一动作的三种景别

侧面和俯视用来验几何。决定用哪一镜时，另选摄影机。示例工程里有跟随全景 `Follow`、看帆面倾斜的中景 `SailCam`、贴着船底看滑橇的特写 `RunnerCam`。三者用同一份物体动画。自己的工程换成三台实际相机的名字，依次放全景、中景和特写。

```bash
"$P" "$S/spatial.py" shot.blend coverage framing --cameras Follow SailCam RunnerCam --at 0 27 50 82
"$P" "$S/spatial.py" shot.blend look lighting --cameras Follow SailCam RunnerCam --at 0 27 50 82
```

先看 `framing/views-01.png` 的构图，选少数关键时刻再用第二条命令看同机位的光影。每排保持帧号一致。画面从左到右分别回答身在何处、主体怎样变化、哪个细节让人相信。若只想看一台，给 `layout`、`look` 或 `final` 加 `--camera SailCam`。不加则使用工程主摄影机。

这段戏留跟随全景。帆船比机位先出洞，近处岩壁移开，远塔才一分为二。第 27 帧若切到船底，会错过物体穿门和摄影机穿门的时间差。需要表现沙地阻力时，才试更低的机位。横移、推近和变焦分别改变什么关系，先用低清连续运动验证。实拍、着色器和其他三维工具用同一时刻的三个实拍或独立渲染视点比，数码裁切只用于测试画幅。

### 2. 连续看运动

```bash
"$P" "$S/spatial.py" shot.blend layout blocking --range 0 96
"$P" "$S/review.py" blocking/shot.mp4 --out blocking/check --edit blocking/edit.json --silent --at 26f 27f 28f 49f 50f 51f
```

Workbench 快速渲染，短边上限 360。用原速度看完整走位，逐帧复查入画、接触和出画前后。本例以 Y = 0 为通道检查线。船在第 27 帧越线，摄影机在第 50 帧跟上。改路径后重新定位这两个时刻。遮住片名仍能看清相同的船、塔和方向，才进入光影阶段。

用随包[镜头表](../assets/spatial/harbor-edit.json)试一次无旁白[导演审片](screening.md)。此表对应上面的完整 96 帧跟随镜头，在其他帧段使用实际生成的 `edit.json`。

```bash
cp "$SKILL_DIR/assets/spatial/harbor-edit.json" blocking/intent.json
"$P" "$S/review.py" blocking/shot.mp4 --edit blocking/intent.json --silent --director --blind --out blocking/screen
```

### 3. 试光色

```bash
"$P" "$S/spatial.py" shot.blend look light --at 0 39 65 95
```

Cycles 短边上限 540，最多 6 个采样。选阴影、逆光、遮挡最重和细节最密的帧，看光源方向、接触阴影、反射、材质纹理与远近层次。对可疑处按 `--range 38 43` 渲染连续五帧，区分材质闪烁和单帧噪点。若构图有问题就回到走位步骤。

### 4. 核对精渲

```bash
"$P" "$S/spatial.py" shot.blend final proof --at 39 95
```

Cycles 按工程原尺寸和采样设置输出 16 位 RGB PNG。用同机位对照试光和精渲，100% 检查细线、边缘、降噪、拖影。确认目标尺寸的代表帧有可见改善后，再把 `--at` 换成需要的 `--range`，用新的输出目录，只补算改变的部分。记录帧耗时和磁盘用量，按实测估算总量，若目标是 4K，先确认 1080p 整片，再提高分辨率。

## 衔接剪辑和资源管理

- 在 `render.json` 看实际帧号、摄影机位置、尺寸、帧率、设备与渲染耗时。同一次 Cycles 渲染复用场景数据。先用一个进程测最重的一帧与后续几帧，观察内存峰值。CPU 默认至多 4 个渲染线程，可用 `--threads 2` 限制。Apple 芯片可在 `look` 和 `final` 试 `--gpu METAL`。先验证设备可用、画面一致和内存余量，再用于长片段。
- `--range` 保留逐帧 PNG，同时生成无声 `shot.mp4` 和从 0 起算的 `edit.json`。接入[剪辑和验片](tools.md)时，先把对应时段的原声或配乐对齐到片段起点。切进原片后连同前后镜头检查走位、光向和声点。保留源工程、可编辑脚本与必要的成片。
- 工具针对单一活动摄影机、方形像素、普通 SDR 和不透明场景。它跳过视频序列编辑器和合成节点。相机切换先拆镜头，透明图层、合成特效和 HDR 按原工程单独输出。Workbench 需要可用的图形环境，无法渲染时改用低采样 Cycles 试拍，并说明替代范围。

关于资产复用、换角度复查和分级试渲的实践，可读数字生命卡兹克的[圆明园制作复盘](https://mp.weixin.qq.com/s/S6P9gXTWy1r9B7qc46KfTQ)。
