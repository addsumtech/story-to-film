# 随附工具

从工程目录运行。将 S 指向本 Skill 的 scripts 目录。Python 3.10+、ffmpeg、ffprobe 需要在 PATH，验片用 Pillow，作曲用 NumPy。可复用现有环境，依赖缺失时先尝试临时环境，例如 `uv run --with numpy --with pillow python ...`。Metal 分支另需 Mac、Swift 和 Metal 设备。不使用此分支时无须安装 Swift。所有输出使用新路径。

需要点按、排版、数据变化或形状转场时，先看[动效库和 HyperFrames 用法](motion.md)。导出的 `shot.mp4` 可以直接作为下方 `shots` 中的一个 `file`。

## 用一个时间轴统筹素材、音乐和验片

```json
{
  "size": [1080, 1920],
  "fps": 30,
  "mix": "score.wav",
  "shots": [
    {"name": "操作", "file": "input.mov", "in": 1.2, "frames": 75, "focus": [0.47, 0.52]},
    {"name": "想象", "file": "hero.mov", "frames": 120},
    {"name": "回到结果", "file": "print.png", "still": true, "frames": 54}
  ]
}
```

逐镜文件和整条混音相对 edit.json。帧号从零开始，帧率可写成 "30000/1001"。例中第一镜读取原片 1.2 秒处起的 75 个输出帧，按目标比例填满，将归一化坐标 `focus` 指定的点尽量居中。`focus` 只接收从左上角算起的两个 0–1 数值。镜头描述可另写在 `action` 中。缺少源帧或音轨过短会报错。每段独立剪辑，镜间直接切换。要跨镜运动时先做成同一连续镜头。静帧只用在需要停住的地方。把源声编入 mix，剪辑器不叠加原声。

全片已在别的渲染器里完成时，省略每段的 file，顶层用 reel 指向合成画面。仅验片时 shots 只需 name 和 frames。用数值时长生成帧数时对绝对切点取整，前后相减，避免累积误差。素材先检查色彩空间、像素长宽比、旋转和真实帧率。此工具面向方形像素、已经转好颜色的普通 SDR 画面，输出 H.264、BT.709、AAC 和 faststart。HDR 先另做色彩管理。

```bash
S="$SKILL_DIR/scripts"  # SKILL_DIR 指向当前 SKILL.md 所在目录
python3 "$S/cut.py" edit.json film.mp4
python3 "$S/review.py" film.mp4 --out review --edit edit.json --at 1.8 104f
```

静音试镜可在两个命令上都加 --silent。验片也可以独立用于旧版影片，省略 --edit 即可。--at 接受秒或带 f 的零基帧号。board 图片逐镜列首、中、末帧和剪点的前、中、后三帧，review.json 包含时间戳、完整解码帧数、黑场、静帧、静音、响度和真峰值。错误会返回非零状态。警告要回看原段落。头尾时长对齐只代表技术长度一致，落点和感觉要另听。板上精度不足时再取原分辨率细查。

新片的摄影取舍、分组看光色、声画对应、独立盲看和动态检查见[导演审片](screening.md)。常规验片和参考片扫描可沿用上面的参数。

## 没有时间线的参考片

```bash
python3 "$S/review.py" reference.mp4 --out scan --every 0.5 --at 2.6 105f
```

默认概览取 12 帧。`--every` 用正数指定间隔秒数，每段取第一张可用画面并保留全片末帧。可叠加 `--at` 检查前后帧。`review.json` 的 `review_frames` 与 `review_seconds` 逐项对应，包含额外指定的帧。可变帧率的录屏以首个画面为零点，按实际时间戳定位。帧间隔不均时查看原片，别只用平均帧率推算时间。

单用 `--every` 扫描参考片时允许无音轨，记录 `"audio": null`。验收成片时带上 `--edit`，可额外加 `--every`。带时间线或未指定间隔时仍检查缺失音轨，只有刻意无声的成片才加 `--silent`。

检查报告只描述本次解码的文件。深底小字可能触发黑场提示，停顿也可能被标为静音。先按记录回看对应区间，再决定是否调整。如何从时间点写成分镜，见[参考片拆解](reference.md)。

## 为新片作曲

在项目里写配乐脚本，加入 S 到 Python 搜索路径后导入 score.py。Score(frames, fps, bpm, seed) 用绝对拍号 at(b) 或 at_frame(f) 放音；add(轨名, 秒, 波形, 增益, 声像) 写入独立立体声轨。pluck 与 bowed 接收 MIDI 音高和秒数；noise 可合成纸声等，room 可加空间。用 write(新路径, 波形) 导出 48 kHz、24 位立体声 WAV。默认峰值为 −2.5 dBFS，成片仍须实测。每支片要另写旋律、动作声和曲式。

## 自制 Metal 镜头

Stage.swift 是离线渲染宿主，自己写 scene.metal。输入 PNG 由项目制作，可以是原生排版的字形图集。着色器入口如下，返回线性光 RGB，宿主负责子采样、编码到 sRGB 和输出 BGRA。例子只是验链路的色块，按镜头重写。

```metal
float3 shade(float2 uv, texture2d<float> atlas, constant Frame& c,
             device const float4* data) {
    float paper = smoothstep(.30,.31,uv.x+.04*sin(c.time));
    return mix(float3(.008,.021,.11),float3(.88,.80,.64),paper);
}
```

uv 从左上到右下，宽高为 c.width、c.height。运动读 c.time，字形、显隐和剪点读 c.frame 或 c.nominal。图集按原始非 sRGB 数值采样。可选的内核 prepare 在每个子样本前运行 256 个线程，buffer(0) 为 constant Frame&，buffer(1) 为 64 KiB 工作区，可预计算轨迹写给 shade。未初始化时不要读取该区。输出采样次数、区间首帧和尾后帧在命令行指定。尾后可附具体帧号，仅渲染试镜用的帧。

```bash
set -o pipefail
swiftc -O "$S/Stage.swift" -o stage
./stage scene.metal type.png 1080 1920 30 5 0 249 |
  python3 "$S/cut.py" edit.json film.mp4 --bgra
```

此模式在 edit.json 中删除 file 和 reel，保持总帧数和尺寸相符。粗片先按同一帧率降低分辨率和子采样数。若不支持 Metal，改用实拍、矢量、Blender 或其他渲染器输出镜头文件再剪辑。
