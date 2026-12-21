# 动效库与 HyperFrames 单镜

从一个实际动作选镜头。先看用户给的原件、操作和结果，再看[本地动效库](../assets/motion/index.html)。在浏览器里直接打开即可，预览不联网。可以按组连播、暂停、拖动时间轴，用左右方向键逐帧看，或者切换横竖画幅。预览以 30 fps 计时。展开「调整参数与导出」可改文字和数值、选择本机图片、保存 JSON。选图只在当前页面有效，换机或导出时将原图和 JSON 放在一起。

## 选择和改编

| 镜头 | 适合回答 | 换入什么 |
|---|---|---|
| `edit` 改一个数字 | 改了哪一处，结果怎样变 | `labels` 和 `values` 一一对应，2–12 项。用从 0 起算的 `index` 选中一项，`to` 为新数值，`unit` 为单位。原值与新值共用刻度。 |
| `ridge` 折线成山 | 这条线还能带我们去哪里 | 与 `edit` 使用相同数据。先保留所有拐点，再进入虚构的地形和日出。这段适合有山形含义的内容。 |
| `dot` 落在句点 | 观众最后拿到的文件叫什么 | `stem` 和 `suffix` 分别为点前和点后的文字。红日落成文件名里的点。 |
| `focus` 点按与反馈 | 点哪里，发生了什么 | 使用同尺寸 `before`、`after` 截图，`target` 按原图左上角起算的横纵比例，`zoom` 为 1–5。时间走到一半换图。留空两张图时播放自绘调色示例。 |
| [`revise` 中途改口](../assets/motion/index.html#revise) | 指给我看、替我操作和改口有何区别 | 先定位入口，再让同一组数据转向，停一拍，给图例换位置。自带「功能示意」标记。适合解释交互，不能替代产品实录。 |
| `reframe` 同页换画幅 | 同一份内容怎样适应不同版面 | `title`、`subtitle`、`ratios` 和可选背景 `image`。按画幅重排标题，居中裁切背景。要证明产品的实际排版效果时，另接真实导出的页面。 |
| `trace` 引文溯源 | 哪句原文支撑这个判断 | `source`、`quote`、`mark`、`label`、`result`。用 `\n` 断行。标记须完整出现在同一行，重复时取首次出现。引用按原文，判断与引文分开。 |

前三镜取材自自制的 slide-maker《群山之间》32.5 秒版。保留了第 8–18 秒选中「2」、改成「8」、折线升起和日出入画的关系，重新绘制山形、纸面、字和光，再让红日成为文件名中的点。数值是演示数据。三个默认镜头可以无缝相接。其他产品可以只借「改动一个字，反馈跟着动」或「形状接到下个物体」的逻辑。根据产品重新做视觉选择。

## 光影转场

这组取自自制的 Topic to Video 宣传片。开场用黑洞光环替代片名里的字母，结尾让影片墙的中心画面接回同一圈光。中间追踪同一片气体，再把光环变成山后的太阳，落在交付文件的句点上。胶片播放键是为这部片设计的镜头。复用时换成本片的内容，别把示例片名或图形当作产品标识。

点[胶片播放键](../assets/motion/index.html#ribbon)旁的「本组连播」可看 42 秒无声示例。默认镜头可首尾相接，亦可单独导出。建议使用开启图形加速的 Chrome。光影转场使用 WebGL 2，黑洞和雪山还需要浮点纹理过滤及浮点帧缓冲。图文交互组可独立运行。

| 镜头 | 原片片段 | 改编方法 |
|---|---|---|
| `portal` 光环入字 | 0–6 秒 | 在 `title` 里选一个圆形字母作 `mark`，取首次出现的位置。`label` 为上方短句，`subtitle` 为第二行，`reverse: true` 反向穿出。 |
| `ribbon` 胶片播放键 | 6–9 秒 | `images` 最多 8 张，居中裁成横向画格，`rim` 控制金属边光。示例从片名进入，换图后从首张图进入。 |
| `pulse` 声波成环 | 17–23 秒 | `levels` 按时间顺序给出 0–1 振幅，或用 `audio` 读取声音。`caption` 可选。空数组使用程序生成的节拍。 |
| `gravity` 引力双弧 | 23–30 秒 | 蓝色标出盘面的一小片区域，视线降低时看到两道弧。`tint` 改标记色。 |
| `rays` 双光路追踪 | 30–33 秒 | 侧视光路沿用原片固定视角的两条积分曲线。两次光点运动用于看清路径，不表示实测传播时间。 |
| `sweep` 斜向扫光 | 35–36 秒 | 用 `before`、`after` 切换前后两张图。全屏居中裁切，适合两边主体位置相近的画面。 |
| `dawn` 光环变日出 | 36–42 秒 | 前景随山脊深度遮挡光环，衔接程序生成的雪山日出。与前面三镜共用 `tint`，连用时保持一致。 |
| `sunfile` 太阳落进文件名 | 42–46 秒 | `stem` 和 `suffix` 对应点前后的字。太阳落点随字宽移动。 |
| `glass` 玻璃滤光片 | 46–50 秒 | `stem`、`suffix` 接上一镜。镜头退出时显示 `title`、`subtitle`，也可用 `image` 换成自己的页面。 |
| `curl` 卷页换景 | 50–52 秒 | `before`、`after` 按比例完整放入 16:9 纸面。缺图时用示例标题 `title`、`subtitle` 和背页 `reveal`。 |
| `wall` 弧形影片墙 | 52–56 秒 | `images` 最多 20 张，按目标画幅居中裁切。`image` 指定最后推满全屏的主画面，省略时采用首张图。 |

胶片和影片墙的 `images` 不足时依次循环。也可以只提供 `video`，导出时用 FFmpeg 均匀抽取 8 或 20 帧。示例画格由代码重绘，无需原片。以下示例把 JSON 和素材放在同一目录，命令从 Skill 目录执行。

```bash
printf '%s\n' '{"video":"作品集.mp4","rim":"#ff864a"}' > reel.json
node scripts/motion.mjs ribbon work/reel --data reel.json --size 1080x1920 --render
```

声波镜头会按镜头时长映射整段音量。用一句剪好的声音，按其长度设置 `--frames` 才能对齐。工程只保存振幅或抽出的画格，不复制输入的视频或音轨。单镜无声，原声另进全片混音。例子用 30 fps 下的 4.6 秒。

```bash
printf '%s\n' '{"audio":"一句解说.wav"}' > wave.json
node scripts/motion.mjs pulse work/wave --data wave.json --fps 30 --frames 138 --render
```

## 换一组数据试镜

打开「中途改口」，展开「调整参数与导出」，将下方内容粘贴进文本框，点「应用预览」。只改提供的字段，其余采用默认值。横竖版都试一次。暂停在 6 秒与 9 秒附近，核对图例移了位置，数据、颜色和类别的对应关系仍然一样。

```json
{
  "title": "图书借阅量（册）",
  "labels": ["文学", "科学", "历史", "艺术"],
  "series": ["五月", "四月"],
  "values": [[86, 71], [63, 54], [43, 52], [38, 0]],
  "control": "切换图表",
  "lines": ["怎么换图表？", "换成横条，图例放下方", "等等", "图例挪到右边"]
}
```

`labels` 填 2–5 个类别，`values` 每行按 `series` 顺序填两个非负数，至少一个大于零。四句台词依次对应指路、执行、暂停和改口。动作固定为竖列变横条、图例移到下方再到右侧。若要改动作，先按真实操作[试拍一镜](launch.md#先试一镜能否让人愿意用)，再安排剪点。此镜默认 10 秒，无声。

## 一镜出片

以下命令在 Skill 目录运行。也可从自己的工程目录用脚本的绝对路径调用。生成工程需要 Node.js 22.19+。脚本先找当前工程或 Skill 能解析的 [HyperFrames](https://github.com/heygen-com/hyperframes) 0.10.41，复制随附的 GSAP 和许可标注。找不到匹配版本时会用 npx 和 which，可能联网下载。只想离线预览时直接打开动效库。若用户限制安装或联网，未获准前不要触发下载。

读取图片要有 ffprobe。渲染用本机 Chrome 或 HyperFrames 的浏览器、FFmpeg 和 ffprobe。可用 `HYPERFRAMES_BROWSER_PATH` 指向 Chrome。生成的工程可双击 index.html 离线播放，单击画面暂停或重播。没有这套环境时可用原有工具制作镜头。

```bash
node scripts/motion.mjs list
node scripts/motion.mjs ridge work/ridge --size 1080x1920 --fps 30 --render
python3 scripts/cut.py work/ridge/edit.json work/ridge-preview.mp4 --silent
python3 scripts/review.py work/ridge-preview.mp4 --edit work/ridge/edit.json --out work/review --silent
```

输出目录须为新路径。省略 `--render` 时只生成可编辑工程。加上它会先做 HyperFrames 检查，再本地渲染 `shot.mp4`，核对帧率、帧数和尺寸。默认 1920×1080、30 fps，可用 `--frames` 对齐指定时长。修改工程的 `props.json` 后用 `--data` 生成下一版。已有 HTML 内嵌生成时的参数，直接改 JSON 不会改变旧版画面。

```bash
node scripts/motion.mjs focus work/tap --data tap.json --size 1080x1440 --fps 60 --frames 180 --render
```

例如，将下面内容保存为 `tap.json`。图像使用相对于 JSON 的 PNG、JPEG 或 WebP 路径。脚本把指定图像复制到镜头工程，使用脱敏素材。点按镜头重现两个状态之间的变化，需要实录时保留实际录像。

```json
{"before":"原图.png","after":"修改后.png","target":[0.81,0.18],"zoom":1.6}
```

把单镜的 `edit.json` 中 `shots[0]` 放进全片镜头表，`file` 改为相对全片镜头表的路径。帧率和尺寸按全片设置。组件默认无声，按剪点把动作声和原创音乐放进全片 `mix`。看[剪辑与配乐](tools.md)。画布内的文字需要人工复核，尤其注意换数字时的选择范围、光标是否挡住结果、横竖版断行、两个镜头的首尾和真实产品是否一致。

## 复用和继续收录

- [参数表](../assets/motion/catalog.js)保存可替换的内容、时长、封面时刻与使用场景。[绘制代码](../assets/motion/motion.js)和[导出模板](../assets/motion/shot.html)与浏览器预览共用一套进度。图文交互加载 catalog.js、motion.js 即可。光影转场在两者之间依次加载 shaders.js、optics.js 和 [transitions.js](../assets/motion/transitions.js)。`Motion.mount(canvas, id, props, media)` 返回接受 0–1 绝对进度的绘制函数。media 按属性名传入已解码的图片，`images` 对应 `frame0`、`frame1` 等。单独用指针或局部数字替换时，可调用 `Motion.cursor` 和 `Motion.editNumber`。
- 从已认可的片段记下来源、秒数、动作造成的变化和适用范围。分离演示数据与品牌素材，先在工程内试做。要扩充共用库时，在参数表登记条目与必要的输入校验。图文交互在 motion.js 的 `painters` 注册。光影转场标记 `fx: true`，在 transitions.js 的 `factories` 注册，按参数表顺序将封面帧纵向排成 320 像素宽、单格 180 像素高的 posters.webp。预览页、列表和导出命令自动读取条目。示例用可分享的数据。
- 每帧从传入的进度计算。验证倒序跳转与连续播放能得到同一画面，再换一组真实输入和另一种画幅。若动作失去原片文案后就无法解释产品，只把它留作该片的专用镜头。
