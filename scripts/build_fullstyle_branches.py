# -*- coding: utf-8 -*-
"""给两枚风格分支补上同源西文，做「全风格版」：Fangsong-Full / Kai-Full。

基底：AnthropicSans-Regular-CJK-Fangsong.ttf / -Kai.ttf（中文已是风格轮廓）
只替换非 CJK 码位指向的字形轮廓，用风格源自带拉丁；中文轮廓一个点不动。
cmap、hmtx、GSUB/GPOS、STAT、垂直度量、字形名与顺序全部保留。

倍率：2000 / 源 UPM = 2.0（UPM 对齐），x 与 y 等比，不拉伸；缩放后水平居中到
基底原本的步进格里，所以行宽、换行、混排 advance 与基底逐位一致。
"""
import json
import re
from collections import Counter
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

R = Path('/data/workspace')
CJK_RANGES = [
    (0x2E80, 0x2FDF), (0x3000, 0x303F), (0x3040, 0x30FF),
    (0x3100, 0x312F), (0x31A0, 0x31EF), (0x3200, 0x33FF),
    (0x3400, 0x4DBF), (0x4E00, 0x9FFF), (0xF900, 0xFAFF),
    (0xFE10, 0xFE4F), (0xFF00, 0xFFEF),
    (0x20000, 0x2A6DF), (0x2F800, 0x2FA1F),
]
def is_cjk(cp):
    return any(a <= cp <= z for a, z in CJK_RANGES)

PLAN = {
    'Fangsong': {
        'base': R / 'AnthropicSans-Regular-CJK-Fangsong.ttf',
        'src': '/usr/share/fonts/truetype/zhuque-fangsong/ZhuqueFangsong-Regular.ttf',
        'out': R / 'AnthropicSans-Regular-CJK-Fangsong-Full.ttf',
        'family': 'Anthropic Sans CJK Fangsong Full',
        'ps': 'AnthropicSansCJK-Fangsong-Full',
        'credit': ('Latin outlines: Zhuque Fangsong (technical preview), Copyright 2023 JadeFoci, '
                   'SIL OFL 1.1. CJK outlines: same source. Anthropic Sans and OPPO Sans 4.0 '
                   'fallback outlines remain governed by their original holders. '
                   'Derivative licensed under SIL OFL 1.1.'),
    },
    'Kai': {
        'base': R / 'AnthropicSans-Regular-CJK-Kai.ttf',
        'src': R / 'Nuokai-Regular.ttf',
        'out': R / 'AnthropicSans-Regular-CJK-Kai-Full.ttf',
        'family': 'Anthropic Sans CJK Kai Full',
        'ps': 'AnthropicSansCJK-Kai-Full',
        'credit': ('Latin outlines: Nuokai, derived from LXGW WenKai v1.510, Klee One and Gaegu, '
                   'Copyright 2021-2026 LXGW, SIL OFL 1.1. CJK outlines: same source. '
                   'Anthropic Sans and OPPO Sans 4.0 fallback outlines remain governed by '
                   'their original holders. Derivative licensed under SIL OFL 1.1.'),
    },
}
REPORT = R / 'build_fullstyle_branches_report.json'


def build(tag, cfg):
    print(f'=== {tag} Full ===', flush=True)
    f = TTFont(str(cfg['base']))
    s = TTFont(str(cfg['src']))
    cm = f.getBestCmap()
    scm = s.getBestCmap()
    sh = s['hmtx'].metrics
    gs = s.getGlyphSet()
    th = f['hmtx'].metrics
    glyf = f['glyf']
    scale = f['head'].unitsPerEm / s['head'].unitsPerEm

    # 非 CJK 码位 -> 基底字形名；同一字形名多码位时取第一个命中的
    targets = {}
    missing = []
    for cp, gn in sorted(cm.items()):
        if is_cjk(cp):
            continue
        if cp in scm:
            targets.setdefault(gn, cp)
        else:
            missing.append(cp)
    print(f'  非 CJK 目标字形 {len(targets)} | 源未覆盖码位 {len(missing)}', flush=True)

    done = 0
    empty = 0
    out_h = []
    for gn, cp in targets.items():
        sgn = scm[cp]
        try:
            rec = DecomposingRecordingPen(gs)
            gs[sgn].draw(rec)
            pen = TTGlyphPen(None)
            rec.replay(pen)
        except Exception as e:
            raise RuntimeError(f'{tag} {gn} U+{cp:04X} <- {sgn}: {e}')
        g = pen.glyph()
        coords = [(x * scale, y * scale) for x, y in g.coordinates]
        if not coords:
            g.coordinates = GlyphCoordinates([])
            glyf.glyphs[gn] = g
            empty += 1
            done += 1
            continue
        xs = [x for x, _ in coords]
        ys = [y for _, y in coords]
        tadv = th[gn][0]
        w = max(xs) - min(xs)
        off = (tadv - w) / 2 - min(xs) if tadv else -(max(xs) + min(xs)) / 2
        g.coordinates = GlyphCoordinates([(int(round(x + off)), int(round(y))) for x, y in coords])
        glyf.glyphs[gn] = g
        done += 1
        ymin, ymax = int(round(min(ys))), int(round(max(ys)))
        if ymax > f['hhea'].ascent or ymin < f['hhea'].descent:
            out_h.append((gn, ymin, ymax))
        if done % 400 == 0:
            print(f'  ... {done}/{len(targets)}', flush=True)

    print(f'  已换 {done} | 空轮廓 {empty} | 垂直度量外 {len(out_h)} | 倍率 {scale}', flush=True)
    print('  未覆盖样例', ''.join(chr(c) for c in missing[:20] if 0x20 <= c < 0x3000), flush=True)

    name = f['name']
    vals = {
        0: cfg['credit'], 1: cfg['family'], 2: 'Regular',
        3: f'1.000;YB;{cfg["ps"]}-Regular; matching-Latin style branch',
        4: cfg['family'] + ' Regular', 6: cfg['ps'] + '-Regular',
        13: 'Latin and CJK outlines are licensed under the SIL Open Font License, Version 1.1; '
            'other fallback outlines remain governed by their original holders. See FULLSTYLE.md.',
        14: 'https://openfontlicense.org/',
    }
    for nid, v in vals.items():
        name.setName(v, nid, 3, 1, 0x409)
        name.setName(v, nid, 1, 0, 0)
    f['head'].fontRevision = 1.0
    f.save(str(cfg['out']))
    print('  已写出', cfg['out'].name, round(cfg['out'].stat().st_size / 1048576, 2), 'MiB', flush=True)
    return {
        'variant': tag + ' Full', 'family': cfg['family'], 'postscript': cfg['ps'],
        'output': cfg['out'].name, 'size': cfg['out'].stat().st_size,
        'base': cfg['base'].name, 'latin_source': str(cfg['src']), 'scale': scale,
        'glyphs_total': len(f.getGlyphOrder()), 'non_cjk_replaced': done,
        'non_cjk_missing_codepoints': len(missing), 'empty_outlines': empty,
        'vertical_out_of_hhea': len(out_h), 'vertical_sample': out_h[:15],
    }


if __name__ == '__main__':
    rep = {'branches': [build(t, c) for t, c in PLAN.items()]}
    REPORT.write_text(json.dumps(rep, ensure_ascii=False, indent=2))
    print('报告', REPORT, flush=True)
