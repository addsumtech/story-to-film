# 更新日志 · Changelog

[简体中文](#简体中文) · [English](#english)　|　[README 中文](README.md) · [README English](README_EN.md)

## [v1.0.0](https://github.com/addsumtech/story-to-film/releases/tag/v1.0.0) · 2026-12-22

### 简体中文

Story to Film 首个正式版本。给 AI 编程助手一个故事、产品或实拍片段，先试关键镜头，再剪成完整短片。工程保留镜头、声音和时间线，方便逐镜修改。

- **导演与试镜**　[导演参考库](skills/story-to-film/references/directors/index.md)收录 50 支宣传片的分析和 21 个 Astra 社区实验。[三维试镜](skills/story-to-film/references/spatial.md)支持在同一个 Blender 场景切换机位，检查视线、遮挡和运动，再分级渲染。
- **动效与场景**　[本地动效库](skills/story-to-film/references/motion.md)提供 18 个可调镜头，支持横竖画幅和单镜导出。[11 套场景源码](skills/story-to-film/references/scenes.md)包含 55 个镜头，可取其中一镜改编。
- **声音与字幕**　可导入录音或在 Apple 芯片的 Mac 上用 VoxCPM2 合成旁白。对不同来源的配音，统一用 [Qwen3-ForcedAligner 在本地对齐](skills/story-to-film/references/workflow.md#本地强制对齐)剪好的人声与朗读稿，生成逐词时间和 SRT 字幕。
- **剪辑与审片**　支持按帧剪辑、离线作曲、静音盲看和[导演审片](skills/story-to-film/references/screening.md)。可核对动作与台词的时机，定位画面闪烁、停帧及渐变色带。
- **安装与示例**　提供 [npx 和独立 ZIP 两种安装方式](README.md#安装)。[《万古一日》4K 精修版](showcase/README.md)单独下载，另附四个镜头的制作说明。安装包不含影片、个人录音、偏好设置或模型权重。

### English

This is the first stable release of Story to Film. Start with a story, a product, or footage. Test the key shot with your AI coding assistant, then build the full cut. Keep the shots, audio, and timeline in an editable project.

- **Direction and camera tests.** The [Director’s Library](skills/story-to-film/references/directors/index.md) covers 50 promotional films and 21 Astra community experiments. [3D camera tests](skills/story-to-film/references/spatial.md) let you compare angles, sight lines, occlusion, and movement in a single Blender scene before rendering at full quality.
- **Motion and scenes.** The [offline gallery](skills/story-to-film/references/motion.md) includes 18 adjustable shots with portrait and landscape previews and individual export. Adapt any of the 55 shots in [11 scene projects](skills/story-to-film/references/scenes.md).
- **Narration and subtitles.** Import recordings or generate speech with VoxCPM2 on Apple silicon Macs. For any voice source, [Qwen3-ForcedAligner runs locally](skills/story-to-film/references/workflow.md#本地强制对齐) on the edited narration and transcript to produce word timings and SRT subtitles.
- **Editing and review.** Edit by frame, compose music offline, and run a silent screening. [Review tools](skills/story-to-film/references/screening.md) compare actions with spoken lines and flag flicker, held frames, and color banding.
- **Installation and showcase.** [Install with npx or the standalone ZIP](README_EN.md#install). The [4K showcase film and four shot studies](showcase/README_EN.md) are available separately. The install package excludes the film, personal recordings, preferences, and model weights.
