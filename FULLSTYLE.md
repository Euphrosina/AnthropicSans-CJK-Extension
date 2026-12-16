# 全风格版说明 / Matching-Latin Branches

中文在前，英文摘要在后。这两枚是把上一版的**西文也换成同一支笔**的分支：仿宋与楷体的中文源本来各自带着同源的拉丁字形，上一版只请了中文进门，这一版把西文也请了进来。[`STYLE-BRANCHES.md`](./STYLE-BRANCHES.md) 讲上一版，这一篇只讲新补的那一半。

## 两枚新客

| 文件 | 西文与中文同出 | 家族名 | 大小 |
| :--- | :--- | :--- | ---: |
| `AnthropicSans-Regular-CJK-Fangsong-Full.ttf` | 朱雀仿宋（技术预览 0.212） | `Anthropic Sans CJK Fangsong Full` | 约 22.4 MB |
| `AnthropicSans-Regular-CJK-Kai-Full.ttf` | 糯楷 Nuokai（基于霞鹜文楷） | `Anthropic Sans CJK Kai Full` | 约 23.3 MB |

名字里的 **Full 指西文也换成同一副笔意，不是字符覆盖变多**。九枚字体在系统里各叫各的名字，一起装不打架。两枚仍是 UPM 2000、全角步进 1988、Regular 400、42,573 字形 / 29,278 码位。

## 怎么补的西文

以两枚风格分支为底，只替换 `cmap` 中**非 CJK 区段**码位所指向的字形轮廓：

- 倍率取 `2000 / 1000 = 2.0`，即 UPM 对齐，x 与 y 等比，不拉伸不压扁；缩放后在基底原本的步进格里水平居中。于是字形名、步进、`cmap`、`GSUB`、`GPOS`、`STAT`、垂直度量与字形顺序**全部不动**，行宽、换行位置、中西混排的 advance 序列与基底逐位一致。
- 复合字形先展开成简单轮廓再缩放，缩放后失效的 hinting 指令不迁移。
- **中文轮廓逐点零变化**：27,840 个 CJK 码位、27,840 枚字形全量比对，差异 0。也就是说，这两枚不是新画了一套字，只是把上一版留下的那半扇门补上了。
- 基本拉丁 94 枚可见字形（外加空轮廓的 `space`）全部换笔；`A`、`l`、`O` 逐枚验过。`ss01` 与 `locl` 的 lookup 一根没动，`ss01` 实测仍切到 `t_` 字形。
- HarfBuzz 混排、Pillow 实渲染、轮廓可读性、垂直度量，**50 项验收全通过**。

## 覆盖到哪儿

| 分支 | 非 CJK 码位 | 换成同源西文 | 沿用原本骨架 |
| :--- | ---: | ---: | ---: |
| 仿宋全风格 | 1,438 | 1,043（72.5%） | 395 |
| 楷体全风格 | 1,438 | 326（22.7%） | 1,112 |

仿宋源自带的拉丁很齐：基本拉丁 95、拉丁补充 96、拉丁扩展 A 127、希腊 77、西里尔 170，还有大部分常用标点与符号。没换的是少数扩展 B、组合音符、数学符号与几何符号。

糯楷源只带了 95 个基本拉丁、31 个标点和 12 个数字形式，所以**英文字母、数字与 ASCII 标点都换了笔**，但重音字母、希腊、西里尔仍沿用原本骨架；遇到 `café`、`Ω` 这类字符，会看到风格不同的字母并排。这是上游糯楷的覆盖边界，不是合并漏了。

> [!NOTE]
> 原本两枚风格分支的西文是几何无衬线 Anthropic Sans，中文是仿宋或楷体，属于刻意的混搭。这一版给想要「中西文同一支笔」的人多一个选择；喜欢原来那副干净无衬线的，继续用原来两枚就好。

## 授权，接着上一版说

新补的西文与上一版的中文来自**同两路源**，没有引入第三方：

- 仿宋全风格：Zhuque Fangsong (technical preview)，Copyright 2023 JadeFoci，[SIL OFL 1.1](./OFL-1.1.txt)。
- 楷体全风格：Nuokai，基于 LXGW WenKai v1.510、Klee One 与 Gaegu，Copyright 2021-2026 LXGW 及各上游作者，[SIL OFL 1.1](./OFL-NUOKAI.txt)，保留名详见该文件。
- 未覆盖的西文兜底轮廓仍是 Anthropic Sans 与 OPPO Sans 4.0 的骨架，权利归各自权利人，能否使用、再分发、商用请核对原始条款，本仓库不替它们点头。

含 OFL 字形的衍生字体分发时须附上许可全文与版权声明、不得使用保留名作字体名，且衍生部分须以 OFL 1.1 授权。两枚字体的 `name` 表 ID 0 都写入了署名，两份许可全文随仓库与发布包附带。

## 复现

```bash
python3 scripts/build_fullstyle_branches.py       # 合成两枚全风格版
python3 scripts/verify_fullstyle_branches.py      # 50 项验收
python3 scripts/render_fullstyle_specimens.py     # 出三张样张
```

需要 `fonttools`、`Pillow`、`uharfbuzz`，以及本机朱雀仿宋与 `Nuokai-Regular.ttf`。台账是 `build_fullstyle_branches_report.json` 与 `verify_fullstyle_branches_report.json`。

---

**English summary.** Two more branches give the Fangsong and Kai families matching Latin outlines taken from the same sources as their Chinese outlines. Only non-CJK glyph outlines are replaced, at a 2.0 UPM-aligned scale centred in the original advance cell; glyph names, `cmap`, `hmtx`, GSUB/GPOS, `STAT`, metrics and glyph order are untouched, so HarfBuzz advances match the base font position by position. All 27,840 CJK codepoints were compared point by point with zero change; 94 visible Basic Latin glyphs were replaced; 50 of 50 checks pass.

"Full" means the Latin shares the brush, not wider coverage. Fangsong Full replaces 1,043 of 1,438 non-CJK codepoints (Basic Latin, Latin-1, Latin Extended A, Greek, Cyrillic mostly covered); Kai Full replaces 326 (all ASCII letters, digits and punctuation, but Nuokai ships almost no accented Latin, Greek or Cyrillic). Both are OFL 1.1 derivatives of the same two sources already credited in the repo, with license texts and name-table attributions attached; Anthropic Sans and OPPO Sans fallback outlines stay under their original holders' terms.
