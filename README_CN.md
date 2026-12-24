# story-to-film：让 AI 用代码拍电影

<p align="center">
  <a href="README.md"><strong>English</strong></a> ·
  <a href="https://github.com/addsumtech/story-to-film/releases/latest"><strong>最新版本</strong></a> ·
  <a href="CHANGELOG.md#简体中文"><strong>更新日志</strong></a>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-e0ac45" alt="MIT"></a>
  <a href="#动效库"><img src="https://img.shields.io/badge/Motion-18-14665e" alt="18 个可调动效"></a>
  <a href="#可复用场景库"><img src="https://img.shields.io/badge/Scenes-11-27557a" alt="11 套场景"></a>
  <a href="#作品示例"><img src="https://img.shields.io/badge/4K-5_min-8a4e34" alt="4K 短片，5 分钟"></a>
</p>

<p align="center"><sub><a href="https://addsumtech.com/cn/"><strong>增和科技 Addsum</strong></a> 出品 · 免费开源</sub></p>

story-to-film 是给 AI 编程助手用的开源导演 Skill。给它一个故事、一件产品，或手头已有的实拍素材，它用代码规划叙事、机位、剪辑与声音，交付成片和一套随时可改的工程。

先试最关键的一镜，构图、光线和节奏都能逐镜反复调整，满意后再串成整片并审片。

<p align="center">
  <a href="#安装"><strong>快速安装</strong></a> ·
  <a href="#作品示例"><strong>示例</strong></a> ·
  <a href="#动效库"><strong>动效</strong></a> ·
  <a href="#可复用场景库"><strong>场景</strong></a> ·
  <a href="#导演参考库"><strong>导演参考</strong></a> ·
  <a href="#可单独使用的工具"><strong>工具</strong></a>
</p>

<p align="center">
  <a href="showcase/README_CN.md"><img src="showcase/dawn.jpg" width="900" alt="《万古一日》中华文明五千年"></a>
</p>

<p align="center">
  <sub>《万古一日》中华文明五千年 · 5 分钟 · 3840 × 1728</sub><br>
  <a href="https://github.com/addsumtech/story-to-film/releases/download/showcase/one-day.mp4"><strong>下载中文版 4K · 2.09 GB</strong></a> ·
  <a href="showcase/README_CN.md"><strong>镜头解析</strong></a>
</p>

## 安装

准备一个能读写项目文件并运行终端命令的 AI 编程助手。如果本机已有 Node.js 和 `npx`，在终端执行下面的命令，可安装 `main` 上的现行版本。

```sh
npx skills add addsumtech/story-to-film
```

打开新会话，先试一镜。

```text
用 story-to-film 拍一支 20 秒的离别短片。
夜里，火车驶离站台，直到最后一扇车窗滑过，
车里的人和站台上那个人的倒影才第一次站到一起。
只听见车轮声。
先给我看这最后一镜。
```

接着微调一次节奏。

```text
保持机位和灯光不变。
让倒影晚半秒出现。
把修改前后两版连起来放给我看。
```

这一镜满意后，再往整片推进。手动安装、独立安装包以及剪辑、三维渲染和配音所需工具见下方说明。

<details>
<summary>手动安装与运行环境</summary>

如需固定使用 v1.0.0，可以[下载独立安装包](https://github.com/addsumtech/story-to-film/releases/download/v1.0.0/story-to-film.zip)，解压后将整个 `story-to-film` 文件夹复制到助手的技能目录。手动安装 `main` 上的最新版本时，复制 [skills/story-to-film](skills/story-to-film/) 目录，保留 [SKILL.md](skills/story-to-film/SKILL.md) 及其同级文件。

**按需准备工具**　浏览动效只需现代浏览器。剪辑与验片可准备 Python 3.10+、FFmpeg、FFprobe、NumPy 和 Pillow。做三维试镜时看 [Blender 环境](skills/story-to-film/references/spatial.md)，渲染 Metal 场景需要支持 Metal 的 Mac。安装 Skill 不会自动安装渲染器或下载语音模型。

</details>

## 作品示例

两场日出串起《万古一日》，把五千年中华文明放进一天。第一场从陶寺夯土柱缝透出，片尾第二场照进中国空间站舷窗，两处构图遥相呼应。

唐代长安的长街在成片里占三秒。场景代码锁定画面内外 194 条路径的角色、衣着、步态和速度，修掉了粗剪时边缘人物跳变的问题。

全片 5 分钟，69 个定制三维镜头，规格 3840 × 1728，影片单独下载。

<table>
  <tr>
    <td align="center" width="50%">
      <a href="showcase/README_CN.md#0036先让光有一个出口"><img src="showcase/opening.jpg" alt="先让光有一个出口"></a><br>
      00:36 · <a href="showcase/README_CN.md#0036先让光有一个出口"><strong>陶寺日出</strong></a>
    </td>
    <td align="center" width="50%">
      <a href="showcase/README_CN.md#0218长安街上的三秒"><img src="showcase/avenue.jpg" alt="长安街上的三秒"></a><br>
      02:18 · <a href="showcase/README_CN.md#0218长安街上的三秒"><strong>长安街头</strong></a>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <a href="showcase/README_CN.md#0350一只碗"><img src="showcase/bowl.jpg" alt="一只碗"></a><br>
      03:50 · <a href="showcase/README_CN.md#0350一只碗"><strong>一只瓷碗</strong></a>
    </td>
    <td align="center" width="50%">
      <a href="showcase/README_CN.md#0448换一个地方等天亮"><img src="showcase/closing.jpg" alt="换一个地方等天亮"></a><br>
      04:48 · <a href="showcase/README_CN.md#0448换一个地方等天亮"><strong>太空黎明</strong></a>
    </td>
  </tr>
</table>

<p align="center">
  <a href="https://github.com/addsumtech/story-to-film/releases/download/showcase/one-day.mp4"><strong>下载中文版 4K · 2.09 GB</strong></a> ·
  <a href="showcase/README_CN.md"><strong>镜头解析</strong></a>
</p>

## 从一场戏开始

说清想让观众感受到什么，再给镜头一个要跟住的对象。

> 开头把空间收紧。先听见风，再看见天，跟着白帆走出洞口，直到旷野铺满画面。

先试出这一镜，再顺着它排前后的镜头。纯音乐短片可以不加旁白。演示产品或讲原理时，把关键动作卡在实际说到的那个词上。

- [画师与画中人](skills/story-to-film/references/directors/response.md) 记录了一段 45 秒短片怎样从眉间一点红展开一片山河，又如何把这一笔还给画师。
- [三种景别试镜](skills/story-to-film/references/spatial.md) 对照《赤沙港》同一时刻的全景、中景和特写，说明为什么有时该留在远处。
- [导演审片](skills/story-to-film/references/screening.md) 可以回看原片、比较同场景光色、逐句核对动作、生成独立的静音盲看页，并标出需要复查的动态画质问题。这些流程都在本地运行，无需云端 API。

### 其他用法

- **只拆参考片**　用 `story-to-film` 拆这条广告。按时间码核对画面里的提示词，分析分镜、节奏、留白和素材。分清可见事实与推断，给我一段新提示词，先不做片。
- **从参考到新片**　先汇报参考片最值得借的一个转场，再用它给我的产品做一支中文纯配乐短片。用我提供的录屏展示变化，保留结果让我看清楚。
- **剪实拍**　把这些实拍剪成一支有电影感的城市短片，想让海外观众有来走走的冲动。
- **重剪旧片**　这版可以推倒重来。保留最打动人的一镜，其他重新想。

拍通用产品时，默认隐藏[仅供演示的工具名称](skills/story-to-film/references/launch.md#区分产品和演示环境)，保留实际输入、操作和结果。功能本身依赖特定平台或快捷键时，说明条件并展示真实反馈。

### 从参考片开始

[拆解与迁移](skills/story-to-film/references/reference.md)说明怎么核对原话、用时间码分析转场，再换成自己的产品动作。也可以[抽帧检查动作和时间](#抽帧验片)。

## 动效库

在本机的 `story-to-film` 文件夹里，用浏览器打开 `assets/motion/index.html`。[本地动效库](skills/story-to-film/references/motion.md)有 18 个可调镜头，可按组连播、逐帧查看，切换 16:9、3:4、9:16，修改和保存参数。预览无需联网。试试把「改一个数字」中的 `to` 换成 4120，再看「折线成山」怎样接上去。还可以把界面点按换成自己的前后截图，或用原文和批注解释一个判断。

### 先看一镜

选择「中途改口」，点播放。无需安装依赖或登录。指针先指出入口，再把竖列转成横条。屏幕出现「等等」，画面停一拍，随后图例移到右边。这个示例用文字表现对话，默认无声。

展开「调整参数与导出」，粘贴[图书借阅示例](skills/story-to-film/references/motion.md#换一组数据试镜)，点「应用预览」。横竖画幅都能查看。想接进自己的影片时再选用 [HyperFrames 导出](skills/story-to-film/references/motion.md#一镜出片)。

### 光影转场与导出

「光影转场」收录了从 Topic to Video 宣传片中拆出的 11 个镜头。在「胶片播放键」中展开「调整参数与导出」，选几张自己的照片，看它们怎样折成播放键。点「本组连播」可看完 42 秒的示例，从光环入字到影片墙，再回到开场。建议用开启图形加速的 Chrome 观看。

[HyperFrames 单镜制作](skills/story-to-film/references/motion.md)是可选路径。只在需要时用 Node.js、Chrome 和 FFmpeg 在本地渲染，再接原有剪辑、配乐和验片工具。其他镜头照常使用实拍、Metal 或 Blender。

## 可复用场景库

[11 套场景源码](skills/story-to-film/references/scenes.md)包含 55 个镜头，配有[逐镜导演卡](skills/story-to-film/references/originals/index.md)。可以只取《赤沙港》穿过岩拱的一镜，也可以改《晚安，收到》里两扇窗的颜色和回应时间，让灯光与开关声一起移动。

在仓库根目录运行以下命令，查看每套场景的镜头和时长。

```sh
python3 skills/story-to-film/scripts/scenes.py list
```

按[试镜步骤](skills/story-to-film/references/scenes.md)把源码复制到独立项目。渲染需要支持 Metal 的 Mac。

## 导演参考库

[按创作问题选片](skills/story-to-film/references/directors/index.md)。50 支宣传片各有回看时间、导演判断、换题材的试法和该放弃的条件。可以从[同一场日出的两种剪法](skills/story-to-film/references/directors/trial.md)开始，或看[怎样让几千年的时间从一个动作里闪过](skills/story-to-film/references/directors/history.md)。另有 [21 个 Astra 社区实验](skills/story-to-film/references/directors/community.md)。

## 可单独使用的工具

- [本地强制对齐](skills/story-to-film/references/workflow.md#本地强制对齐) 用 Qwen3-ForcedAligner 在本机对齐实际人声和朗读稿。每次换声或剪掉停顿后重新生成逐词时间和字幕。
- [本地配音](skills/story-to-film/references/workflow.md#voxcpm2-本地配音) 在 Apple 芯片的 Mac 上用 VoxCPM2 逐句试读，生成旁白、时间线和 SRT 字幕。模型单独下载，准备好后可离线使用。
- [帧级剪辑与导出](skills/story-to-film/scripts/cut.py) 将录像、静帧、整条合成画面或着色器输出与配乐合成。素材不足会报告，已有成片不会被覆盖。
- [离线作曲](skills/story-to-film/scripts/score.py) 用节拍或帧号放置动机、空间声和拟音。参见[声音工具](skills/story-to-film/references/tools.md)。
- [Metal 渲染宿主](skills/story-to-film/scripts/Stage.swift) 供 Mac 项目写自己的空间和材质，支持子帧曝光和指定帧试镜。实拍剪辑可直接跳过。
- [验片](skills/story-to-film/scripts/review.py) 完整解码，检查时间、响度和真峰值，导出逐镜检查图，供人工判断。

更多用例见[制作工具](skills/story-to-film/references/tools.md)。仓库含通用源码与示例场景，个人工程、录音和配置留在本机。

### 抽帧验片

准备 Python 3.10+、Pillow、FFmpeg 和 FFprobe，在仓库根目录放一段至少 10 秒、24 fps 的 `input.mp4`。下面的命令每半秒取一帧，另外查看第 3.5 秒和帧号 196 附近的动作。帧号从 0 开始。每次使用新的输出目录。

```bash
python3 -B skills/story-to-film/scripts/review.py input.mp4 --out work/scan --every 0.5 --at 3.5 196f
```

打开 `work/scan/board-01.jpg` 看带时间码的分镜图，末尾检查图含指定位置前后的帧。`review.json` 记录所测文件的参数、声音和时间。判断提示词是否完整、动作为什么成立，仍需对照原片。

<details>
<summary>本地验证</summary>

测试随仓库源码提供。准备好 FFmpeg、FFprobe 和 Python 的 NumPy、Pillow、SciPy、SoundFile 后，在仓库根目录运行以下命令。

```sh
python3 -B -m unittest discover -s tests -v
```

三维测试另用 `bpy`，动态测试用 OpenCV，色带检测需要支持 CAMBI 的 FFmpeg `libvmaf` 滤镜。做真实录音回归时，先按[对齐说明](skills/story-to-film/references/workflow.md#本地强制对齐)准备模型，在仓库外放两段自己的普通话录音，分别是 `l01.wav`「假如，把五千多年的中华文明，放进一天」和 `l02.wav`「现在，天还没亮」。将环境变量 `STORY_TO_FILM_TEST_TAKES` 指向这个目录后再运行。未配置录音目录时，这项测试会标为跳过。

</details>

## 致谢

- [topic-to-video](https://github.com/addsumtech/topic-to-video) 帮我们把真实操作、连续粗剪、声画同步和逐镜复查串成制作流程。终端采集与配音拼接工具改编自这个 Skill。
- [HyperFrames](https://github.com/heygen-com/hyperframes) 让可调参数的网页动效能单独导出成镜头。

更多创作参考、工具和具体改动见[致谢与来源](skills/story-to-film/ACKNOWLEDGMENTS.md)。项目代码采用 [MIT 许可](LICENSE)，两份改编脚本保留[原项目许可](skills/story-to-film/scripts/LICENSE-topic-to-video.txt)。《万古一日》的成片、封面和剧照用于[作品展示](showcase/README_CN.md)，不在代码许可范围内。
