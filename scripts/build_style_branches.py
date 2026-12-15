# -*- coding: utf-8 -*-
"""给 Anthropic Sans CJK 做两枚风格分支：仿宋 / 楷体。

基底：AnthropicSans-Regular-CJK.ttf（UPM 2000，全角步进 1988，42,573 字形）
只替换 s_ / t_ 的 CJK 轮廓；西文、cmap、hmtx、GSUB、GPOS、度量一律不动。
仿宋源：朱雀仿宋（主） + 剔骨仿宋（补缺）
楷体源：糯楷 Nuokai（基于霞鹜文楷）
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

R = Path('/data/workspace')
BASE = R / 'AnthropicSans-Regular-CJK.ttf'
SOURCES = {
    'zhuque': '/usr/share/fonts/truetype/zhuque-fangsong/ZhuqueFangsong-Regular.ttf',
    'tigu':   R / 'tkFangSong.ttf',
    'nuokai': R / 'Nuokai-Regular.ttf',
}
OUT = {
    'Fangsong': R / 'AnthropicSans-Regular-CJK-Fangsong.ttf',
    'Kai':      R / 'AnthropicSans-Regular-CJK-Kai.ttf',
}
REPORT = R / 'build_style_branches_report.json'

# CJK 相关区段：只有落在这些区段的码位才允许换风格，西文一根不碰
CJK_RANGES = [
    (0x2E80, 0x2FDF), (0x3000, 0x303F), (0x3040, 0x30FF),
    (0x3100, 0x312F), (0x31A0, 0x31EF), (0x3200, 0x33FF),
    (0x3400, 0x4DBF), (0x4E00, 0x9FFF), (0xF900, 0xFAFF),
    (0xFE10, 0xFE4F), (0xFF00, 0xFFEF),
    (0x20000, 0x2A6DF), (0x2F800, 0x2FA1F),
]
def is_cjk(cp):
    return any(a <= cp <= z for a, z in CJK_RANGES)

NAME_RE = re.compile(r'^[st]_uni([0-9A-Fa-f]{4,6})$')

PLAN = {
    'Fangsong': ['zhuque'],
    'Kai':      ['nuokai'],
}
NAMES = {
    'Fangsong': ('Anthropic Sans CJK Fangsong', 'AnthropicSansCJK-Fangsong'),
    'Kai':      ('Anthropic Sans CJK Kai',      'AnthropicSansCJK-Kai'),
}
CREDITS = {
    'Fangsong': ('CJK outlines: Zhuque Fangsong (technical preview), Copyright 2023 JadeFoci, '
                 'SIL OFL 1.1. '
                 'Latin outlines: Anthropic Sans; OPPO Sans 4.0 fallback outlines; '
                 'rights remain with their respective holders. Derivative licensed under SIL OFL 1.1.'),
    'Kai':      ('CJK outlines: Nuokai, derived from LXGW WenKai v1.510, Klee One and Gaegu, '
                 'Copyright 2021-2026 LXGW, SIL OFL 1.1. '
                 'Latin outlines: Anthropic Sans; OPPO Sans 4.0 fallback outlines; '
                 'rights remain with their respective holders. Derivative licensed under SIL OFL 1.1.'),
}


def cp_of(name):
    m = NAME_RE.match(name)
    if not m:
        return None
    cp = int(m.group(1), 16)
    return cp if is_cjk(cp) else None


def build(variant):
    print(f'=== {variant} ===', flush=True)
    f = TTFont(str(BASE))
    order = list(f.getGlyphOrder())
    glyf = f['glyf']
    hmtx = f['hmtx'].metrics

    srcs = {}
    for key in PLAN[variant]:
        p = SOURCES[key]
        s = TTFont(str(p))
        srcs[key] = {'font': s, 'cmap': s.getBestCmap(), 'hmtx': s['hmtx'].metrics,
                     'gs': s.getGlyphSet()}

    used = Counter()
    fallback = 0
    empty = 0
    total = 0
    vertical_out = []
    for i, nm in enumerate(order):
        cp = cp_of(nm)
        if cp is None:
            continue
        total += 1
        chosen = None
        for key in PLAN[variant]:
            if cp in srcs[key]['cmap']:
                chosen = key
                break
        if chosen is None:
            fallback += 1
            continue
        sd = srcs[chosen]
        sgn = sd['cmap'][cp]
        sadv = sd['hmtx'][sgn][0]
        tadv = hmtx[nm][0]
        # 等比倍率：把源的一格放到基底的一格；组合音符沿用全角倍率
        scale = (tadv / sadv) if sadv else (1988 / 1000)
        try:
            rec = DecomposingRecordingPen(sd['gs'])
            sd['gs'][sgn].draw(rec)
            pen = TTGlyphPen(None)
            rec.replay(pen)
        except Exception as e:
            raise RuntimeError(f'{variant} {nm} <- {chosen}:{sgn} 取轮廓失败: {e}')
        g = pen.glyph()
        coords = [(x * scale, y * scale) for x, y in g.coordinates]
        if not coords:
            empty += 1
            from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
            g.coordinates = GlyphCoordinates([])
            glyf.glyphs[nm] = g
            used[chosen] += 1
            continue
        xs = [x for x, _ in coords]
        ys = [y for _, y in coords]
        w = max(xs) - min(xs)
        off = (tadv - w) / 2 - min(xs) if tadv else -(max(xs) + min(xs)) / 2
        from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
        g.coordinates = GlyphCoordinates([(int(round(x + off)), int(round(y))) for x, y in coords])
        glyf.glyphs[nm] = g
        used[chosen] += 1
        ymin, ymax = int(round(min(ys))), int(round(max(ys)))
        if ymax > f['hhea'].ascent or ymin < f['hhea'].descent:
            vertical_out.append((nm, ymin, ymax))
        if i % 10000 == 0:
            print(f'  ... {i}/{len(order)}', flush=True)

    print(f'  可换字形 {total} | 已换 {sum(used.values())} | 沿用基底 {fallback} | 空轮廓 {empty}', flush=True)
    print(f'  来源分布 {dict(used)} | 垂直度量外 {len(vertical_out)}', flush=True)

    # 简繁两侧对齐：风格源只有 SC 一套笔形，ss01 / locl 的 13,097 对映射
    # 全部改成共轮廓，避免切换时某一侧忽然跳回 OPPO 黑体。
    m = f['GSUB'].table.LookupList.Lookup[23].SubTable[0].mapping
    gset = f.getGlyphSet()
    aligned = 0
    for sname, tname in m.items():
        rec = DecomposingRecordingPen(gset)
        gset[sname].draw(rec)
        pen = TTGlyphPen(None)
        rec.replay(pen)
        glyf.glyphs[tname] = pen.glyph()
        aligned += 1
    print(f'  简繁两侧共轮廓对齐 {aligned} 对', flush=True)

    family, ps = NAMES[variant]
    name = f['name']
    vals = {
        0: CREDITS[variant],
        1: family,
        2: 'Regular',
        3: f'1.000;YB;{ps}-Regular; style branch of Anthropic Sans CJK',
        4: family + ' Regular',
        6: ps + '-Regular',
        13: 'CJK outlines are licensed under the SIL Open Font License, Version 1.1; '
            'Latin outlines remain governed by their original holder. See FONT-NOTICES.md.',
        14: 'https://openfontlicense.org/',
    }
    for nid, v in vals.items():
        name.setName(v, nid, 3, 1, 0x409)
        name.setName(v, nid, 1, 0, 0)
    f['head'].fontRevision = 1.0

    out = OUT[variant]
    f.save(str(out))
    print('  已写出', out.name, round(out.stat().st_size / 1048576, 2), 'MiB', flush=True)
    return {
        'variant': variant, 'family': family, 'postscript': ps,
        'output': out.name, 'size': out.stat().st_size,
        'sources': PLAN[variant], 'glyphs_total': len(order),
        'cjk_glyph_candidates': total, 'replaced': sum(used.values()),
        'source_usage': dict(used), 'fallback_to_oppo': fallback,
        'empty_outlines': empty, 'vertical_out_of_hhea': len(vertical_out),
        'simplified_traditional_aligned_pairs': aligned,
        'vertical_sample': vertical_out[:20],
    }


if __name__ == '__main__':
    rep = {'base': BASE.name, 'branches': [build(v) for v in ('Fangsong', 'Kai')]}
    REPORT.write_text(json.dumps(rep, ensure_ascii=False, indent=2))
    print('报告', REPORT, flush=True)
