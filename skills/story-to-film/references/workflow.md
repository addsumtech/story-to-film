# 从真实操作到两种剪法

## 先取得能回看的素材

用目标产品处理一组明确允许拍摄的输入。记录输入、关键操作、反馈、产物和素材出处。网页或原生应用拍实际界面，优先保留一次完整的输入到输出。命令行工具可用下面的采集器。若产品只接受本地附件，就说“选文件”或“附上”，避免暗示上传。用户要求连续实录时须保留真实录像，字符重放或动画不能替代。

需要多个片段才能讲清时，列出每一段实测到哪里。例如选中文件与输入问题在终端采集，实际计算在另一次会话执行，报告由原工具输出。片中保留可核对的输入和结论，交付时说明拼接、时间压缩和示意镜头。若得不到结果，先用有依据的镜头推进，缺失部分向用户索取源文件，不补造运行状态、速度或产品界面。

### 保留操作和反馈

保留原始记录，在剪辑副本中选取能说明操作的区域和时段。通用产品按[演示环境规则](launch.md#区分产品和演示环境)取景。以选文件为例，保留真实列表、选中状态、文件名和最终指令。裁掉无关的 `Enter / Tab / Esc` 帮助行、命令提示符和路径，跳过只显示 `@` 等搜索符号的瞬间。转场也可以直接跟着文件名移动。

如果快捷键本身就是卖点，保留按键和随后的真实变化。遇到会改变结论的报错、权限要求或失败状态，须让观众看见。裁切会破坏操作含义时，换机位或重新采集，别用虚构界面补画。

### 终端

令 `SKILL_DIR` 为收到的 Skill 目录的绝对路径。在独立工作目录运行。POSIX、Python 3.10+ 和 pyte 可用时，用下面的无副作用命令测试采集，再替换为已授权的产品命令。Windows 可用 WSL 或现成录像。

```bash
S="$SKILL_DIR/scripts"
python3 "$S/term_capture.py" --out capture.json --cols 52 --rows 10 --wait 1 -- python3 -c 'print("Report ready", flush=True)'
```

- 采集会真正启动命令。用 `--cwd` 指定干净的工作目录。使用 `--type-at 1 --type "问题"` 逐字输入，不自动回车。用 `--keys '[[1.2,"@"],[2.1,"\t","分镜.pdf"]]'` 在指定时点按键，第三项可以只在屏幕出现对应文字时按键。按键会触发真实操作，不替用户确认更新、购买、提交或发送。
- 依次读取 `frames[i].rows[y]` 的 `[text, style]`。等宽排版，`w:2` 占两列，`r:1` 反显，`cursor` 是列、行、可见性。保留选择前后的两帧，按相同坐标裁出重点。默认检查用户名、主目录和邮箱，可用 `--replace 'OLD=>NEW'` 遮盖等长或更短的识别信息。仍需人工检查每帧。
- 输入提示词的镜头不能证明产品完成了计算。保存原始结果文件，核对台词中每个数值的含义。没有命令行界面时，直接拍文档和真实产出。

## 叙事配音

复杂故事默认制作带配音和同步字幕的成片。先说清「谁想做什么、为什么改变、最后回应了什么」。用角色独白、对白或旁白补上画面难以交代的一环。已经有合适的对白就沿用。给关键动作、环境声和揭晓留出空白，避免逐镜解说或提前说破结局。

《万古一日》在开场提出把五千年放进一天的设想。到片尾，旁白只说「你看，天又亮了」。画面已经交代那道光是从舷窗透进来的。另一个例子里，白帆穿过岩拱，远处双塔分开，观众凭画面就能发现变化，可以全程无旁白。

按本机偏好选择音色，按角色和情境试读转折句。同一种声音可以在回忆时轻声慢说，在讲述跨越几代人的往事时沉稳开阔。将试读放回前后镜头听，再定语气和节奏。

## 有旁白

产品片先试读一句带有产品名和数字的台词。只在已经允许使用在线语音服务时把可公开文本发给该服务。无网络时使用现有配音、本地 TTS 或用户指定音轨。需要配音又没有可用声源时，保留可复配的时间线并说明缺口。

新建 `sound/script.json`，每句一个唯一文件名。标点和语言用观众会听到的版本。

```json
{"fps":30,"language":"zh","sequences":[{"name":"选择","lines":[{"id":"l01","text":"现在，天还没亮。"}]}]}
```

将 `SKILL_DIR` 指向有 `SKILL.md` 的目录，`S="$SKILL_DIR/scripts"`。先准备本地对齐模型，再选下面一种配音方式，每次用新目录。需要 FFmpeg。

### 本地强制对齐

不论由谁配音，先按句裁剪人声和停顿，再用 [Qwen3-ForcedAligner](https://huggingface.co/Qwen/Qwen3-ForcedAligner-0.6B) 对齐实际声音和朗读稿。模型只在准备时下载一次。已有录音对齐时无需联网，不会请其他声音代读。没有旁白的片子无需安装。

**Apple 芯片的 Mac** 用 [MLX 8-bit 版](https://huggingface.co/mlx-community/Qwen3-ForcedAligner-0.6B-8bit)，可以复用 VoxCPM2 的环境。

```bash
A="$HOME/.local/share/story-to-film/alignment"
D="$HOME/.local/share/story-to-film/voxcpm2"
P="$D/venv/bin/python"
test -x "$P" || uv venv --python 3.11 "$D/venv"
uv pip install --python "$P" "mlx-audio==0.6.12" "mlx==0.33.0" "transformers==5.27.1" scipy pillow
"$D/venv/bin/hf" download mlx-community/Qwen3-ForcedAligner-0.6B-8bit --revision 0e1a68e91d815300c7c9754b2a7639378b23db15 --local-dir "$A/Qwen3-ForcedAligner-0.6B-8bit"
```

**通用 CPU 环境** 用原版 PyTorch 权重，单独建环境，避免与 MLX 的依赖冲突。

```bash
A="$HOME/.local/share/story-to-film/alignment"
P="$A/venv/bin/python"
test -x "$P" || uv venv --python 3.11 "$A/venv"
uv pip install --python "$P" "qwen-asr==0.0.6" scipy pillow
"$A/venv/bin/hf" download Qwen/Qwen3-ForcedAligner-0.6B --revision c7cbfc2048c462b0d63a45797104fc9db3ad62b7 --local-dir "$A/Qwen3-ForcedAligner-0.6B"
export STORY_TO_FILM_ALIGN_MODEL_DIR="$A/Qwen3-ForcedAligner-0.6B"
```

已有权重可用 `STORY_TO_FILM_ALIGN_MODEL_DIR` 指定完整本地模型目录。下文的 `"$P"` 指上面选定的 Python。普通话用 `zh`，英语用 `en`，可在单句覆盖 `language`。日语和韩语在 MLX 环境需分别安装 `nagisa` 和 `soynlp`。每句最多 30 秒，长段落先按意群拆开。

- `text` 保留字幕原文。`spoken` 可单独控制气口。数字、缩写或专名有特殊读法时，在 `sound/lexicon.json` 写入对应关系，例如 `{"12":"十二","AI":"A I"}`。脚本会按读法合成并把时间映射回原文。给已有录音填写它实际读出的内容。
- `timeline.json` 的 `start` 和 `end` 是剪后音频片段范围。`words` 的每项含原文 `w`、开口时间 `t`、结束时间 `end`，均为相对整条旁白起点的秒数。中文通常按字、英文按词，词典中的读法按原文合并。句级 `voice.srt` 用首尾词的实测边界。
- 旧的 `.words.json` 不参与计算。改读法、替换声音、剪停顿或变速后，从新的干声重新对齐。仅添加片头时，给声音、字幕和画面切点加同一偏移。不要拿混入音乐的音轨做对齐。
- 缺少权重或时间异常时停止，核对报错句子的录音和实际读法，必要时拆句再跑。已合成的音频可按「已有录音」重用。模型结果仍需复听，尤其是连读、停顿后的第一个字和中英切换处。

### VoxCPM2 本地配音

在上面的 Mac 环境中另行准备 [VoxCPM2](https://github.com/OpenBMB/VoxCPM) 的 [MLX 8-bit 版本](https://huggingface.co/mlx-community/VoxCPM2-8bit)。已有本地权重时可以跳过下载，用 `VOXCPM2_MODEL_DIR` 指向模型目录。

```bash
D="$HOME/.local/share/story-to-film/voxcpm2"
uv pip install --python "$D/venv/bin/python" "soundfile==0.14.0"
"$D/venv/bin/hf" download mlx-community/VoxCPM2-8bit --local-dir "$D/VoxCPM2-8bit"
```

在新目录中准备好上面的 `sound/script.json`。确认 `sound/voice/` 尚未创建，将 `SKILL_DIR` 指向含有本 Skill 的 `SKILL.md` 的目录。

```bash
S="$SKILL_DIR/scripts"
D="$HOME/.local/share/story-to-film/voxcpm2"
"$D/venv/bin/python" "$S/voice_assemble.py" sound --voxcpm2
```

- 可用 `--instruct` 描述希望听到的声音，或用 `--ref-audio /path/to/reference.wav` 指定有权使用的本地录音。两项互斥，都优先于本机偏好。
- 未指定声音时，用 `script.json` 顶层的 `language`（例如 `zh`）匹配 `~/.local/share/story-to-film/preferences.json` 的 `voxcpm2.languages`。匹配时读取 `ref_audio`，相对路径从偏好文件所在目录算起。无匹配时沿用合成的第一句作为后续音色参考。合成时不联网，不自动切换到在线服务。
- 每句的原始录音保存在 `sound/voice/<id>.wav`。需要重读时，在新目录只放要重读的台词，用原来满意的 WAV 作参考。先听词组中间有没有意外停顿、儿化或漏字，再放回前后句中听一遍。
- `text` 用于字幕。可以给单句加 `spoken` 调整朗读标点或读法，另用整数 `seed` 试不同读法。保持原意，复听确认。逐词时间由本地对齐步骤自动生成。

#### 本地配音偏好

需要固定声音时，把自己的参考录音放在仓库外，在 `~/.local/share/story-to-film/preferences.json` 中设置 `voxcpm2.languages` 和 `voxcpm2.ref_audio`。写入已有文件时保留其他设置。下面的文件名仅为示例，按实际录音替换。

```json
{"voxcpm2":{"languages":["zh","zh-cn"],"ref_audio":"voices/mandarin.wav"}}
```

只在本机保存个人参考录音和偏好。工作流在试读时处理语气和停顿，脚本按语种匹配参考音频。没有本地偏好也可以合成新声音。

### 已有录音

把任意模型或真人的逐句录音放到 `sound/voice/l01.mp3` 或 `sound/voice/l01.wav`，每个 ID 只留一种格式。不需要提供时间戳文件。

```bash
"$P" "$S/voice_assemble.py" sound --gap 0.35 --seam 0.7 --end 2
```

### 在线 Edge TTS

如已获准使用在线 Edge TTS，在上面的环境安装 `edge-tts`，给上一条命令追加 `--edge-voice zh-CN-YunxiNeural`，使用尚无 `voice/` 的新工程。只有合成时向所选服务发送朗读稿。字幕仍在本地对齐。

### 检查旁白和字幕

读取输出 `sound/audio/voice.wav`、`sound/timeline.json` 和 `sound/voice.srt`。按实际发音安排镜头，过长先改台词。把声轨和字幕加上同一段前导偏移，切点按绝对时间取整到帧。需要用动作回应一个词时，按[声音与画面](screening.md)把这个偏移只记一次，复用 `timeline.json` 生成动作区间。混音时压低伴奏，复听专名、停顿和结尾。长句按意群拆开。复杂故事默认将字幕合成进画面，工程保留与成片同步的 SRT。用户指定外挂或无字幕时照办。`cut.py` 本身不烧字幕，导出时另行合成。

## 无旁白

只要纯配乐版时跳过配音、语音合成和旁白版。先静音剪出完整动作，让短标题指出任务，原物展示变化，下一镜接住结果。把旁白整段搬上屏会挤掉读证据的时间。按[看一遍复述](launch.md#看一遍复述)检查产品片，再把关键动作写进音乐节奏。观众读结果时减掉一层声音。音乐可以用同包的 `score.py` 另写。需要两个版本时共用相同的产品事实，各自确定切点和音乐。交付前用[制作工具](tools.md)检查成片。
