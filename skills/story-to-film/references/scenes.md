# 可复用场景库

从新片要讲清楚的动作选镜头。需要剧本和镜头意图时看[十一张导演卡](originals/index.md)。需要画面、运镜和声音源码时，从下表选一行。每套含五个连续镜头，可只取一镜。它们是制作起点，交片前要按新主题重新构图、编排和验片。

## 先在独立项目试一镜

《赤沙港》第三镜还有一套[可换机位的 Blender 工程生成脚本](../assets/spatial/harbor.py)。需要固定两座塔、靠摄影机运动将它们分开时，按[三维试镜](spatial.md)检查船身通过岩拱的过程。下方 Metal 版适合快速排五镜节奏，两种拍法可以共用第 8–12 秒的声轨。

`SKILL_DIR` 指向本 Skill 的 `SKILL.md` 所在目录。在自己的项目区执行下面的命令。列目录和复制源码只需 Python 3.10+。渲染需要支持 Metal 的 Mac、Swift、NumPy、SciPy、Pillow。视频另需 FFmpeg 和 FFprobe，有声版还需 SoundFile。已有这些依赖时直接用对应的 Python。只有系统 Python 时，也可以把下方渲染命令中的 `python3` 换成 `uv run --with numpy --with scipy --with pillow --with soundfile python`。

```bash
S="$SKILL_DIR/scripts"
python3 "$S/scenes.py" list
python3 "$S/scenes.py" init harbor ./海岸
```

`init` 接受英文 ID、编号或片名。编辑项目的 `scene.json`。下例把第三镜用作新片中的穿越镜头，改变行星角度和地面颜色。未填的参数使用该场景的默认值。

```json
{
  "scene": "harbor",
  "title": "无风海岸",
  "subtitle": "THE QUIET SHORE",
  "planet_radius": 0.275,
  "ring_tilt": -0.183,
  "sand": "#e6bf77",
  "stripe": "#257895",
  "music": 0.75,
  "effects": 1
}
```

```bash
python3 "$S/scenes.py" render ./海岸 ./海岸看图 --stills
python3 "$S/scenes.py" render ./海岸 ./穿越岩拱 --shot 3
python3 "$S/scenes.py" render ./海岸 ./海岸粗剪
python3 "$S/scenes.py" render ./海岸 ./海岸精渲 --master
```

- `--stills` 每镜取中间一帧，不调用配音或视频编码。默认按 24 fps、短边 360 试镜。`--master` 按原画幅输出短边 1080，每帧采样 4–8 次。
- `--shot 1` 到 `--shot 5` 保留原场景的动画时钟，并截取同一段混音。输出从第 0 帧起算。省略时连续渲染五镜。每次选一个新输出目录。
- 有声版输出 `film.mp4`、`mix.wav`、`edit.json` 和 `review/`。`--silent` 只出画面。并入另一条时间线时，用 [cut.py](tools.md) 读入画面，另将混音放到对应起点。按短边和帧率检查画幅与切点。
- 默认只合成配乐和音效。`music` 与 `effects` 是两组的相对增益，各可设 0–2，默认 1。整段会重新测量响度。字幕以最终录音为准。

## 按动作选源文件

点片名看分镜，点 ID 看 Metal 画面，点「声音」看配乐、拟音和纹理。颜色采用 `#RRGGBB`。片名等单行字可留空，长文本会等比缩小，需在目标设备上检查可读性。

| 导演卡 | 画面与声音 | 可借用的动作 | 可改参数 |
| --- | --- | --- | --- |
| [01 月亮缺的那一块](originals/01.md) | [moon](../assets/scenes/moon.metal) · [声音](../assets/scenes/moon.py) | 从倒影追到月面，再切换轨道和地面视角 | `ripple` 水波幅度，`starlight` 星光强度，`sky`、`nebula` 控制夜色。保留非等比例标注。 |
| [02 把日落留在桌上](originals/02.md) | [lamp](../assets/scenes/lamp.metal) · [声音](../assets/scenes/lamp.py) | 圆形匹配转场，旋钮到环境亮度联动 | `dim_to` 调暗后的亮度，`sunset`、`brass`、`bulb` 和两行文案 `title`、`subtitle`。 |
| [03 借晚霞三种颜色](originals/03.md) | [palette](../assets/scenes/palette.metal) · [声音](../assets/scenes/palette.py) | 放大像素、提取颜色，再落到海报 | `poster` 海报文字，`image` 本地图片路径，`picks` 依次控制圆形、底色和字色。保留概念演示标注。 |
| [04 三圈换一圈](originals/04.md) | [gears](../assets/scenes/gears.metal) · [声音](../assets/scenes/gears.py) | 从微距接触点拉远，跟着标记数圈 | `closeup` 起始放大倍数，`brass`、`steel`、`marker` 控制两种金属和标记。齿数固定为 12 和 36。 |
| [05 潮汐声场](originals/05.md) | [tide](../assets/scenes/tide.metal) · [声音](../assets/scenes/tide.py) | 光浪迎面交汇，光丝聚成展名 | `wind` 摆动速度，`wave` 振幅，`water`、`filament`、`lettering` 控制颜色。换 `title`、`subtitle` 时检查成字过程。 |
| [06 晚安，收到](originals/06.md) | [windows](../assets/scenes/windows.metal) · [声音](../assets/scenes/windows.py) | 用一次延迟的回应制造悬念 | `left`、`right` 窗色，`rain` 雨丝和雨声强度，`reply_delay` 将最后一次回信的灯光、开关声和琴音一起平移，单位为秒。 |
| [07 十小时藏在哪](originals/07.md) | [hours](../assets/scenes/hours.metal) · [声音](../assets/scenes/hours.py) | 日历上的扇形逐个拼成整圆 | `days` 可用 12、18、24、30。每天 20 分钟，日历、合计、圆数和落点音同步变化。颜色用 `tile`、`edge`、`paper`。 |
| [08 赤沙港](originals/08.md) | [harbor](../assets/scenes/harbor.metal) · [声音](../assets/scenes/harbor.py) | 用岩拱的遮挡切换尺度，穿洞时压低低频 | `planet_radius` 行星半径，`ring_tilt` 星环倾角，以弧度计。另有 `planet`、`sand`、`stripe`、`title`、`subtitle`。 |
| [09 一片枫叶的信](originals/09.md) | [leaf](../assets/scenes/leaf.metal) · [声音](../assets/scenes/leaf.py) | 追随同一个物件，河谷展开成立体书再合上 | `flutter` 飘摆幅度，`leaf`、`tip`、`reverse` 叶身、尖端和背面，`cover` 书封。 |
| [10 成器](originals/10.md) | [clay](../assets/scenes/clay.metal) · [声音](../assets/scenes/clay.py) | 沿器物中轴匹配剪辑，从湿泥到釉面 | `glaze`、`shadow` 釉面明暗色，`crazing` 开片纹理强度，`fire` 窑火，`title` 片尾题字。手部为程序动画。 |
| [11 把雪寄给你](originals/11.md) | [snow](../assets/scenes/snow.metal) · [声音](../assets/scenes/snow.py) | 反光逐渐露出玻璃球，完成尺寸反转 | `snowfall` 飘落速度，`drift` 横向漂移，`ribbon`、`window`、`sky` 控制配色，`title`、`subtitle` 两行贺词。 |

`palette` 留空图片路径时用程序绘制的海景。自选图片路径相对 `scene.json`，画面中央裁到近似 4∶5。三个取色点以裁后图像左上角为原点，横纵坐标均为 0–1。导出时对照 `samples.json` 中的像素和颜色，检查海报的对比度。

## 旁白与深度改编

`moon`、`gears`、`hours`、`clay` 附五句 `script.json`。例如先运行 `python3 "$S/scenes.py" init gears ./齿轮工程`。按新画面修改台词，尤其是颜色、天数和换算结果。用[配音与本地强制对齐](workflow.md#本地强制对齐)准备本机环境、录音和读法。每镜在项目 `voice/` 下放一个同名的 WAV 或 MP3，依次为 `l01` 至 `l05`。单镜只需要对应录音。

```bash
"$P" "$S/scenes.py" render ./齿轮工程 ./计数试镜 --shot 4 --voice
```

`$P` 指向装有本地对齐依赖的 Python。每次重新对齐剪好的人声，输出 `narration.wav`、`timeline.json`、`film.srt`，将字幕绘入画面。台词超出镜头时先缩句重录。成片时间轴不同于试读时的连续朗读时间轴。

只执行可信项目。渲染会载入项目的 `design.py`，其中 `artwork(atlas)` 生成可选纹理和字形，`compose(band)` 安排音乐、环境声与动作。改运镜和材质时在项目的 `scene.metal` 里找 `scene()`，按秒读 `c.time`，按帧切换读 `c.frame` 或 `c.nominal`。剪点与各参数的最小值、默认值、最大值见[场景索引](../assets/scenes/catalog.json)。改动集中在项目副本，保留原库供下一次选镜。
