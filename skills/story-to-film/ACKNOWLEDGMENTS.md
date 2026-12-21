# 致谢与来源

## 参考过的 Skill

- [topic-to-video](https://github.com/addsumtech/topic-to-video/tree/29149f524466ce01b44c6e6e8c5d2ab3651188f4) · Leo-Lyu 与 addsumtech。我们从真实操作采集、连续粗剪、按词安排动作和逐镜回看的流程中学习。感谢作者开放制作工具。下面两份脚本保留[原 MIT 许可](scripts/LICENSE-topic-to-video.txt)和文件头声明。
  - [term_capture.py](scripts/term_capture.py) 由[上游终端采集脚本](https://github.com/addsumtech/topic-to-video/blob/29149f524466ce01b44c6e6e8c5d2ab3651188f4/scripts/term_capture.py)适配。用带时间的字符与样式记录复查终端操作。
  - [voice_assemble.py](scripts/voice_assemble.py) 由[上游配音拼接脚本](https://github.com/addsumtech/topic-to-video/blob/29149f524466ce01b44c6e6e8c5d2ab3651188f4/scripts/voice_assemble.py)适配。这里加入逐句音频导入、本机合成、停顿处理，以及对最终音频的本地强制对齐。
- [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) · Wei Yihao。上游 topic-to-video 在[来源说明](https://github.com/addsumtech/topic-to-video/blob/29149f524466ce01b44c6e6e8c5d2ab3651188f4/NOTICE)中列出了动效节奏的参考。感谢这些公开的镜头研究。这里分发的两份脚本处理终端和语音，不含上游网页动效库。
- [HyperFrames](https://github.com/heygen-com/hyperframes) · HeyGen。网页动效的单镜导出使用其运行时。浏览本地动效库可以跳过这个步骤。导出工程时按需读取它提供的 GSAP 与许可信息。

## 创作参考

- [数字生命卡兹克的圆明园制作复盘](https://mp.weixin.qq.com/s/S6P9gXTWy1r9B7qc46KfTQ) 启发了三维搭景、固定地标、多角度回看和分级试渲。
- [画师与画中人的短片](https://x.com/sanyanybc6/status/2134460586742465011)启发了[开场动作与片尾回应](references/directors/response.md)的练习。更多短片、广告和创作者见[导演参考库](references/directors/index.md)各条原片链接。
- [Meoo 的视频示例](https://lktjiiaj0z9y.events.meoo.com/)提示我们怎么把创作问题按题材展开。这里的[十一套导演卡](references/originals/index.md)与配套场景另行创作。
- [Motion Canvas](https://motioncanvas.io/docs/time-events/) 启发了用声音事件控制镜头时点的方法。[Kdenlive](https://docs.kdenlive.org/en/cutting_and_assembling/editing.html) 提供多机位剪辑的工作流参考。[Netflix VMAF / CAMBI](https://github.com/Netflix/vmaf/blob/master/resource/doc/cambi.md) 用于定位渐变色带。

## 工具与模型

感谢 [Blender](https://www.blender.org/)、[FFmpeg](https://ffmpeg.org/)、[OpenBMB VoxCPM](https://github.com/OpenBMB/VoxCPM)、[Qwen3-ForcedAligner](https://huggingface.co/Qwen/Qwen3-ForcedAligner-0.6B)、[MLX Audio](https://github.com/Blaizzy/mlx-audio) 和 [edge-tts](https://github.com/rany2/edge-tts) 的开发者。具体安装条件见[工具说明](references/tools.md)和[配音流程](references/workflow.md)。第三方程序、模型权重和外链作品各自适用原许可，按需另行取得。
