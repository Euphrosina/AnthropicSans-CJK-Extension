# AnthropicSans-CJK-Extension

> 一句话说完：给 Anthropic Sans 悄悄补上中文和繁体中文，西文的骨架原样留住，汉字一排一排乖乖坐好。

[![version 1.0.0](https://img.shields.io/badge/version-1.0.0-2f6f4f?style=flat-square)](./README.md#技术规格) [![42,573 glyphs](https://img.shields.io/badge/glyphs-42%2C573-3b6ea5?style=flat-square)](./README.md#它认识多少字) [![UPM 2000](https://img.shields.io/badge/UPM-2000-6a5acd?style=flat-square)](./README.md#技术规格) [![13,097 TC pairs](https://img.shields.io/badge/TC%20pairs-13%2C097-d98b2b?style=flat-square)](./README.md#遇到繁体它轻轻翻一页) [![GitHub stars](https://img.shields.io/github/stars/Euphrosina/AnthropicSans-CJK-Extension?style=flat-square)](https://github.com/Euphrosina/AnthropicSans-CJK-Extension/stargazers) [![license see upstream](https://img.shields.io/badge/license-see%20upstream-orange?style=flat-square)](./README.md#许可与授权)

它原本只认识拉丁字母，遇见汉字就只好装作没看见。这个仓库做的事很朴素：把 OPPO Sans 4.0 的简体中文字形、OPPO Sans 4.0 TC 的繁体字形，按比例搬到 Anthropic Sans 的坐标里，让同一段文字里 `Anthropic` 和「中文」站在一起时不高不矮、不胖不瘦。

它不吵不闹，也不替你做决定：默认写简体，你说要看繁体，它才轻轻翻一页。

> [!IMPORTANT]
> 仓库地址里的用户名已经替你填成 `Euphrosina`，不用再改啦。星星徽章要等仓库真正推到 GitHub 之后才会亮，本地预览时它是灰的，属于正常，不是它闹脾气。
>
> 其余五枚徽章不依赖仓库地址，推上去就能显示。

## 这里住着谁

按 GitHub 官方文档的说法，一篇 README 该先讲清楚「项目做什么、为什么有用、怎么开始、去哪求助、谁在维护」。那就照着这个顺序，慢慢说。

**它做什么。** 把一个只含西文的 TrueType 字体，扩成同时覆盖西文、简体中文、繁体中文的静态字体。拉丁字母、数字、标点仍然是原来的 Anthropic Sans，一个点都没有重画；新增的是汉字、中文标点、注音、全角字符和兼容汉字。

**为什么有用。** 排版时最怕两件事：一是中文掉进豆腐块，二是中西文混排时汉字忽然比字母大一圈。这份字体把两套骨架统一到同一个 `unitsPerEm` 上，汉字按全角宽度排齐，混排时不必再手动调字号。

**给谁用。** 写文档、做界面稿、排双语标题、或者只是想让代码编辑器里那句中文注释好看一点的人。它是一份字体文件，不是 npm 包，也不需要构建。

## 先看一眼长相

![同一段文字上下两行分别用简体字形与繁体字形排出的对照样张，含「天地玄黃 宇宙洪荒」「龍體國門 數據科學 繁體測試」等句子，以及一行中西文混排示例](./AnthropicSans-CJK-preview.png)

上面这张图是本仓库自带的样张，用相对路径引用。GitHub 会按当前分支自动转换相对图片路径，所以 fork 出去、切到别的分支、或者 `git clone` 到本地，图都还在。图片下方的这句说明也不是客套：万一图没加载出来，你至少知道它本该告诉你什么。

想看更细的差别，可以盯住「骨、直、令、次、海、曾、為、這、說、測、詞」这几个字，繁体行里的笔形和简体行并不一样。

## 把它抱回家

不需要装任何东西，只要把文件拿到手。

```bash
git clone https://github.com/Euphrosina/AnthropicSans-CJK-Extension.git
cd AnthropicSans-CJK-Extension
ls -lh *.ttf
```

预期会看到两个 `.ttf`，加起来约 30 MB：

```text
AnthropicSans-Regular-CJK.ttf      15M
AnthropicSans-Regular-CJK-TC.ttf   15M
```

然后按系统安装：

- **macOS**：双击 `.ttf`，在「字体册」里点「安装字体」；或者把文件放进 `~/Library/Fonts/`。
- **Windows**：右键 `.ttf`，选「为所有用户安装」；或者拖进 `C:\Windows\Fonts`。
- **Linux**：放进 `~/.local/share/fonts/`，再跑一次 `fc-cache -fv`。

装完如果软件还显示旧字形，把那个软件关掉重开一次就好，字体缓存偶尔需要被轻轻拍一下。

> [!NOTE]
> 两个文件都是普通 TrueType，单文件约 15 MB，远低于 GitHub 单个文件 100 MB 的限制，因此没有用 Git LFS。仓库里的 `.gitattributes` 只是把 `.ttf` 和 `.png` 标成二进制，免得 Git 好心地把它们当文本去比对。

## 第一次使用

最小的一步，先在网页里试：

```html
<p style="font-family: 'Anthropic Sans CJK', sans-serif; font-size: 20px;">
  Anthropic 中文排版 2026，简体与繁體都在。
</p>
```

预期结果：一行里 `Anthropic` 保持原来的字形，汉字以整齐的全角宽度跟上，没有豆腐块，也没有哪个字忽然冒出头。

在 CSS 里正式声明时，建议把两款都写上，让 TC 版做兜底：

```css
@font-face {
  font-family: "Anthropic Sans CJK";
  src: url("./AnthropicSans-Regular-CJK.ttf") format("truetype");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}

@font-face {
  font-family: "Anthropic Sans CJK TC";
  src: url("./AnthropicSans-Regular-CJK-TC.ttf") format("truetype");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
```

`font-weight` 只写 400。这份字体是静态字重，没有 100 到 700 的连续变化，写 `bold` 时浏览器会自己合成粗体，那是浏览器的主意，不是字体里真有另一套字形。

## 遇到繁体它轻轻翻一页

同一份主字体里，其实住着两套汉字：一套简体，一套繁体。共 13,097 个码位有简繁差异，两套字形都实打实地放在文件里，不是靠软件临时变形。

**它怎么知道该翻哪一页。** 字体里写了两条 OpenType 特性，说人话就是两个开关：

| 开关 | 谁会去按它 | 效果 |
| :--- | :--- | :--- |
| `locl` |  shaping 引擎按系统语言自动按 | 语言是 `zh-TW`、`zh-HK`、`zh-MO` 时，自动改用繁体字形 |
| `ss01` | 你手动按 | 不论什么语言，强制切到繁体字形 |

已用 HarfBuzz 实测过：默认输出简体字形；标成 `zh-tw` 或 `zh-hk` 后，整句都换成繁体；手动开启 `ss01` 结果一致。

**在常见软件里怎么用。**

- 大多数浏览器、macOS 和排版软件：把网页或段落的语言设成繁体中文，它自己就懂，不用你操心。
- 支持「字体特性 / Font Features」的编辑器（如 Figma、InDesign、部分 CSS 环境）：填 `ss01` 即可。
- CSS 里也可以写死：`font-feature-settings: "ss01" 1;`
- 完全不认特性、也不看语言的软件：请直接装 `AnthropicSans-Regular-CJK-TC.ttf`，那一版把繁体字形设成了默认，老老实实，一开门就是繁体。

**顺带解释一个小名词。** `GSUB` 是字体里负责「把 A 换成 B」的那张表；`cmap` 是「字符到字形」的门牌号。主字体的门牌号默认指向简体字形，`ss01` 与 `locl` 只在渲染时临时改道，文件本身没有被动过。TC 版则是把门牌号直接改到了繁体字形上，所以两套方法互不打架。

## 技术规格

| 项目 | 数值 |
| :--- | :--- |
| 字体格式 | TrueType，静态单字重 |
| 字重 | Regular 400 |
| `unitsPerEm` | 2000 |
| 字形总数 | 42,573 |
| 字符映射数 | 29,278 |
| 简繁差异替换 | 13,097 |
| `GSUB` lookup 数 | 24 |
| 汉字全角步进 | 1988 单位 |
| 垂直度量 | ascent 2018 / descent -704 |
| 主字体大小 | 15,501,120 字节 |

`unitsPerEm` 可以理解为「一个 em 被切成多少格」。原 Anthropic Sans 是 2000 格，OPPO Sans 是 1000 格，所以中文轮廓整体乘了 2 才搬过来；垂直度量也一并按汉字的实际上下边界重算过，避免行高把字切掉。

## 它认识多少字

| 范围 | 收录数 |
| :--- | :--- |
| CJK 统一汉字 U+4E00–U+9FFF | 20,976 |
| 扩展 A 区 U+3400–U+4DBF | 6,582 |
| 非基本平面（扩展 B 及以后） | 202 |
| 中文标点 U+3000–U+303F | 24 |
| 注音符号 U+3100–U+312F | 37 |
| 全角与半角形式 U+FF00–U+FFEF | 100 |
| 兼容汉字 U+F900–U+FAFF | 14 |
| 基本拉丁 U+0020–U+007E | 95 |
| 拉丁补充 U+0080–U+00FF | 96 |

`cmap` 一共写了四张子表：两张 format 4 管基本平面，两张 format 12 管全部码位，因此扩展区的字也能被找出来。四个子表指向同一个字形集合，不存在「浏览器认得、办公室软件不认得」的分叉。

## 两只字体的分工

| 文件 | 默认字形 | 适合谁 |
| :--- | :--- | :--- |
| `AnthropicSans-Regular-CJK.ttf` | 简体 | 支持语言或字体特性的环境，一份走天下 |
| `AnthropicSans-Regular-CJK-TC.ttf` | 繁体 | 只读默认字形的软件，或就是想一直看繁体 |

两款的字符覆盖、字形总数、度量完全一致，差别只在 `cmap` 默认指向哪一套汉字，以及字体内部的名字。装了主字体又装 TC 版也不会冲突，它们在系统里是两个不同的家族名。

## 有几件小事想先说清楚

- **扩展 B 区是随源字体来的。** 非基本平面只收录了上游 OPPO Sans 4.0 已有的 202 个字，例如 U+20000 本身并不在里面。遇到极生僻的人名地名，仍可能显示豆腐块，这不是合并出了错，是原材料里就没有。
- **字重是固定的。** 上游 OPPO Sans 是可变字体，本仓库按 `wght = 400` 做了静态实例化，取的是 Regular 一档。
- **西文一个点没动。** 拉丁字形、原有的 `aalt`、`case`、`liga`、`frac`、`tnum` 等特性都保留着；新增的只有 `ss01` 和 `locl`。
- **提示指令清掉了。** 中文轮廓缩放后，原本为 1000 格写的 hinting 不再适用，已替换为空指令，改由渲染引擎自行处理，免得笔画被拉歪。
- **名字是新的。** 字体内部改叫 `Anthropic Sans CJK` 与 `Anthropic Sans CJK TC`，不会和系统里已有的 OPPO Sans 或 Anthropic Sans 抢名字。

## 仓库里都有什么

全部用相对链接写成，clone 下来也能点得动。

- [`AnthropicSans-Regular-CJK.ttf`](./AnthropicSans-Regular-CJK.ttf) —— 主字体，简体默认，可切换繁体
- [`AnthropicSans-Regular-CJK-TC.ttf`](./AnthropicSans-Regular-CJK-TC.ttf) —— 繁体默认版
- [`AnthropicSans-CJK-preview.png`](./AnthropicSans-CJK-preview.png) —— 简繁对照样张
- [`README.md`](./README.md) —— 你正在读的这一篇
- [`.gitattributes`](./.gitattributes) —— 告诉 Git 哪些文件别当文本看

GitHub 会从二级以上标题自动生成大纲，点开文件右上角的 Outline 就能跳章节，所以这里没有再手抄一份容易过期的目录。每个标题也都自带锚点，可以直接把 `#技术规格` 这样的链接发给别人。

## 遇到问题去哪找人

- 字形缺字、切换不生效、某款软件里显示异常：请到 [Issues](https://github.com/Euphrosina/AnthropicSans-CJK-Extension/issues) 说一声。附上软件名、系统版本和一句能复现的文字，会比一句「不显示」好用得多。
- 想聊聊排版、想晒晒用它排出来的页面：[Discussions](https://github.com/Euphrosina/AnthropicSans-CJK-Extension/discussions) 常开门。
- 关于凭证的安全问题请不要在公开 Issue 里贴任何密钥，私信维护者更合适。

## 想帮它变得更好

欢迎 PR，也欢迎只提一个错别字。几个最用得上的方向：

- [ ] 补齐扩展 B 以后的生僻字
- [ ] 增加 400 以外的静态字重
- [ ] 在更多编辑器里实测 `ss01` 与 `locl` 的表现，把结论补进上表
- [ ] 做一张更长的简繁对照样张

改动前请先开个 Issue 说一句打算做什么，免得两个人同时给同一个字补笔画，那场面会有点可爱但很浪费。

## 许可与授权

本仓库只分发字体构建产物与说明文档，**不重新授权上游字体**。

- 西文字形来自 Anthropic Sans，中文字形来自 OPPO Sans 4.0 与 OPPO Sans 4.0 TC，各自的权利归各自的权利人。
- 这是一份衍生作品，能否使用、能否再分发、能否商用，请以两套上游字体的原始许可条款为准；使用前请自行核对。
- 本仓库没有擅自附上一份 `LICENSE`，也不会替上游声称 MIT 或 OFL。宁可留白，也不替别人点头。
- README、样张与 `.gitattributes` 由本仓库维护，可随仓库一起引用。

## 参考

写这一篇时，结构按 GitHub 官方文档对 README 的建议来安排：先讲项目做什么与为什么有用，再给可复制的上手步骤、最小示例与预期结果，最后交代求助渠道、贡献方式与授权；仓库内文件一律用相对链接，图片写有实际信息量的替代文本，长说明留在本文而不塞进 Wiki。

- [About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)
- [Basic writing and formatting syntax](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax)
- [Adding a workflow status badge](https://docs.github.com/en/actions/monitoring-and-troubleshooting-workflows/adding-a-workflow-status-badge)
- [shields.io](https://shields.io/) —— 顶部徽章的静态与动态写法

<details>
<summary>给维护者的一小段：怎么把这一包推上去</summary>

以下操作在你自己的电脑上做，用 `gh auth login` 或 Git Credential Manager 完成登录。不要把任何访问令牌写进命令、远程地址或配置文件，也不要把它贴进对话里。

```bash
cd AnthropicSans-CJK-Extension
# 用户名 Euphrosina 已经写进 README，这一步跳过就好

git init
git add .gitattributes README.md *.ttf *.png
git commit -m "Add Anthropic Sans CJK extension fonts and README"
git branch -M main

# 方式一：装了 GitHub CLI，一条命令建仓并推送
gh repo create AnthropicSans-CJK-Extension --public --source=. --push

# 方式二：先在网页上建好同名空仓库，再补远程地址
# git remote add origin https://github.com/Euphrosina/AnthropicSans-CJK-Extension.git
# git push -u origin main
```

推完回到仓库首页，把 `Euphrosina` 是否替换干净、星星徽章是否亮着、样张是否显示，顺手看一眼就好。

</details>
