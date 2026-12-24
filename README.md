# story-to-film: make films with AI and code

<p align="center">
  <a href="README_CN.md"><strong>简体中文</strong></a> ·
  <a href="https://github.com/addsumtech/story-to-film/releases/latest"><strong>Latest release</strong></a> ·
  <a href="CHANGELOG.md#english"><strong>Changelog</strong></a>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-e0ac45" alt="MIT"></a>
  <a href="#motion-gallery"><img src="https://img.shields.io/badge/Motion-18-14665e" alt="18 motion graphics"></a>
  <a href="#reusable-scenes"><img src="https://img.shields.io/badge/Scenes-11-27557a" alt="11 scene projects"></a>
  <a href="#showcase"><img src="https://img.shields.io/badge/4K-5_min-8a4e34" alt="4K film, 5 minutes"></a>
</p>

<p align="center"><sub>Free and open source, built by <a href="https://addsumtech.com/"><strong>Addsum</strong></a></sub></p>

story-to-film is an open-source AI skill for directing short films in code. Bring a story, a product, or your own footage.

Test one key shot first, refine framing, light, and timing, then build the cut. You get a finished film and a project you can keep editing.

<p align="center">
  <a href="#install"><strong>Install</strong></a> ·
  <a href="#showcase"><strong>Film</strong></a> ·
  <a href="#motion-gallery"><strong>Motion</strong></a> ·
  <a href="#reusable-scenes"><strong>Scenes</strong></a> ·
  <a href="#directors-library"><strong>Library</strong></a> ·
  <a href="#standalone-tools"><strong>Tools</strong></a>
</p>

<p align="center">
  <a href="https://github.com/addsumtech/story-to-film/releases/download/showcase/one-day-en.mp4" title="Download the 4K film in English · 1.88 GB"><img src="showcase/dawn-en.jpg" width="900" alt="Five Thousand Years in a Single Day, the sun rising over a mountain valley"></a>
</p>

<p align="center">
  <sub>Five Thousand Years in a Single Day · 5 min · 3840 × 1728</sub><br>
  <a href="https://github.com/addsumtech/story-to-film/releases/download/showcase/one-day-en.mp4"><strong>Download 4K in English · 1.88 GB</strong></a> ·
  <a href="showcase/README.md"><strong>Shot studies</strong></a>
</p>

## Install

Use an AI coding assistant that can read and write project files and run terminal commands. With Node.js and `npx`, install the current skill from `main`.

```sh
npx skills add addsumtech/story-to-film
```

In a new session, start with one test shot.

```text
Use story-to-film for a 20-second farewell at night.
A train pulls away from the platform.
Only as the last window passes do we see the passenger inside,
side by side with the reflection of the person on the platform.
All we hear is the sound of the wheels.
Show me that last shot first.
```

Next, adjust the timing.

```text
Keep the camera and lighting where they are.
Let the reflection appear half a second later.
Play the two versions back to back.
```

Once that shot works, build the rest of the film around it. Manual installation and the optional local tools for editing, 3D rendering, or narration are listed below.

<details>
<summary>Manual installation and requirements</summary>

To install the original v1.0.0 release, [download the standalone ZIP](https://github.com/addsumtech/story-to-film/releases/download/v1.0.0/story-to-film.zip), extract it, and copy the entire `story-to-film` folder into your assistant’s skills directory. For the latest files on `main`, copy [skills/story-to-film](skills/story-to-film/) with [SKILL.md](skills/story-to-film/SKILL.md) and all its supporting files.

**Tools**　A modern browser is enough to preview motion graphics. For editing and review, have Python 3.10+, FFmpeg, FFprobe, NumPy, and Pillow available. See the [Blender setup](skills/story-to-film/references/spatial.md) for 3D camera tests. Metal scenes require a Mac with Metal support. Renderers and speech models are installed separately.

</details>

> The internal production guides and gallery controls are mostly in Simplified Chinese. The [gallery walkthrough](#motion-gallery) pairs each control with its English translation.

## Showcase

Two sunrises anchor *Five Thousand Years in a Single Day*, folding Chinese civilization into one day. The first breaks between Taosi’s rammed-earth pillars. Near the end, the second echoes that framing through a space station window.

In the rough cut, as the camera swept down a Chang’an avenue, passersby at the edges switched places. To fix those three seconds, we assigned a consistent person, outfit, gait, and speed to 194 paths in code, including those offscreen.

The film runs 5 minutes, with 69 custom 3D shots at 3840 × 1728, and downloads separately.

<table>
  <tr>
    <td align="center" width="50%">
      <a href="showcase/README.md#0036give-the-light-a-way-in"><img src="showcase/opening-en.jpg" alt="Give the light a way in"></a><br>
      00:36 · <a href="showcase/README.md#0036give-the-light-a-way-in"><strong>Taosi</strong></a>
    </td>
    <td align="center" width="50%">
      <a href="showcase/README.md#0218three-seconds-over-changan"><img src="showcase/avenue-en.jpg" alt="Three seconds over Chang’an"></a><br>
      02:18 · <a href="showcase/README.md#0218three-seconds-over-changan"><strong>Chang’an</strong></a>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <a href="showcase/README.md#0350a-porcelain-bowl"><img src="showcase/bowl-en.jpg" alt="A porcelain bowl"></a><br>
      03:50 · <a href="showcase/README.md#0350a-porcelain-bowl"><strong>The bowl</strong></a>
    </td>
    <td align="center" width="50%">
      <a href="showcase/README.md#0448waiting-for-dawn-somewhere-else"><img src="showcase/closing-en.jpg" alt="Waiting for dawn somewhere else"></a><br>
      04:48 · <a href="showcase/README.md#0448waiting-for-dawn-somewhere-else"><strong>In orbit</strong></a>
    </td>
  </tr>
</table>

<p align="center">
  <a href="https://github.com/addsumtech/story-to-film/releases/download/showcase/one-day-en.mp4"><strong>Download 4K in English · 1.88 GB</strong></a> ·
  <a href="showcase/README.md"><strong>Shot studies</strong></a>
</p>

## Direct a scene

Start with what the audience feels and give the camera something to follow.

> Keep the space tight at first. Let us hear the wind before we see the sky. Follow a white sail out of the cave mouth until the landscape fills the frame.

Test that reveal first, then build the surrounding shots around it. Music-led pieces work without narration. For a demo or an explanation, time the key action to the spoken word.

- [The painter and the figure in the painting](skills/story-to-film/references/directors/response.md) follows a red brushstroke into a landscape and back to the painter in 45 seconds.
- [Three framings of the same moment](skills/story-to-film/references/spatial.md) compares wide, medium, and close shots from *Red Sand Harbor*. Look at what the viewer loses when the camera moves closer.
- [Review the cut](skills/story-to-film/references/screening.md) to compare lighting across shots, check actions against dialogue, and create a silent screening for someone who hasn’t read the script. The local review tools also flag motion artifacts for a closer look.

### Other ways to use the skill

- **Study a reference.** “Use `story-to-film` to break down this ad. Check the on-screen prompts against timecodes. Explain the shots, pacing, pauses, and assets. Distinguish what you can see from what you infer. Give me a new prompt and stop there.”
- **Adapt a transition.** “Show me the one transition worth studying in this reference. Use it in a short product film with Chinese on-screen text and music only. Use my screen recording and hold on the result long enough to read it.”
- **Edit location footage.** “Cut these clips into a city portrait that makes someone overseas want to visit.”
- **Recut an old film.** “Keep the one shot that still moves you. Rethink the rest.”

For a product that works across platforms, [keep the focus on the product](skills/story-to-film/references/launch.md#区分产品和演示环境). Leave incidental tool names out of the frame. Keep the actual input, action, and result visible. If a feature depends on a particular platform or shortcut, show that requirement and the response.

### Study a reference clip

The [reference guide](skills/story-to-film/references/reference.md) covers checking exact wording, studying a transition by timecode, and adapting its timing to a new action. [Extract frames and inspect the timing](#inspect-a-clip).

## Motion gallery

Open `assets/motion/index.html` in a browser from your installed `story-to-film` folder. The [offline gallery](skills/story-to-film/references/motion.md) has 18 adjustable shots. Play a group, step through frames, switch between 16:9, 3:4, and 9:16, and save parameters. Try changing `to` to `4120` in **Change a number** (改一个数字), then see how **Line to mountain** (折线成山) picks up the shape. Other shots accept before-and-after screenshots or a quotation and annotation.

### Preview a shot

Select **Change of mind** (中途改口) and press play. A pointer finds a control. Columns turn into horizontal bars. At “等等” (“Wait”), the animation pauses for a beat and the legend slides to the right. The conversation appears as text. This silent example runs offline without a login or extra packages.

Expand **Edit and export** (调整参数与导出), paste the [library loans example](skills/story-to-film/references/motion.md#换一组数据试镜), and select **Apply preview** (应用预览). Try portrait and landscape. To render the shot for an edit, follow the [HyperFrames export guide](skills/story-to-film/references/motion.md#一镜出片).

### Transitions and export

The **Light and transitions** (光影转场) group includes 11 shots from the Topic to Video trailer. In **Filmstrip play button** (胶片播放键), open **Edit and export** (调整参数与导出) and choose your own images. Watch them fold into a play button. Select **Play group** (本组连播) for the 42-second loop. A ring of light becomes part of the title, leads into a wall of films, and returns to the opening shot. Use Chrome with graphics acceleration enabled for these WebGL 2 effects.

[Export individual shots with HyperFrames](skills/story-to-film/references/motion.md) when you need them in an edit. This optional path uses Node.js, Chrome, and FFmpeg. Mix the resulting shots with live footage, Metal renders, or Blender scenes.

## Reusable scenes

[Eleven scene projects](skills/story-to-film/references/scenes.md) contain 55 shots with [directing notes for each shot](skills/story-to-film/references/originals/index.md). Borrow the camera move through the rock arch in *Red Sand Harbor*, or change when the second window lights up in *Good Night, Copy That* and move the switch sound with it.

Run this command from the repository root to list the shots.

```sh
python3 skills/story-to-film/scripts/scenes.py list
```

Follow the [scene guide](skills/story-to-film/references/scenes.md) to copy the source into a new project. Listing and copying need Python 3.10+. Rendering the Metal scenes requires a Mac with Metal support.

## Director’s Library

[Browse 50 films by directing question](skills/story-to-film/references/directors/index.md). Each study includes timecodes, a reading of the shot, a way to test it on a different subject, and a reason to drop the idea. Start with [two cuts of the same sunrise](skills/story-to-film/references/directors/trial.md) or [how a single gesture can carry centuries](skills/story-to-film/references/directors/history.md). A separate collection covers [21 Astra community experiments](skills/story-to-film/references/directors/community.md).

## Standalone tools

- [Local forced alignment](skills/story-to-film/references/workflow.md#本地强制对齐) uses Qwen3-ForcedAligner on the edited narration and the words actually spoken. Regenerate word timings and subtitles after a change of voice, speed, or pauses.
- [Local narration](skills/story-to-film/references/workflow.md#voxcpm2-本地配音) uses VoxCPM2 on Apple silicon Macs. Audition individual lines, then generate the narration, timeline, and SRT file. Download the models separately for offline use.
- [Frame-accurate editing](skills/story-to-film/scripts/cut.py) combines recordings, stills, a rendered reel, or shader output with a soundtrack. The tool reports missing frames and protects existing exports.
- [Offline scoring](skills/story-to-film/scripts/score.py) places musical motifs, ambience, and Foley by beat or frame. See the [sound tools](skills/story-to-film/references/tools.md).
- [Metal rendering](skills/story-to-film/scripts/Stage.swift) supports custom scenes and materials on Mac, subframe sampling, and previews of specific frames.
- [Technical review](skills/story-to-film/scripts/review.py) decodes the film, checks timing, loudness, and true peak, and exports contact sheets for visual review.

See the [production tools guide](skills/story-to-film/references/tools.md) for more examples. The repository includes reusable source and sample scenes. Personal projects, voice recordings, and settings stay local.

### Inspect a clip

To extract frames, put a 24 fps clip at least 10 seconds long in the repository root as `input.mp4`. Use Python 3.10+, Pillow, FFmpeg, and FFprobe. Run the following from the repository root with a fresh output directory each time.

```sh
python3 -B skills/story-to-film/scripts/review.py input.mp4 --out work/scan --every 0.5 --at 3.5 196f
```

Open `work/scan/board-01.jpg` for a contact sheet with timecodes at half-second intervals. The final rows include neighboring frames around 3.5 seconds and frame 196, counting from zero. The report in `work/scan/review.json` records media properties, audio measurements, and timings. Return to the original clip to check the exact text and see why a movement works.

<details>
<summary>Run the tests</summary>

Use a source checkout with FFmpeg, FFprobe, NumPy, Pillow, SciPy, and SoundFile. Run the test suite from the repository root.

```sh
python3 -B -m unittest discover -s tests -v
```

The 3D test uses `bpy`, motion analysis uses OpenCV, and the banding test uses FFmpeg’s `libvmaf` filter with CAMBI support.

For the recorded speech test, [set up the local aligner](skills/story-to-film/references/workflow.md#本地强制对齐). Put two Mandarin recordings outside the repository, named `l01.wav` (“假如，把五千多年的中华文明，放进一天”) and `l02.wav` (“现在，天还没亮”). Set `STORY_TO_FILM_TEST_TAKES` to that directory and rerun the tests. The recording test is skipped when the variable is unset.

</details>

## Acknowledgments and license

- [topic-to-video](https://github.com/addsumtech/topic-to-video) informed the workflow for recording real actions, reviewing a continuous rough cut, synchronizing sound and picture, and checking individual shots. The terminal capture and voice assembly scripts were adapted from this skill.
- [HyperFrames](https://github.com/heygen-com/hyperframes) enables individual web animations to be rendered as shots.

See [Acknowledgments and sources](skills/story-to-film/ACKNOWLEDGMENTS.md) for further credits and details of the adaptations. The project code is released under the [MIT License](LICENSE). The two adapted scripts retain their [upstream license](skills/story-to-film/scripts/LICENSE-topic-to-video.txt). The film, cover, and stills in the [showcase](showcase/README.md) are outside the code license.
