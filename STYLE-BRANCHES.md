# 风格分支说明 / Style Branches

中文在前，英文摘要在后。这两枚是 `AnthropicSans-CJK-Extension` 的**风格分支**：西文仍是原来的 Anthropic Sans，换的只有汉字那一副骨架。原有的 `AnthropicSans-Regular-CJK.ttf` 与 `-TC.ttf` 一个点没动。

## 两枚新客

| 文件 | 中文骨架 | 家族名 | 大小 |
| :--- | :--- | :--- | ---: |
| `AnthropicSans-Regular-CJK-Fangsong.ttf` | 朱雀仿宋（技术预览 0.212） | `Anthropic Sans CJK Fangsong` | 约 22 MB |
| `AnthropicSans-Regular-CJK-Kai.ttf` | 糯楷 Nuokai（基于霞鹜文楷） | `Anthropic Sans CJK Kai` | 约 23 MB |

三枚家族名互不相同，一起装不打架。两枚都是静态单字重 Regular 400、UPM 2000、全角步进 1988、垂直度量 2018 / -704，与基底完全一致。

## 怎么换的骨架

基底的中文轮廓叫 `s_uniXXXX`（简体侧）与 `t_uniXXXX`（繁体侧），`GSUB` 里第 23 号 lookup 把两者牵起来，由 `ss01` 与 `locl` 按需按下。分支只做一件事：把 CJK 区段里的字形轮廓换成风格源的轮廓，西文字形、拉丁扩展、`cmap`、`hmtx`、`GSUB`、`GPOS`、`STAT`、垂直度量一律不动。

- 源字体都是 UPM 1000，轮廓按 `目标步进 / 源步进` 等比缩放后在目标格子里水平居中，不拉伸也不压扁；组合音符沿用全角倍率。
- 复合字形先展开成简单轮廓再缩放，缩放后失效的 hinting 指令不迁移。
- 字形总数仍是 **42,573**，码位仍是 **29,278**，逐码位比对：`cmap` 指向与全部步进变化都是 0。
- HarfBuzz 实测混排的 advance 序列与基底逐位一致；`fc-scan` 与 Pillow 实渲染都过。**50 项验收全通过**。

## 覆盖了哪些字

| 分支 | 换掉的轮廓 | 对应基底码位 | 沿用 OPPO Sans 骨架 |
| :--- | ---: | ---: | ---: |
| 仿宋 | 18,902 | 11,195 / 27,840（40.2%） | 16,645 个码位 |
| 楷体 | 40,826 | 27,776 / 27,840（99.8%） | 64 个码位 |

仿宋源是技术预览版，只收了 11,009 个统一汉字、88 个平假名、93 个片假名、20 个 CJK 标点与少量全角形式，**日常用字、假名、标点都齐**，但扩展 A 与生僻字大多沿用原本的黑体骨架；遇到极生僻的人名地名，会看到某一两个字忽然变回黑体，这是覆盖缺口，不是合并出了错。楷体源覆盖几乎满格，不存在这个问题。

> [!NOTE]
> 中途试过把「剔骨仿宋」拿来补仿宋的生僻字，两路仿宋的笔意差得明显，同一行里粗细会打架，所以撤了。宁可留一处说明白的缺口，也不做一张割裂的脸。

## 简繁开关还在，但不再翻页

`ss01` 与 `locl` 的 lookup 一根没动，13,097 对 `s_` → `t_` 映射仍会执行，`ss01` 实测仍切到 `t_` 字形。但两路风格源都只提供 SC（简体）一套地区笔形，没有台标笔形可用，所以**简繁两侧强制共轮廓**：开关还在，视觉上不会有任何变化。

这是源字体的限制，不是偷懒。想看真正的简繁笔形差异（骨、直、令、次、海、曾那些字），请继续用仓库原有的 `AnthropicSans-Regular-CJK.ttf` 与 `-TC.ttf`。

## 授权，认真说

主仓库的README 写过「宁可留白，也不替别人点头」；这两枚分支因为引入了 OFL 1.1 字形，不能只留白：

- **仿宋骨架**：Zhuque Fangsong (technical preview)，Copyright 2023 JadeFoci，[SIL OFL 1.1](./OFL-1.1.txt)。
- **楷体骨架**：Nuokai，基于 LXGW WenKai v1.510、Klee One 与 Gaegu，Copyright 2021-2026 LXGW 及各上游作者，[SIL OFL 1.1](./OFL-NUOKAI.txt)，保留名详见该文件。
- **西文骨架**：Anthropic Sans；**未覆盖字形的兜底骨架**：OPPO Sans 4.0。两路权利仍归各自权利人，能否使用、再分发、商用请核对原始条款，本仓库不替它们声称 MIT 或 OFL。

含 OFL 字形的衍生字体分发时须附上许可全文与版权声明、不得使用保留名作字体名，且衍生部分须以 OFL 1.1 授权。两枚字体的 `name` 表 ID 0 都写入了上游署名，两份许可全文随仓库与发布包附带。家族名 `Anthropic Sans CJK Fangsong` 与 `Anthropic Sans CJK Kai` 均未触碰任何保留名。

## 复现

```bash
python3 scripts/build_style_branches.py       # 合成两枚字体
python3 scripts/verify_style_branches.py      # 50 项验收
python3 scripts/render_style_specimens.py     # 出三张样张
```

需要本机有 `fonttools`、`Pillow`、`uharfbuzz`，以及朱雀仿宋与 `Nuokai-Regular.ttf`。实测台账是 `build_style_branches_report.json` 与 `verify_style_branches_report.json`。

---

**English summary.** Two style branches of Anthropic Sans CJK replace only the CJK outlines, keeping the original Latin glyphs, `cmap`, `hmtx`, all GSUB/GPOS lookups, `STAT` and vertical metrics untouched (42,573 glyphs, 29,278 codepoints, UPM 2000, Regular 400). **Fangsong** uses Zhuque Fangsong (technical preview, OFL 1.1) and **Kai** uses Nuokai / LXGW WenKai (OFL 1.1). Source outlines are scaled proportionally into the target cell, centred, and decomposited; all 50 verification checks pass, with HarfBuzz advances matching the base font position by position.

Coverage differs: Fangsong replaces 11,195 of 27,840 base CJK codepoints (40.2%, all everyday characters, kana and CJK punctuation), leaving rarer ideographs on the original OPPO Sans skeleton; Kai replaces 27,776 (99.8%). A second Fangsong source was tried for the gaps and discarded because the two hands clashed. `ss01` and `locl` still fire (13,097 pairs), but both sources offer only SC regional forms, so the two sides are deliberately made identical — the switches are preserved, not the regional pen shapes. Both branches are OFL 1.1 derivatives with license texts and credits attached; the Anthropic Sans Latin and OPPO Sans fallback outlines remain governed by their original holders' terms.
