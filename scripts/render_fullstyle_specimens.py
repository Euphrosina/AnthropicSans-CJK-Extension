# -*- coding: utf-8 -*-
"""全风格版样张：西文同源对照 + 两枚 Full 各自一张。白底，沿用仓库干净调性。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

R = Path('/data/workspace')
F = {
    'base': R/'AnthropicSans-Regular-CJK.ttf',
    'FS': R/'AnthropicSans-Regular-CJK-Fangsong.ttf',
    'FSF': R/'AnthropicSans-Regular-CJK-Fangsong-Full.ttf',
    'K': R/'AnthropicSans-Regular-CJK-Kai.ttf',
    'KF': R/'AnthropicSans-Regular-CJK-Kai-Full.ttf',
}
BG=(250,249,246); INK=(30,28,26); SUB=(110,104,96); LINE=(222,218,210); ACCENT=(150,60,44)
def f(k,s): return ImageFont.truetype(str(F[k]), s, layout_engine=ImageFont.Layout.RAQM)

# ---------------------------------------------------------------- 四行对照
W,H=1600,1700
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
d.text((80,84),'同一支笔写中西文',font=f('base',56),fill=INK)
d.text((80,158),'上排西文仍是 Anthropic Sans 无衬线，下排换成中文源自带的拉丁；中文轮廓一个点没动',font=f('base',25),fill=SUB)
d.rectangle((80,208,W-80,209),fill=LINE)
rows=[
 ('仿宋 · 原本分支','Zhuque Fangsong 中文 + Anthropic Sans 西文','FS'),
 ('仿宋 · 全风格版','朱雀仿宋同一支笔写的中文与拉丁','FSF'),
 ('楷体 · 原本分支','Nuokai 中文 + Anthropic Sans 西文','K'),
 ('楷体 · 全风格版','糯楷同一支笔写的中文与拉丁','KF'),
]
y=240
for title,note,key in rows:
    d.text((80,y),title,font=f('base',26),fill=ACCENT)
    d.text((80,y+38),note,font=f('base',22),fill=SUB)
    d.text((80,y+80),'中文排版 Anthropic 2026',font=f(key,54),fill=INK)
    d.text((1080,y+88),'A l O 0 1',font=f(key,58),fill=INK)
    y+=210
    d.rectangle((80,y,W-80,y+1),fill=LINE); y+=26
d.text((80,y),'放大看端头',font=f('base',26),fill=ACCENT); y+=52
for i,(title,_,key) in enumerate(rows):
    d.text((80+i*365,y),title[:7],font=f('base',20),fill=SUB)
    d.text((80+i*365,y+32),'A l',font=f(key,132),fill=INK)
y+=220
d.rectangle((80,y,W-80,y+1),fill=LINE); y+=24
d.text((80,y),'UPM 2000 / 42,573 字形 / 29,278 码位 / Regular 400 / cmap 与步进零变化',font=f('base',24),fill=SUB)
d.text((80,y+44),'Full 指西文也换成同一副笔意，不是字符覆盖变多；50 项验收全通过',font=f('base',24),fill=SUB)
im.save(R/'AnthropicSans-CJK-FullStyle-compare.png','PNG',optimize=True)
print('对照',im.size)

# ---------------------------------------------------------------- 单独样张
def one(key,title,note,outname):
    W,H=1600,1200
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    d.text((80,54),title,font=f(key,58),fill=INK)
    d.text((80,130),note,font=f('base',25),fill=SUB)
    d.rectangle((80,182,W-80,183),fill=LINE)
    lines=[('天地玄黃 宇宙洪荒 日月盈昃',66),('龍體國門 數據科學 繁體測試',66),
           ('骨直令次 海曾為這 說測詞',66),('中文排版 Anthropic 2026 测试',46),
           ('Typography 2026 / Latin & CJK 同一支笔',44)]
    y=220
    for s,sz in lines:
        d.text((80,y),s,font=f(key,sz),fill=INK)
        y+=int(sz*1.55); d.rectangle((80,y-14,W-80,y-13),fill=LINE)
    y+=24
    d.text((80,y),'永 文 骨 直',font=f(key,170),fill=INK)
    y+=230
    d.text((80,y),'UPM 2000 / 42,573 字形 / 29,278 码位 / 全角 1988 / Regular 400',font=f('base',24),fill=SUB)
    d.text((80,y+44),'西文与中文同出一源；字形名、步进、GSUB 开关与垂直度量照旧',font=f('base',24),fill=SUB)
    im.save(R/outname,'PNG',optimize=True); print(outname,im.size)

one('FSF','Anthropic Sans CJK · 仿宋全风格','Latin + CJK: Zhuque Fangsong (OFL 1.1)',
    'AnthropicSans-CJK-Fangsong-Full-preview.png')
one('KF','Anthropic Sans CJK · 楷体全风格','Latin + CJK: Nuokai / LXGW WenKai (OFL 1.1)',
    'AnthropicSans-CJK-Kai-Full-preview.png')
