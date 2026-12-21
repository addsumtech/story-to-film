// Public shot recipes. Durations are defaults; all cue positions are relative to the shot.
const trail = {
  labels: ["起点", "松林", "溪谷", "林线", "北坡", "垭口", "冰湖", "营地"],
  values: [1200, 1860, 1610, 2560, 2320, 3260, 2780, 1820],
  index: 5, to: 3860, unit: "m"
};

const shots = {
  edit: {
    title: "改一个数字", tag: "输入与反馈", seconds: 3.6, poster: .42,
    note: "只选中发生变化的字位。落键后，对应的数据点升起，其余位置保持不动。",
    props: trail
  },
  ridge: {
    title: "折线成山", tag: "数据与空间", seconds: 6, poster: .754,
    note: "从上一镜的折线出发。镜头沿等高线向前，日光从选中的数据点后方升起。",
    props: trail
  },
  dot: {
    title: "落在句点", tag: "形状转场", seconds: 3.2, poster: .79,
    note: "让山顶的太阳落到文件名的点上。前后两段文字可换成品牌名或域名。",
    props: {stem: "群山之间", suffix: "pptx"}
  },
  focus: {
    title: "点按与反馈", tag: "界面特写", seconds: 4, poster: .59,
    note: "镜头先跟随指针，再让操作结果占据视线。可换成自己的同尺寸前后截图。这里是配色示意。",
    props: {before: "", after: "", target: [.795, .5], zoom: 1.23}
  },
  revise: {
    title: "中途改口", tag: "指路与代操作", seconds: 10, poster: .935,
    note: "先指给你看，再把同一组数据转成横条。停一拍，改口把图例移到右侧。可换数据和台词，画面为功能示意。",
    props: {
      title: "咖啡销量（杯）", control: "图表类型",
      labels: ["美式", "拿铁", "冷萃"], series: ["本周", "上周"],
      values: [[96, 68], [128, 103], [72, 52]],
      lines: ["在哪儿换图表？", "改成横条，图例放下面", "等等", "图例还是放右边"]
    }
  },
  reframe: {
    title: "同页换画幅", tag: "构图与排版", seconds: 5, poster: .56,
    note: "画布由横转竖，标题和景物分别寻找落点。尺寸改变时保留字形比例。",
    props: {title: "群山之间", subtitle: "山野手记", image: "", ratios: ["16:9", "3:4", "9:16"]}
  },
  trace: {
    title: "引文溯源", tag: "证据与结论", seconds: 4.8, poster: .85,
    note: "先读原话，再沿批注找到决定。保留关键词在原文里的位置，避免观众来回寻找。",
    props: {source: "徒步手记", quote: "越过垭口，天色已暗。\n冰湖以南有一块平地，\n背风，离水源也近。", mark: "冰湖以南", label: "扎营地点", result: "冰湖南岸"}
  },
  portal: {
    title: "光环入字", tag: "片头与片尾", seconds: 5, poster: .89, fx:true,
    note: "先靠近吸积盘，再退到片名里。mark 指定由光环代替的那个字，reverse 可以反向穿入。",
    props: {title:"Topic", mark:"o", subtitle:"to Video", label:"从选题到成片", reverse:false}
  },
  ribbon: {
    title: "胶片播放键", tag: "作品集与片头", seconds: 3.8, poster: .61, fx:true,
    note: "八格胶片沿三道圆弧折成播放键。可换成自己的画面，或让导出脚本从一条视频取帧。",
    props: {images:[], video:"", rim:"#ff611b"}
  },
  pulse: {
    title: "声波成环", tag: "声音与粒子", seconds: 4.6, poster: .32, fx:true,
    note: "两束粒子随音量起伏，收束成光环。默认用模拟振幅。可传音量数组，或在导出时从音频取样。",
    props: {audio:"", levels:[], caption:""}
  },
  gravity: {
    title: "引力双弧", tag: "视角与光路", seconds: 4.8, poster: .86, fx:true,
    note: "先在俯视图标出一片气体，再将视线贴近盘面，看它的像分成上下两道弧。可换标记颜色。",
    props: {tint:"#10a2ff"}
  },
  rays: {
    title: "双光路追踪", tag: "剖面与解释", seconds: 3.6, poster: .82, fx:true,
    note: "由双弧退到侧视示意。光点从同一处出发，沿两条路径绕行。沿用原片的固定视角，可换光线颜色。",
    props: {tint:"#10a2ff"}
  },
  sweep: {
    title: "斜向扫光", tag: "全屏换景", seconds: 1.2, poster: .5, fx:true,
    note: "一道冷暖相接的斜光擦过，前一幕换成下一幕。可指定前后两张图，按画幅居中裁切。",
    props: {before:"", after:"", tint:"#10a2ff"}
  },
  dawn: {
    title: "光环变日出", tag: "天体与山景", seconds: 5.6, poster: .65, fx:true,
    note: "光环缩向地平线，山脊升起遮住它，阳光再从山后透出。可与前后的双弧和文件名连用。",
    props: {tint:"#10a2ff"}
  },
  sunfile: {
    title: "太阳落进文件名", tag: "日出与交付", seconds: 3.2, poster: .77, fx:true,
    note: "把日出的太阳留在画面里，落到文件名或域名的点上。落点随字宽改变。",
    props: {stem:"final", suffix:"mp4"}
  },
  glass: {
    title: "玻璃滤光片", tag: "材质与幻灯片", seconds: 3.6, poster: .7, fx:true,
    note: "从句点进入三片玻璃，随视角变化看折射和投影，再拉远到演示页。可用 image 接自己的页面。",
    props: {stem:"final", suffix:"mp4", title:"色彩与光", subtitle:"减色混合", image:""}
  },
  curl: {
    title: "卷页换景", tag: "翻页与揭示", seconds: 2.4, poster: .46, fx:true,
    note: "纸张沿斜轴卷起，背面透出油墨，阴影扫过下一页。可换成两张自己的图，完整保留版面。",
    props: {before:"", after:"", title:"色彩与光", subtitle:"减色混合", reveal:"从光到影"}
  },
  wall: {
    title: "弧形影片墙", tag: "作品集与收尾", seconds: 4.2, poster: .48, fx:true,
    note: "镜头掠过弧形画墙，再推进主画面。images 提供周围画面，image 单独指定中央主画面。",
    props: {images:[], video:"", image:""}
  }
};

function optionsFor(id, data = {}) {
  if (!Object.hasOwn(shots, id)) throw Error("Unknown shot: " + id);
  const defaults = shots[id].props;
  if (!data || typeof data !== "object" || Array.isArray(data)) throw Error("Expected a JSON object");
  for (const k of Object.keys(data)) {
    if (!Object.hasOwn(defaults, k)) throw Error("Unknown property: " + k);
  }
  const p = {...defaults, ...data};
  const requireValue = (ok, hint) => { if (!ok) throw Error(hint); };
  const text = x => typeof x === "string" && x.trim().length > 0;
  const finite = x => typeof x === "number" && Number.isFinite(x);
  for (const [k, v] of Object.entries(defaults)) {
    if (typeof v === "string") requireValue(text(p[k]) || (!v && p[k] === ""), k + " 应为文本");
    if (Array.isArray(v)) requireValue(Array.isArray(p[k]), k + " 应为数组");
  }
  for (const key of ["tint", "rim"]) {
    if (key in p) requireValue(/^#[0-9a-f]{6}$/i.test(p[key]), key + " 请使用 #RRGGBB 色值");
  }
  if (id === "portal") {
    requireValue(Array.from(p.mark).length === 1 && p.title.includes(p.mark), "mark 要填标题中的一个字");
    requireValue(typeof p.reverse === "boolean", "reverse 应为 true 或 false");
  } else if (id === "ribbon" || id === "wall") {
    const count = id === "ribbon" ? 8 : 20;
    requireValue(p.images.length <= count && p.images.every(text), "最多提供 " + count + " 张图片");
    requireValue(!p.video || !p.images.length, "video 和 images 只填一个");
  } else if (id === "pulse") {
    requireValue(!p.audio || !p.levels.length, "audio 和 levels 只填一个");
    requireValue(p.levels.length <= 4096 && p.levels.every(v => finite(v) && v >= 0 && v <= 1),
      "levels 最多填 4096 个 0 到 1 之间的音量值");
  } else if (id === "edit" || id === "ridge") {
    requireValue(p.values.length >= 2 && p.values.length <= 12 && p.labels.length === p.values.length &&
      p.labels.every(text) && p.values.every(finite) && finite(p.to), "提供 2–12 个数值和同样数量的标签");
    requireValue(Number.isInteger(p.index) && p.index >= 0 && p.index < p.values.length &&
      p.to !== p.values[p.index], "index 从 0 开始，to 应与原值不同");
  } else if (id === "revise") {
    requireValue(p.labels.length >= 2 && p.labels.length <= 5 && p.labels.every(text) &&
      p.series.length === 2 && p.series.every(text), "请提供 2–5 个类别和两个系列名称");
    requireValue(p.values.length === p.labels.length && p.values.every(pair => Array.isArray(pair) &&
      pair.length === 2 && pair.every(v => finite(v) && v >= 0)) && p.values.some(pair => pair.some(v => v > 0)),
      "每个类别需要两个非负数，至少一个数大于零");
    requireValue(p.lines.length === 4 && p.lines.every(text), "请按指路、操作、停顿、改口的顺序写四句短话");
  } else if (id === "trace") {
    requireValue(!p.mark.includes("\n") && p.quote.split("\n").some(line => line.includes(p.mark)),
      "标注必须出现在原文的同一行中");
  } else if (id === "focus") {
    requireValue(!!p.before === !!p.after, "请同时提供 before 和 after 两张截图");
    requireValue(p.target.length === 2 && p.target.every(v => finite(v) && v >= 0 && v <= 1),
      "target 是截图内 0 到 1 的归一化坐标");
    requireValue(finite(p.zoom) && p.zoom >= 1 && p.zoom <= 5, "zoom 取 1–5");
  } else if (id === "reframe") {
    requireValue(p.ratios.length >= 2 && p.ratios.length <= 5 && p.ratios.every(r => {
      if (!text(r) || !/^[1-9]\d{0,3}:[1-9]\d{0,3}$/.test(r)) return false;
      const [w, h] = r.split(":");
      return w / h >= .4 && w / h <= 2.5;
    }), "请提供 2–5 种画幅，比值介于 0.4 和 2.5 之间");
  }
  return p;
}

globalThis.StoryToFilmCatalog = {shots, optionsFor};
