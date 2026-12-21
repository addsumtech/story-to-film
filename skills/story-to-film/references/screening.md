# 导演审片

决定性的一镜先做两种处理，连上前后镜头和声音再选。把观众该感受到的变化写进工程的 `edit.json`。让情绪决定景别和停顿，保留能让观众自己发现的线索。只对必须讲明白的动作逐句追问画面证据。用户只要分析、技术修正或试镜时，按请求选相应部分。

## 从镜头到整场戏

在[原镜头表](tools.md)上补需要的字段。完整无旁白例子见[穿过岩拱](../assets/spatial/harbor-edit.json)，搭景和三台实际摄影机见[三维试镜](spatial.md)。

- `intent` 用一句话写清从哪种感受走向哪种感受，以及想留住的画面。每镜可写 `feeling`、`first`、`action`、`result`、`next`、`sound`、`camera`。写看得见的事，例如「相机停在门外，人先走入光里，门关上后脚步仍在」。仅按需要补写，沿用已有的镜头表。
- 在 `looks` 按同一场景或同一光线分组，记下 `light`、`palette`、`material`、`type`。每镜的 `look` 填组名。`hero` 指定这镜最能体现构图、材质和光线的全片绝对帧，默认中帧。用「光色与材质」比较同组画面。点「只看明暗」检查主体在背景中是否清楚，再恢复彩色。色条反映画面中常见的颜色，仍要检查局部高光、固有色、字形与笔触。刻意变化用动作或声音衔接。
- 关键动作固定运动和时钟，比较全景里的空间、中景里的表演、特写里的触感。写明保留哪个视点和换镜会丢掉什么。可以只用一镜。一次剪辑最好改变观众的处境或发现，别为了用满三个机位而剪三次。

## 声音与画面

所有区间均为零基帧，含首不含尾。配乐、脚步、光线等事件可直接用 `span`。有讲解的片段先依[配音流程](workflow.md)在本机按实际声音强制对齐，再从 `timeline.json` 取词。以下是可并入镜头表的字段示例，假设该行有「门开了」这几个字。

```json
{
  "timeline": "sound/timeline.json",
  "voice_offset": 0.4,
  "cues": [
    {"name": "open", "line": "l02", "phrase": "门开了", "show": "门缝里的亮线变宽，照到门外的人。"},
    {"name": "echo", "mode": "mood", "span": [93, 135], "show": "人已离开，风声留在空房。"}
  ]
}
```

```bash
S="$SKILL_DIR/scripts"
python3 "$S/story.py" edit.json --out cues.json
```

按 `name` 找到输出 `cues` 中的事件，把它的 `span` 交给动画、灯光或剪辑代码。一处定时，全片共用。片头给整条声音加的秒数填在 `voice_offset`。如果词时已经是成片秒数，省略这个字段。短语对应完整对齐词，同句重复用 `nth` 从 1 计数。一个句子有多个动作可用不同 `name`。不填 `phrase` 取首尾词。换声和剪停顿后重跑对齐，再重算事件。无旁白时省略 `timeline`，镜头表可以没有 `cues`。

例如实现门缝的亮光，用目标区间计算动画进度。若希望声音晚半拍出现，提前亮起，仍让观众在听到关键词时看到结果。

```python
import json
from pathlib import Path

events = {c["name"]: c["span"] for c in json.loads(Path("cues.json").read_text())["cues"]}
first, stop = events["open"]

def doorway(frame):
    t = min(1, max(0, (frame - first + 1) / (stop - first)))
    return t * t * (3 - 2 * t)
```

将渲染器真实显隐记录或回看测到的帧写成同一条提示的 `visible`，例如 `[36, 78]`。它与目标区间分开记录。对齐后每句至少保留一行供回看。时间完整覆盖、部分覆盖、错过和未标注分别记为 `covered`、`partial`、`miss`、`unknown`。不拿目标帧冒充可见帧。没有实际显隐记录时按图和原片判断。

- 动作句在说到「这一侧」时还找得到那一侧吗？「稀」和「密」有没有在同尺度下比较？有误时优先修动作、视线和尺度。时间覆盖不能证明画面正确。
- 氛围句用 `mode: "mood"`，看声音的提前、留白或反差产生什么感受。只有动作句会把时间错位列为提醒。未指定任务的行保留自由处理。配乐片也能用同一方法核对触地、熄灯或停顿。

## 粗剪和成片

故事片先静音看动作和情绪，再带配音和字幕正常播放一遍。第一次看的人能说出谁做了什么、为什么这样做、结尾回应了什么吗？若必须靠片外解释才懂，找出断在哪一镜。动作看不清就改镜头，缺动机或背景就按[叙事配音](workflow.md#叙事配音)补一句并同步字幕。用户要求无旁白时用画面和允许的声音交代。成片复查关键句是否听清、字幕是否来得及读完，揭晓时有无被文字抢先或遮挡。

使用 Python 3.10+、Pillow、FFmpeg 和 FFprobe。读取旁白词时还需要 NumPy。动态检查加 NumPy 和 `opencv-python-headless`。使用已备好的本地环境，缺包时可用临时环境。相对素材路径按 `edit.json` 所在目录解析。所有输出使用新目录。若还没配 Python 环境，有 uv 时可将下面的 `python3` 换成 `uv run --no-project --with numpy --with pillow --with opencv-python-headless python`。依赖已缓存时再加 `--offline`，不需调用云端视频服务。

```bash
S="$SKILL_DIR/scripts"
python3 "$S/review.py" rough.mp4 --edit edit.json --out rough-check --director --blind
python3 "$S/review.py" film.mp4 --edit edit.json --out final-check --director --motion
```

粗片和成片尺寸或帧率不同就用对应镜头表。真正没有音轨的走位试镜加 `--silent`。有音乐而无人声的成片照常检查音轨。也可在同一次运行组合三项。原有单独验片、`--at` 和 `--every` 用法保持不变。

1. 粗剪用 `--blind` 在 `blind/` 生成无声的 `watch.mp4` 和独立的 `index.html`，去掉音轨、外挂字幕、章节和源文件标题。优先用未烧解说字幕的画面。已有字幕可按下方边界遮住。产品界面文字、实景标牌等画内信息可保留。先看实片，确保没有意外泄题。
2. 在允许独立审片时，只给未读过脚本的审片者看 `blind/`，不透露题意、分镜、版本或预期答案。请对方先看一遍，讲最先记住的画面、哪里情绪变了、凭什么看出变化和何处走神。再带原声复核，听声音有没有抢先揭底或让动作更有分量。没有独立条件时如实记为自检，继续做完可验证部分。不向外发送未授权素材。
3. 在 `director.html` 导入同轮的 `recall.json`。反馈的来源按审片者自述标明。比较记住的画面与 `intent`，产品再做[看一遍复述](launch.md#看一遍复述)。留下观众主动提到的一镜，修最影响体验的一处再复看。成片评估需区分真实反馈、自检和自动测量。
4. `--director` 需要 `--edit`，生成 `line_ledger.json`、本地审片页及其 `stills/`。点「回看这段」可听原片前后各半秒，文件移动后可重选本地原片。逐项判断后点「保存审片记录」下载 `director-notes.json`。浏览器不支持的格式用本地播放器按帧号复查。表中只保留截图和测量时，别声称看过连续运动或听过声音。

## 动态与遮挡

`--motion` 的结果在 `review.json` 的 `motion`。程序将技术错误和复核提示分开。把疑点定位到具体镜头，保留有意的甩镜、停格、手绘节奏和闪光。无法测得的项目注明未测。阈值仅用于筛选回看的候选时点。

- 按镜头边界重置，缩至长边最多约 512 像素逐帧分析。查运动中前后都有变化的短暂停帧，局部相同像素连续明暗反转，以及同向运动持续约 0.12 秒以上且每秒接近一个画幅的段落。面积极小的闪烁、低纹理、旋转和多层视差仍需按原尺寸看。追踪的是画面运动，不能由此断定摄影机的实际速度。
- 按原始画幅每半秒左右抽一帧做 [CAMBI](https://github.com/Netflix/vmaf/blob/master/resource/doc/cambi.md) 色带测量，从 5 起提示回看。需要带相应 `libvmaf` 滤镜的 FFmpeg。不可用时标明未测，回看天空、雾和暗部渐变。
- 遮挡检查读取镜头表的 `overlays`。为字幕、标签和必须看清的主体分别标出 `caption`、`label`、`subject`。框按成片左、上、右、下的 0–1 坐标填写，运动时按实际范围分段。只对时间与面积同时重叠、至少一方为文字的框提示。没有边界时明确未测，不猜测字体轮廓或主体。单独的 `--blind` 也会使用已标注的字幕框。

```json
{
  "overlays": [
    {"name": "下方字幕", "role": "caption", "span": [0, 96], "box": [0.12, 0.82, 0.88, 0.96]},
    {"name": "门把手", "role": "subject", "span": [40, 72], "box": [0.54, 0.76, 0.61, 0.85]}
  ]
}
```

时间事件和多机位监看分别参考 [Motion Canvas](https://motioncanvas.io/docs/time-events/) 和 [Kdenlive](https://docs.kdenlive.org/en/cutting_and_assembling/editing.html)。本流程用本地文件、对齐结果和渲染器运行，无需安装这两个项目。
