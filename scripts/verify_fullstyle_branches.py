# -*- coding: utf-8 -*-
"""全风格版终检：结构不变、西文确已换笔、中文一点不动、shaping 与渲染。"""
import hashlib
import json
import random
from pathlib import Path

from fontTools.ttLib import TTFont

R = Path('/data/workspace')
PAIRS = {
    'Fangsong Full': (R/'AnthropicSans-Regular-CJK-Fangsong.ttf',
                      R/'AnthropicSans-Regular-CJK-Fangsong-Full.ttf',
                      'Anthropic Sans CJK Fangsong Full'),
    'Kai Full':      (R/'AnthropicSans-Regular-CJK-Kai.ttf',
                      R/'AnthropicSans-Regular-CJK-Kai-Full.ttf',
                      'Anthropic Sans CJK Kai Full'),
}
ROOT = R/'AnthropicSans-Regular-CJK.ttf'
results = []
def ck(tag, name, cond, detail=''):
    results.append((tag, name, bool(cond), str(detail)))
    print(('  OK  ' if cond else ' FAIL ') + f'[{tag}] {name}' + ('  ' + str(detail) if detail else ''), flush=True)

CJK = [(0x2E80,0x2FDF),(0x3000,0x303F),(0x3040,0x30FF),(0x3100,0x312F),
       (0x31A0,0x31EF),(0x3200,0x33FF),(0x3400,0x4DBF),(0x4E00,0x9FFF),
       (0xF900,0xFAFF),(0xFE10,0xFE4F),(0xFF00,0xFFEF),
       (0x20000,0x2A6DF),(0x2F800,0x2FA1F)]
def isc(c): return any(a <= c <= z for a, z in CJK)

root = TTFont(str(ROOT))
rcm = root.getBestCmap()
for tag, (bp, fp, fam) in PAIRS.items():
    b, f = TTFont(str(bp)), TTFont(str(fp))
    bc, fc = b.getBestCmap(), f.getBestCmap()
    bo, fo = list(b.getGlyphOrder()), list(f.getGlyphOrder())
    print(f'=== {tag} ===', flush=True)
    ck(tag, '字形总数与基底分支一致', b['maxp'].numGlyphs == f['maxp'].numGlyphs == root['maxp'].numGlyphs, f['maxp'].numGlyphs)
    ck(tag, '字形顺序一致', bo == fo)
    ck(tag, 'cmap 逐码位一致', fc == bc == rcm, f'{len(fc)} 码位')
    ck(tag, 'hmtx 全部步进一致', all(f['hmtx'].metrics[g] == root['hmtx'].metrics[g] for g in bo))
    ck(tag, 'UPM 2000', f['head'].unitsPerEm == 2000)
    ck(tag, '垂直度量未动',
       (f['hhea'].ascent, f['hhea'].descent, f['hhea'].lineGap) ==
       (root['hhea'].ascent, root['hhea'].descent, root['hhea'].lineGap))
    ck(tag, 'OS/2 typo/win 未动',
       (f['OS/2'].sTypoAscender, f['OS/2'].sTypoDescender, f['OS/2'].usWinAscent, f['OS/2'].usWinDescent) ==
       (root['OS/2'].sTypoAscender, root['OS/2'].sTypoDescender, root['OS/2'].usWinAscent, root['OS/2'].usWinDescent))
    ck(tag, '字重 Regular 400', f['OS/2'].usWeightClass == 400)
    ck(tag, 'GSUB lookup 数不变',
       f['GSUB'].table.LookupList.LookupCount == root['GSUB'].table.LookupList.LookupCount)
    ck(tag, 'GSUB 特性集合不变',
       sorted(set(x.FeatureTag for x in f['GSUB'].table.FeatureList.FeatureRecord)) ==
       sorted(set(x.FeatureTag for x in root['GSUB'].table.FeatureList.FeatureRecord)))
    ck(tag, 'ss01 / locl 映射不变',
       f['GSUB'].table.LookupList.Lookup[23].SubTable[0].mapping ==
       root['GSUB'].table.LookupList.Lookup[23].SubTable[0].mapping)
    ck(tag, 'GPOS 与 STAT 不变',
       f['GPOS'].table.LookupList.LookupCount == root['GPOS'].table.LookupList.LookupCount and
       [a.AxisTag for a in f['STAT'].table.DesignAxisRecord.Axis] ==
       [a.AxisTag for a in root['STAT'].table.DesignAxisRecord.Axis])
    ck(tag, 'cmap 子表结构不变',
       [(t.platformID, t.platEncID, t.format, len(t.cmap)) for t in f['cmap'].tables] ==
       [(t.platformID, t.platEncID, t.format, len(t.cmap)) for t in root['cmap'].tables])
    ck(tag, '家族名独立且不撞保留名',
       f['name'].getDebugName(1) == fam and not any(k in fam for k in ('Noto','Source','Nuokai','Zhuque','LXGW')), fam)
    ck(tag, '署名写入 name ID 0', 'OFL' in (f['name'].getDebugName(0) or ''))

    # 基本拉丁 95 枚全部换笔
    basic = [bc[c] for c in range(0x20, 0x7F)]
    changed = [g for g in basic if
               list(b['glyf'][g].getCoordinates(b['glyf'])[0]) !=
               list(f['glyf'][g].getCoordinates(f['glyf'])[0])]
    visible = [g for g in basic if b['glyf'][g].numberOfContours > 0]
    ck(tag, '基本拉丁可见字形全换笔', len(changed) == len(visible) and 'space' not in changed,
       f'{len(changed)}/{len(visible)}，space 为空轮廓例外')
    # 大写 A 与小写 l 换了，且不再是原来的几何无衬线
    ck(tag, 'A / l / O 轮廓已换',
       all(g in changed for g in ('A', 'l', 'O')))
    # 中文轮廓逐点不动（全量）
    cjk_glyphs = [g for cp, g in bc.items() if isc(cp)]
    diffs = [g for g in cjk_glyphs if
             list(b['glyf'][g].getCoordinates(b['glyf'])[0]) !=
             list(f['glyf'][g].getCoordinates(f['glyf'])[0])]
    ck(tag, '中文轮廓逐点零变化', len(diffs) == 0, f'比对 {len(cjk_glyphs)} 个码位 / {len(set(cjk_glyphs))} 枚字形')

    # 轮廓完整性
    glyf = f['glyf']
    rnd = random.Random(20261216)
    bad = []
    prog = 0
    for g in rnd.sample(fo, 500):
        gg = glyf[g]
        if gg.numberOfContours < 0:
            continue
        if hasattr(gg, 'program') and gg.program.getBytecode(): prog += 1
        cs = gg.getCoordinates(glyf)[0]
        if len(cs) and any(abs(x) > 100000 or abs(y) > 100000 for x, y in cs):
            bad.append(g)
    ck(tag, '随机 500 字形轮廓可读', len(bad) == 0, bad[:3])
    ck(tag, '抽样无残留 hinting 指令', prog == 0, prog)
    # 换笔后西文字面高度仍在垂直度量内
    ys = [(glyf[g].yMin, glyf[g].yMax) for g in basic if glyf[g].numberOfContours > 0]
    ck(tag, '西文字面落在 hhea 内',
       all(lo >= root['hhea'].descent and hi <= root['hhea'].ascent for lo, hi in ys),
       (min(x for x, _ in ys), max(y for _, y in ys)))

    # HarfBuzz
    import uharfbuzz as hb
    face = hb.Face(fp.read_bytes()); font = hb.Font(face); font.scale = (2000, 2000)
    bface = hb.Face(ROOT.read_bytes()); bfont = hb.Font(bface); bfont.scale = (2000, 2000)
    def adv(hbFont, text):
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
        hb.shape(hbFont, buf)
        return [p.x_advance for p in buf.glyph_positions]
    text = '中文注释 Anthropic 2026 => ttf'
    ck(tag, 'HB 混排 advance 与基底逐位一致', adv(font, text) == adv(bfont, text), f'{len(adv(font,text))} 位')
    buf = hb.Buffer(); buf.add_str('骨'); buf.guess_segment_properties()
    hb.shape(font, buf, {'ss01': True})
    ck(tag, 'ss01 仍切到 t_ 字形', fo[buf.glyph_infos[0].codepoint].startswith('t_'),
       fo[buf.glyph_infos[0].codepoint])

    # PIL
    from PIL import Image, ImageDraw, ImageFont
    F = ImageFont.truetype(str(fp), 60, layout_engine=ImageFont.Layout.RAQM)
    im = Image.new('L', (1600, 140), 255)
    ImageDraw.Draw(im).text((20, 20), '中文排版 Anthropic 2026 仿宋楷体', font=F, fill=0)
    bb = im.point(lambda v: 255 - v).getbbox()
    ck(tag, 'PIL 中西混排渲染出墨迹', bb is not None and bb[2] > 900, bb)
    ck(tag, '文件大小低于 100 MB', fp.stat().st_size < 100 * 1048576,
       round(fp.stat().st_size / 1048576, 2))
    print('  SHA256', hashlib.sha256(fp.read_bytes()).hexdigest(), flush=True)

ok = sum(1 for _, _, c, _ in results if c)
print(f'=== 汇总 {ok}/{len(results)} 项通过 ===', flush=True)
(R/'verify_fullstyle_branches_report.json').write_text(json.dumps({
    'passed': ok, 'total': len(results),
    'failed': [f'{t}/{n}' for t, n, c, _ in results if not c],
    'checks': [{'branch': t, 'name': n, 'ok': c, 'detail': d} for t, n, c, d in results],
    'sha256': {t: hashlib.sha256(fp.read_bytes()).hexdigest() for t, (_, fp, _) in PAIRS.items()},
}, ensure_ascii=False, indent=2))
