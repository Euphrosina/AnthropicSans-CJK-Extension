# -*- coding: utf-8 -*-
"""风格分支样张：三风格对照 + 仿宋/楷体各一张。白底，沿用仓库现有简繁样张的干净调性。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

R = Path('/data/workspace')
FONTS = {
    'Sans':     R / 'AnthropicSans-Regular-CJK.ttf',
    'Fangsong': R / 'AnthropicSans-Regular-CJK-Fangsong.ttf',
    'Kai':      R / 'AnthropicSans-Regular-CJK-Kai.ttf',
}
INK = (30, 28, 26)
SUB = (110, 104, 96)
LINE = (222, 218, 210)
ACCENT = (150, 60, 44)
BG = (250, 249, 246)

def F(p, sz):
    return ImageFont.truetype(str(p), sz, layout_engine=ImageFont.Layout.RAQM)

# ---------------------------------------------------------------- 三风格对照
W, H = 1600, 1500
im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
f0 = F(FONTS['Sans'], 40)
d.text((80, 54), 'Anthropic Sans CJK · 三种中文脾气', font=F(FONTS['Sans'], 56), fill=INK)
d.text((80, 128), '西文始终是 Anthropic Sans，换的只有汉字那一副骨架', font=F(FONTS['Sans'], 26), fill=SUB)
d.rectangle((80, 180, W - 80, 181), fill=LINE)
samples = [
    ('天地玄黃 宇宙洪荒 日月盈昃', 'Sans', '原本：OPPO Sans 4.0 黑体骨架'),
    ('天地玄黃 宇宙洪荒 日月盈昃', 'Fangsong', '仿宋：朱雀仿宋，常用字与假名'),
    ('天地玄黃 宇宙洪荒 日月盈昃', 'Kai', '楷体：糯楷，基于霞鹜文楷'),
]
y = 230
for text, key, note in samples:
    p = FONTS[key]
    d.text((80, y), note, font=F(FONTS['Sans'], 24), fill=ACCENT)
    d.text((80, y + 44), text, font=F(p, 68), fill=INK)
    d.text((80, y + 140), '中文排版 Anthropic 2026 测试', font=F(p, 40), fill=INK)
    y += 216
    d.rectangle((80, y, W - 80, y + 1), fill=LINE)
    y += 30
d.text((80, y), '大字看笔形：永 文 骨 直 令 次 海 曾', font=F(FONTS['Sans'], 26), fill=SUB)
y += 58
for i, (key, tag) in enumerate([('Sans', '黑体'), ('Fangsong', '仿宋'), ('Kai', '楷体')]):
    d.text((80 + i * 480, y), tag, font=F(FONTS['Sans'], 22), fill=ACCENT)
    d.text((80 + i * 480, y + 36), '永文骨', font=F(FONTS[key], 150), fill=INK)
y += 240
d.rectangle((80, y, W - 80, y + 1), fill=LINE); y += 24
d.text((80, y), 'UPM 2000  /  全角步进 1988  /  Regular 400  /  29,278 码位  /  locl + ss01 开关仍在',
       font=F(FONTS['Sans'], 24), fill=SUB)
d.text((80, y + 46), '风格分支的简繁两侧共用同一副轮廓；要看台标笔形，请用原本的 CJK / CJK-TC 两枚',
       font=F(FONTS['Sans'], 24), fill=SUB)
im.save(R / 'AnthropicSans-CJK-styles-compare.png', 'PNG', optimize=True)
print('对照图', im.size)

# ---------------------------------------------------------------- 各一枚样张
def one(key, title, note, outname):
    W, H = 1600, 1200
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    p = FONTS[key]
    d.text((80, 54), title, font=F(p, 58), fill=INK)
    d.text((80, 130), 'Latin: Anthropic Sans Regular  +  CJK: ' + note, font=F(FONTS['Sans'], 25), fill=SUB)
    d.rectangle((80, 182, W - 80, 183), fill=LINE)
    lines = [
        ('天地玄黃 宇宙洪荒 日月盈昃', 66),
        ('龍體國門 數據科學 繁體測試', 66),
        ('骨直令次 海曾為這 說測詞', 66),
        ('中文排版 Anthropic 2026 测试', 46),
        ('简体与繁體都在，不高不矮，不胖不瘦', 46),
    ]
    y = 220
    for s, sz in lines:
        d.text((80, y), s, font=F(p, sz), fill=INK)
        y += int(sz * 1.55)
        d.rectangle((80, y - 14, W - 80, y - 13), fill=LINE)
    y += 24
    d.text((80, y), '永 文 骨 直', font=F(p, 170), fill=INK)
    y += 230
    d.text((80, y), 'UPM 2000  /  42,573 字形  /  29,278 码位  /  全角 1988  /  Regular 400',
           font=F(FONTS['Sans'], 24), fill=SUB)
    d.text((80, y + 44), '西文骨架一个点没动；简繁切换开关仍在，两侧共用同一副风格轮廓',
           font=F(FONTS['Sans'], 24), fill=SUB)
    im.save(R / outname, 'PNG', optimize=True)
    print(outname, im.size)

one('Fangsong', 'Anthropic Sans CJK · 仿宋', 'Zhuque Fangsong (OFL 1.1)',
    'AnthropicSans-CJK-Fangsong-preview.png')
one('Kai', 'Anthropic Sans CJK · 楷体', 'Nuokai / LXGW WenKai (OFL 1.1)',
    'AnthropicSans-CJK-Kai-preview.png')
