# -*- coding: utf-8 -*-
"""两枚风格分支终检：结构不变、轮廓有效、shaping、渲染、家族名。"""
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

from fontTools.ttLib import TTFont

R = Path('/data/workspace')
BASE = R / 'AnthropicSans-Regular-CJK.ttf'
FONTS = {
    'Fangsong': R / 'AnthropicSans-Regular-CJK-Fangsong.ttf',
    'Kai':      R / 'AnthropicSans-Regular-CJK-Kai.ttf',
}
results = []
def ck(tag, name, cond, detail=''):
    results.append((tag, name, bool(cond), str(detail)))
    print(('  OK  ' if cond else ' FAIL ') + f'[{tag}] {name}' + ('  ' + str(detail) if detail else ''), flush=True)

b = TTFont(str(BASE))
bc, bh = b.getBestCmap(), b['hmtx'].metrics
border = list(b.getGlyphOrder())

for tag, path in FONTS.items():
    f = TTFont(str(path))
    fc, fh = f.getBestCmap(), f['hmtx'].metrics
    print(f'=== {tag} ===', flush=True)
    ck(tag, '字形总数与基底一致', f['maxp'].numGlyphs == b['maxp'].numGlyphs, f['maxp'].numGlyphs)
    ck(tag, '字形顺序与基底一致', list(f.getGlyphOrder()) == border)
    ck(tag, 'cmap 逐码位一致', fc == bc, f'{len(fc)} 码位')
    ck(tag, 'hmtx 全部步进一致', all(fh[g] == bh[g] for g in border))
    ck(tag, 'UPM 2000', f['head'].unitsPerEm == 2000)
    ck(tag, '垂直度量未动',
       (f['hhea'].ascent, f['hhea'].descent, f['hhea'].lineGap) ==
       (b['hhea'].ascent, b['hhea'].descent, b['hhea'].lineGap))
    ck(tag, 'OS/2 typo/win 未动',
       (f['OS/2'].sTypoAscender, f['OS/2'].sTypoDescender, f['OS/2'].usWinAscent, f['OS/2'].usWinDescent) ==
       (b['OS/2'].sTypoAscender, b['OS/2'].sTypoDescender, b['OS/2'].usWinAscent, b['OS/2'].usWinDescent))
    ck(tag, '字重 Regular 400', f['OS/2'].usWeightClass == 400)
    ck(tag, 'GSUB lookup 数不变',
       f['GSUB'].table.LookupList.LookupCount == b['GSUB'].table.LookupList.LookupCount)
    ck(tag, 'GSUB 特性集合不变',
       sorted(set(x.FeatureTag for x in f['GSUB'].table.FeatureList.FeatureRecord)) ==
       sorted(set(x.FeatureTag for x in b['GSUB'].table.FeatureList.FeatureRecord)))
    ck(tag, 'ss01 / locl 映射不变',
       f['GSUB'].table.LookupList.Lookup[23].SubTable[0].mapping ==
       b['GSUB'].table.LookupList.Lookup[23].SubTable[0].mapping)
    ck(tag, 'GPOS 与 STAT 不变',
       f['GPOS'].table.LookupList.LookupCount == b['GPOS'].table.LookupList.LookupCount and
       [a.AxisTag for a in f['STAT'].table.DesignAxisRecord.Axis] ==
       [a.AxisTag for a in b['STAT'].table.DesignAxisRecord.Axis])
    ck(tag, 'cmap 子表结构不变',
       [(t.platformID, t.platEncID, t.format, len(t.cmap)) for t in f['cmap'].tables] ==
       [(t.platformID, t.platEncID, t.format, len(t.cmap)) for t in b['cmap'].tables])
    fam = f['name'].getDebugName(1)
    ck(tag, '家族名独立且不撞保留名',
       fam in ('Anthropic Sans CJK Fangsong', 'Anthropic Sans CJK Kai') and
       not any(k in fam for k in ('Noto', 'Source', 'tkFangSong', 'Nuokai', '剔骨')), fam)
    ck(tag, '署名写入 name ID 0', 'OFL' in (f['name'].getDebugName(0) or ''), (f['name'].getDebugName(0) or '')[:80])

    # 西文字形逐点一致
    lat = [g for g in border if not (g.startswith('s_') or g.startswith('t_'))]
    diff = []
    for g in lat[:400]:
        gb, gf = b['glyf'].get(g), f['glyf'].get(g)
        if gb is None or gf is None or list(gb.getCoordinates(b['glyf'])[0]) != list(gf.getCoordinates(f['glyf'])[0]):
            diff.append(g)
    ck(tag, '西文字形轮廓零变化', len(diff) == 0, f'抽查 {len(lat[:400])} 枚')

    # 轮廓完整性
    glyf = f['glyf']
    rnd = random.Random(20261215)
    sample = rnd.sample(border, 400)
    bad = []
    prog = 0
    for g in sample:
        gg = glyf[g]
        if gg.numberOfContours < 0:
            continue  # 基底自带复合西文字形，未动
        if hasattr(gg, 'program') and gg.program.getBytecode():
            prog += 1
        cs = gg.coordinates
        if len(cs) and (any(abs(x) > 100000 or abs(y) > 100000 for x, y in cs) or gg.xMin is None):
            bad.append((g, '坐标/bbox 异常'))
    ck(tag, '随机 400 字形轮廓可读', len(bad) == 0, bad[:4])
    ck(tag, '抽样字形无残留 hinting 指令', prog == 0, prog)
    # 中文 bbox 在垂直度量内
    import re
    cjk = [g for g in border if re.match(r'^s_uni[0-9A-F]{4}$', g) and 0x4E00 <= int(g[5:], 16) <= 0x9FFF]
    ys = [(glyf[g].yMin, glyf[g].yMax) for g in rnd.sample(cjk, 300) if glyf[g].numberOfContours > 0]
    ck(tag, '汉字本体落在 hhea 内',
       all(lo >= b['hhea'].descent and hi <= b['hhea'].ascent for lo, hi in ys),
       (min(x for x, _ in ys), max(y for _, y in ys)))
    # 简繁两侧轮廓相同（如实记录，不是缺陷判定）
    pairs = 0; same = 0
    m = b['GSUB'].table.LookupList.Lookup[23].SubTable[0].mapping
    for s, t in rnd.sample(list(m.items()), 300):
        pairs += 1
        if list(glyf[s].getCoordinates(glyf)[0]) == list(glyf[t].getCoordinates(glyf)[0]): same += 1
    ck(tag, '简繁两侧共轮廓（源只有 SC 一套笔形）', same == pairs, f'{same}/{pairs}')

    # HarfBuzz
    import uharfbuzz as hb
    face = hb.Face(path.read_bytes()); font = hb.Font(face); font.scale = (2000, 2000)
    def shape(text, lang=None):
        buf = hb.Buffer(); buf.add_str(text)
        if lang: buf.set_language_from_unicode = None; buf.language = hb.Language.from_string(lang)
        buf.guess_segment_properties()
        hb.shape(font, buf)
        return [(i.codepoint, p.x_advance) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]
    def feat(text, on):
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
        hb.shape(font, buf, {'ss01': on} if hasattr(hb, 'shape') else None)
        return buf.glyph_infos
    g = shape('中文注释 Anthropic 2026')
    advs = [a for _, a in g]
    # 基底是比例西文字体，逐位比对 shaping 后的 advance 序列
    bface = hb.Face(BASE.read_bytes()); bfont = hb.Font(bface); bfont.scale = (2000, 2000)
    bb = hb.Buffer(); bb.add_str('中文注释 Anthropic 2026'); bb.guess_segment_properties()
    hb.shape(bfont, bb)
    badv = [q.x_advance for q in bb.glyph_positions]
    ck(tag, 'HB 混排 advance 与基底逐位一致', advs == badv, f'{len(advs)} 位 / 基底 {len(badv)} 位')
    ck(tag, 'HB 中文两格 1988', shape('中文')[0][1] == 1988, shape('中文')[0][1])
    # ss01 仍然指向 t_ 字形
    buf = hb.Buffer(); buf.add_str('骨'); buf.guess_segment_properties()
    hb.shape(font, buf, {'ss01': True})
    gi = buf.glyph_infos[0].codepoint
    ck(tag, 'ss01 仍切到 t_ 字形',
       list(f.getGlyphOrder())[gi].startswith('t_'), list(f.getGlyphOrder())[gi])

    # PIL 渲染
    from PIL import Image, ImageDraw, ImageFont
    F = ImageFont.truetype(str(path), 60, layout_engine=ImageFont.Layout.RAQM)
    im = Image.new('L', (1500, 140), 255)
    ImageDraw.Draw(im).text((20, 20), '中文注释与代码站在一起 骨直令次 2026', font=F, fill=0)
    bb = im.point(lambda v: 255 - v).getbbox()
    ck(tag, 'PIL 中文渲染出墨迹', bb is not None and bb[2] > 800, bb)
    ck(tag, '文件大小低于 GitHub 100 MB', path.stat().st_size < 100 * 1048576,
       round(path.stat().st_size / 1048576, 2))
    print('  SHA256', hashlib.sha256(path.read_bytes()).hexdigest(), flush=True)

ok = sum(1 for _, _, c, _ in results if c)
print(f'=== 汇总 {ok}/{len(results)} 项通过 ===', flush=True)
Path(R / 'verify_style_branches_report.json').write_text(json.dumps({
    'passed': ok, 'total': len(results),
    'failed': [f'{t}/{n}' for t, n, c, _ in results if not c],
    'checks': [{'branch': t, 'name': n, 'ok': c, 'detail': d} for t, n, c, d in results],
    'sha256': {t: hashlib.sha256(p.read_bytes()).hexdigest() for t, p in FONTS.items()},
}, ensure_ascii=False, indent=2))
