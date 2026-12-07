# -*- coding: utf-8 -*-
"""给 Ja / Ko / Pan 三款字体做终检, 并生成一张制版菲林风样张."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
import uharfbuzz as hb

BASE = Path('/data/workspace')
PAN = BASE / 'AnthropicSans-Regular-CJK-Pan.ttf'
JP = BASE / 'AnthropicSans-Regular-CJK-JP.ttf'
KR = BASE / 'AnthropicSans-Regular-CJK-KR.ttf'

DARK = (10, 12, 16)
INK = (244, 242, 235)
SUB = (156, 164, 172)
LINE = (58, 64, 72)
RED = (226, 58, 42)
TEAL = (96, 214, 198)

W, H = 1920, 1720


def fnt(p, sz):
    return ImageFont.truetype(str(p), sz)


def T(d, x, y, s, sz, fill, anchor='lm', tr=0):
    f = fnt(PAN, sz)
    px = int(x)
    if anchor == 'mm':
        wds = [f.getlength(c) for c in s]
        total = sum(wds) + tr * max(0, len(s) - 1)
        px = int(x - total / 2)
    for c in s:
        d.text((px, int(y)), c, font=f, fill=fill, anchor='lm')
        px += int(f.getlength(c) + tr)


def grid(d):
    for x in range(0, W, 120):
        d.line((x, 0, x, H), fill=(22, 26, 32), width=1)
        d.line((x, 0, x, 10), fill=LINE, width=1)
        d.line((x, H - 10, x, H), fill=LINE, width=1)
    for y in range(0, H, 120):
        d.line((0, y, W, y), fill=(22, 26, 32), width=1)
        d.line((0, y, 10, y), fill=LINE, width=1)
        d.line((W - 10, y, W, y), fill=LINE, width=1)


def cover():
    img = Image.new('RGB', (W, H), DARK)
    d = ImageDraw.Draw(img)
    grid(d)
    d.rectangle((140, 78, 146, 150), fill=RED)
    T(d, 170, 112, 'ANTHROPIC SANS CJK  /  JP · KR · PAN', 40, SUB)
    T(d, 1780, 112, 'SPECIMEN 002', 30, SUB, anchor='mm')
    d.line((140, 160, W - 140, 160), fill=LINE, width=1)

    TC = BASE / 'AnthropicSans-Regular-CJK-TC.ttf'
    rows = [
        ('01  简中 / 西文', 'Anthropic 中文排版 2026', PAN, 96, INK,
         'Pan 默认 · 简体字形 · 拉丁骨架原样'),
        ('02  日文', '日本語のあアカタカナ 骨直令次', JP, 92, INK,
         'JP 分支 · 假名齐 · 汉字走日文笔形'),
        ('03  韩文', '한국어 한글 骨直令次', KR, 92, INK,
         'KR 分支 · 11,172 音节齐 · 汉字走韩文笔形'),
        ('04  繁体', '中文繁體皆可 骨直令次', TC, 92, TEAL,
         '原 TC 版 · Pan 里用 locl zh-tw/hk/mo 或 ss01 也能翻页'),
    ]
    y = 240
    for tag, text, fp, sz, col, note in rows:
        T(d, 140, y, tag, 28, SUB)
        d.line((140, y + 34, W - 140, y + 34), fill=(32, 38, 44), width=1)
        f = fnt(fp, sz)
        d.text((140, y + 96), text, font=f, fill=col, anchor='lm')
        T(d, 140, y + 170, note, 26, SUB)
        y += 250

    # 同码位对照: 三款字体各排一遍, 笔形差异一眼可见
    d.line((140, y - 20, W - 140, y - 20), fill=RED, width=2)
    T(d, 140, y + 10, '05  同一码位，三副笔形  /  SAME CODEPOINT, THREE OUTLINES', 30, SUB)
    chars = '骨直令次最曾海民'
    for k, (lab, fp, col) in enumerate([
        ('SC / 简', PAN, INK), ('JP / 日', JP, INK), ('KR / 韩', KR, INK)
    ]):
        yy = y + 104 + k * 112
        T(d, 140, yy, lab, 26, SUB)
        f = fnt(fp, 76)
        xx = 340
        for c in chars:
            d.text((xx, yy), c, font=f, fill=col, anchor='lm')
            xx += 96
        d.line((340, yy + 52, 340 + len(chars) * 96, yy + 52), fill=(32, 38, 44), width=1)

    d.line((140, H - 92, W - 140, H - 92), fill=LINE, width=1)
    T(d, 140, H - 58, '63,860 GLYPHS  ·  41,208 CODEPOINTS  ·  UPM 2000  ·  REGULAR 400', 28, SUB)
    T(d, 1500, H - 58, 'SIL OFL 1.1 / Noto Sans CJK', 26, TEAL)
    img.save(BASE / 'AnthropicSans-CJK-JP-KR-Pan-preview.png')
    print('样张 saved')


def verify():
    print('=== 字体完整性 ===')
    for p in (PAN, JP, KR):
        f = TTFont(p)
        cm = f.getBestCmap()
        print(f'  {p.name:42s} glyphs={f["maxp"].numGlyphs} cmap={len(cm)} '
              f'upm={f["head"].unitsPerEm} weight={f["OS/2"].usWeightClass} '
              f'post={f["post"].formatType} hhea={f["hhea"].numberOfHMetrics} '
              f'family={f["name"].getDebugName(1)}')
        for lab, a, b in [('平假名', 0x3040, 0x309F), ('片假名', 0x30A0, 0x30FF),
                          ('半角片假名', 0xFF61, 0xFF9F),
                          ('Hangul 音节', 0xAC00, 0xD7A3), ('Jamo', 0x1100, 0x11FF)]:
            print(f'     {lab:12s} {sum(1 for c in range(a, b+1) if c in cm):6d}/{b-a+1}')
        f.close()

    print('\n=== HarfBuzz: Pan 版 locl / ssXX ===')
    data = PAN.read_bytes()
    face = hb.Face(data); font = hb.Font(face)
    f = TTFont(PAN); order = f.getGlyphOrder(); f.close()

    def shape(t, lang=None, ft=None):
        b = hb.Buffer(); b.add_str(t); b.guess_segment_properties()
        if lang: b.language = lang
        hb.shape(font, b, ft or {})
        return [order[x.codepoint] for x in b.glyph_infos]

    cases = [
        ('默认', '骨直令次', None, {}),
        ('zh-tw', '骨直令次', 'zh-tw', {}),
        ('ja', '骨直令次', 'ja', {}),
        ('ko', '骨直令次', 'ko', {}),
        ('ss01', '骨直令次', None, {'ss01': True}),
        ('ss02', '骨直令次', None, {'ss02': True}),
        ('ss03', '骨直令次', None, {'ss03': True}),
        ('假名', 'あいうえお アイウエオ', 'ja', {}),
        ('韩文', '가나다 한글', 'ko', {}),
        ('混排', 'Anthropic 日本語 한국어 中文', None, {}),
    ]
    for lab, t, lang, ft in cases:
        g = shape(t, lang, ft)
        print(f'  {lab:7s} {t[:16]:18s} -> {g[:5]}')

    print('\n=== 字形非空检查 (PIL 渲染) ===')
    bad = []
    tests = [(PAN, '骨'), (PAN, '文'), (JP, 'あ'), (JP, 'ア'), (JP, '骨'),
             (KR, '한'), (KR, '글'), (KR, 'ㄱ'), (KR, '骨'), (JP, 'ｱ'), (JP, '・')]
    for p, ch in tests:
        im = Image.new('L', (160, 160), 0)
        ImageDraw.Draw(im).text((80, 80), ch, font=fnt(p, 120), fill=255, anchor='mm')
        n = sum(1 for v in im.getdata() if v > 40)
        flag = 'OK' if n > 50 else 'EMPTY!'
        if n <= 50: bad.append((p.name, ch))
        print(f'  {p.name[26:44]:20s} {ch}  墨迹像素 {n:5d}  {flag}')
    print('  EMPTY 数:', len(bad))


if __name__ == '__main__':
    verify()
    cover()
