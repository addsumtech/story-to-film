# Director’s Library · 导演参考库

**先说清楚哪一秒出了问题。** 比如「看见了推荐，没看见为什么」或「剪到第三座城，就忘了为什么要出发」。按下表只打开相关的一组。已有用户指定的参考片时，先看指定片，再从这里找一个解同一道题、拍法却不同的例子。

| 现在的问题 | 第一件要试的事 | 片号和片名 |
|---|---|---|
| [看完知道产品做了什么吗](proof.md) | 把要求放到能核对的结果旁 | 01 Astra、02 For Every Goal、03 F-150 Lightning、04 Magic Share、05 Gemini |
| [凭什么相信这个结论](signal.md) | 从答案找到原句，或从样本走到统计 | 06 Search On、07 SAP、08 Twilio CEP、09 Trusted Communications、10 Volvo 360c |
| [抽象能力怎样拍得能摸到](material.md) | 找接触点、尺度和中间状态 | 11 Spline、12 Dream Makers、13 iPhone Air、14 MacBook Neo、15 Mac mini |
| [哪些字能动，哪些要留给人读](type.md) | 先把最重要的一句完整读一遍 | 16 Creator Studio、17 Mac Studio、18 Time Is Precious、19 Galaxy A、20 AirPods Pro 3 |
| [两镜怎样接成同一个动作](motion.md) | 先撤掉滤镜，看方向和速度 | 21 You Can’t Stop Us、22 Spinning Cups、23 Old Spice、24 Procreate Dreams、25 A Coke Is a Coke |
| [进入想象后怎么回来](space.md) | 先确定回来时认得出的物件 | 26 AirTag、27 Keep Dreaming、28 The Gifting Hour、29 Avata 2、30 Open Spaces |
| [几代人怎样在几秒内交接](time.md) | 先拍清第一次，再省略年份 | 31 The Great Chase、32 Best Job、33 Godzilla Baby、34 Dream Crazier、35 Boundaries |
| [故事该把什么留到最后](story.md) | 分清要藏的是答案、动机还是选择 | 36 The Letter、37 Snapper、38 Join the Flip Side、39 Crocodile Inside、40 TSB Friends |
| [结果出现以后还拍什么](after.md) | 跟到一次使用或一次回应 | 41 Galaxy Note8、42 Young Love、43 Webflow、44 School of Motion、45 Air 3S |
| [怎样让一座城有记忆点](place.md) | 找一个当地特有、可以复述的动作 | 46 Nothing Beats a Londoner、47 Airbnb、48 Printing Trees、49 Mavic 4 Pro、50 Just Eat |

## 从选片到一镜

1. 选同一组中处理方式相反的两条。用一句话写清楚「观众先看哪里，哪个动作把眼睛带走，到下一镜能多知道什么」。若只得到“高级、电影感、快切”，还没找到可拍的东西。
2. 让新片自己的素材决定拍法。定下保持不变的一项和要变化的一项，写出可核对的结果。选一个能推翻自己的检查，如「如果拿掉配乐就以为系统替人编了经历，这版退回」。
3. 试争议最大的一处和前后各一镜。控制时长、声轨和材料，只换一个叙事决定。先正常速度看，再静音看。情绪片看哪一镜有余味，产品片还要验证[看一遍复述](../launch.md#看一遍复述)。记录取舍即可，除非用户要研究报告，不逐条讲参考片。

## 按创作需要试镜

- **情绪和回应**　[画师与画中人](response.md)。从笔尖走进山河，再退到纸外。看最后两秒怎样改变开场那一笔的意思。
- **叙事片**　[同一场日出的两种剪法](trial.md)。把揭晓的位置往前挪，比较观众先看见空旷的天际线，还是先认识正在等待的人。
- **长时间与短镜头**　[圆明园的三个尺度与五千年的一组镜头](history.md)。先找空间里的定点，再决定哪几帧能省。含两套等长的节奏草案。
- **新技术**　[21 个 Astra 社区实验](community.md)。C01–05 看空间与方向，C06–11 看时间与物理反馈，C12–15 看动作标注与比较，C16–21 看数据与证据。技术自述和实际画面分开。

## 离线翻阅

在本技能的根目录运行 `python3 scripts/directors.py --out work/导演参考库/index.html`，用浏览器打开生成的文件。可搜索片名、动作或问题，也可以在地址末尾加 `#response` 看画师与画中人，加 `#history` 看历史试镜，或加 `#n31` 直接打开第 31 支。笔记随页面保存，回看原片需要联网。再次生成请换一个文件名。

[选片、版本与声音测量](sources.md) · [导演与试镜](../direction.md)
