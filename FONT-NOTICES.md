# 字形来源与授权说明 · JP / KR / Pan

这三枚字体是在原有 `AnthropicSans-Regular-CJK.ttf` 上长出来的：

| 文件 | 默认字形 | 性格 |
| --- | --- | --- |
| `AnthropicSans-Regular-CJK-JP.ttf` | 日文汉字 + 假名 | 一开门就是日文，不认语言特性的软件也能用 |
| `AnthropicSans-Regular-CJK-KR.ttf` | 韩文汉字 + Hangul | 一开门就是韩文，同上 |
| `AnthropicSans-Regular-CJK-Pan.ttf` | 简体 | 一份走天下，靠 `locl` 自动翻页 |

## 谁贡献了笔画

| 部分 | 来源 | 说明 |
| --- | --- | --- |
| 拉丁字母、数字、西文标点 | Anthropic Sans | 原样保留，一个点没重画 |
| 简体 / 繁体汉字 | OPPO Sans 4.0 / 4.0 TC | 原有 `s_` / `t_` 字形，原样保留 |
| 平假名、片假名、半角片假名、假名扩展 | Noto Sans CJK JP | SIL OFL 1.1 |
| Hangul 音节、Jamo、兼容 Jamo | Noto Sans CJK KR | SIL OFL 1.1 |
| 日文 / 韩文地域汉字笔形 | Noto Sans CJK JP / KR | SIL OFL 1.1，仅收录与简中有差异的码位 |

Noto Sans CJK 是 CFF 轮廓、UPM 1000；本字体是 TrueType glyf、UPM 2000。
新增字形经 `Cu2QuPen` 逐笔重绘成二次曲线，坐标乘 `1.988`，与原汉字
1988 的全角步进对齐。假名与 Hangul 全角 1988，半角片假名 994。

## 数字

- 63,860 个字形，41,208 个码位，UPM 2000，字重 Regular 400
- 平假名 93 / 96，片假名 96 / 96，半角片假名 63 / 63
- Hangul 音节 11,172 / 11,172，Jamo 256 / 256，兼容 Jamo 94 / 96
- 日文地域差异 8,816 码位，韩文 8,832 码位；按 Noto 的 cid 去重后共 9,357 个字形
- 全片字形数紧贴 TrueType uint16 的 65,535 上限，留了 1,675 个余量

## Pan 版怎么翻页

| 触发 | 结果 |
| --- | --- |
| 默认 | 简体 |
| 系统语言 `zh-TW` / `zh-HK` / `zh-MO` | 繁体（原有 `locl`） |
| 系统语言 `ja` | 日文汉字笔形（新 `locl` / `JAN `） |
| 系统语言 `ko` | 韩文汉字笔形（新 `locl` / `KOR `） |
| 手动 `ss01` | 繁体 |
| 手动 `ss02` | 日文 |
| 手动 `ss03` | 韩文 |

已用 HarfBuzz 逐条实测：默认 `s_uni9AA8`，`zh-tw` → `t_uni9AA8`，
`ja` / `ss02` → `r_45132`，`ko` / `ss03` → `r_62443`（`次` 的日韩笔形不同）。
JP / KR 分支把 cmap 默认直接指向地域字形，并移除了会打架的 `locl` / `ssXX`。

## 两点要说清楚

**汉字不是全套换血。** 日韩分支只把「与简中笔形有差异」的码位换成
Noto 的地域字形，其余汉字仍沿用 OPPO 简体骨架。这是 TrueType 65,535
字形上限下的取舍，不是漏做。假名和 Hangul 则是完整的。

**JP 与 KR 大部分汉字长得一样。** Noto 内部 8,282 / 8,816 个差异字形
两者共用同一个 cid，所以两个分支在多数汉字上笔形相同，只有约 500 个
各自独有的字真正分家。这是上游字体的设计，不是两枚字体复制粘贴。

## 授权，认真说

Noto Sans CJK / Source Han Sans 由 Adobe 与 Google 发布，采用
**SIL Open Font License 1.1**。全文见同目录 `OFL-1.1-NOTO.txt`。

按 OFL 的要求，这三枚字体属于衍生字体：

1. 随字体分发时必须附上 OFL 许可文本与原始版权声明；字体内 `name` 表
   ID 0 已写入 Adobe 署名。
2. 不得使用保留字体名 `Noto` / `Source`。本项目的家族名是
   `Anthropic Sans CJK JP / KR / Pan`，没有碰这两个词。
3. 衍生字体本身须以 OFL 1.1 授权发布；不能单独声明成 MIT 或闭源。

拉丁部分（Anthropic Sans）与简繁汉字（OPPO Sans 4.0）仍各自归原权利人，
能否使用、能否再分发、能否商用，请以那两套字体的原始许可为准。
原仓库 README 的「不重新授权上游字体」一段需要补上这一节：现在多了
一路明确的 OFL 上游，和原先的两路并列，不能只写两路。

**推到 GitHub 之前，请把 `OFL-1.1-NOTO.txt` 和本文件一起放进仓库。**
