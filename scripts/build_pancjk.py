# -*- coding: utf-8 -*-
"""给 Anthropic Sans CJK 补上日文假名 / 韩文，并做 Ja / Ko 分支与 Pan 合并版.

字形来源:
  西文 .............. Anthropic Sans (原样保留)
  简/繁汉字 ........ OPPO Sans 4.0 / 4.0 TC (原有 s_/t_ 字形, 原样保留)
  假名 / Hangul / 日韩地域汉字 ... Noto Sans CJK JP / KR (SIL OFL 1.1)
                     /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc

Noto 是 CFF (三次曲线, UPM 1000); 本字体是 TrueType glyf (二次曲线, UPM 2000).
用 Cu2QuPen 逐字形重绘, 坐标 ×1.988 (= 1988/2000), 与原汉字 1988 全角步进对齐.

产物:
  AnthropicSans-Regular-CJK-JP.ttf   日文分支: 默认日文汉字 + 假名
  AnthropicSans-Regular-CJK-KR.ttf   韩文分支: 默认韩文汉字 + Hangul/Jamo
  AnthropicSans-Regular-CJK-Pan.ttf  合并版: 简/繁/日/韩全含, locl 自动切换,
                                     ss01→繁体 ss02→日文 ss03→韩文
"""
import math, os, sys, time
from collections import OrderedDict
from pathlib import Path

from fontTools.ttLib import TTFont, TTCollection
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.ttLib.tables import otTables

BASE = Path('/data/workspace')
MAIN = BASE / 'AnthropicSans-Regular-CJK.ttf'
NOTO = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
SCALE = 1.988          # Noto UPM 1000 -> 2000, 再对齐本字体 1988 全角步进

# 需要补的文字区段 (全部落在 BMP, format 4 装得下)
RANGES = [
    (0x3040, 0x309F, '平假名'),
    (0x30A0, 0x30FF, '片假名'),
    (0x31F0, 0x31FF, '片假名音标扩展'),
    (0xFF61, 0xFF9F, '半角片假名'),
    (0x3000, 0x303F, 'CJK 标点补齐'),
    (0x1100, 0x11FF, 'Hangul Jamo'),
    (0x3130, 0x318F, '兼容 Jamo'),
    (0xA960, 0xA97F, 'Jamo 扩展 A'),
    (0xD7B0, 0xD7FF, 'Jamo 扩展 B'),
    (0xAC00, 0xD7A3, 'Hangul 音节'),
]
HAN_RANGES = [(0x4E00, 0x9FFF), (0x3400, 0x4DBF), (0xF900, 0xFAFF)]


def log(*a):
    print(*a, flush=True)


def build():
    t0 = time.time()
    main = TTFont(MAIN)
    col = TTCollection(NOTO, lazy=False)
    jp, kr = col.fonts[0], col.fonts[1]           # Noto Sans CJK JP / KR
    cm_jp, cm_kr = jp.getBestCmap(), kr.getBestCmap()
    gs_jp, gs_kr = jp.getGlyphSet(), kr.getGlyphSet()
    hm_jp, hm_kr = jp['hmtx'].metrics, kr['hmtx'].metrics

    existing = set(main.getBestCmap())
    glyf = main['glyf']
    hmtx = main['hmtx']
    cmap_tables = main['cmap'].tables
    new_names = OrderedDict()                    # name -> (noto_font_idx, cid)
    cp_to_new = {}                               # cp -> glyph name

    # ---------------------------------------------------------------- 1. 假名 / Hangul / 标点
    for a, b, label in RANGES:
        hit = 0
        for cp in range(a, b + 1):
            if cp in existing:
                continue
            # 日文用 JP 变体, 韩文用 KR 变体; 两者假名/Hangul 轮廓一致, 统一取 JP
            cid = cm_jp.get(cp) or cm_kr.get(cp)
            if not cid:
                continue
            try:
                gs_jp[cid]
            except KeyError:
                continue
            name = 'x_%04X' % cp
            new_names[name] = (0, cid, cp)
            cp_to_new[cp] = name
            hit += 1
        log(f'  {label:20s} +{hit}')
    log(f'文字类新增字形: {len(new_names)}  ({time.time()-t0:.0f}s)')

    # ---------------------------------------------------------------- 2. 日/韩地域汉字
    # 按 Noto 的 cid 去重: JP 与 KR 共用的字形只存一份, 否则会撑爆 uint16 glyph 上限.
    han = [cp for a, b in HAN_RANGES for cp in range(a, b + 1)]
    ja_map, ko_map = {}, {}
    cid_to_name = {}

    def regional_name(cid, owner):
        """按 Noto cid 去重: JP 与 KR 共用的字形只存一份."""
        if cid not in cid_to_name:
            nm = 'r_%s' % cid.replace('cid', '')
            cid_to_name[cid] = nm
            # cid 可能只在 KR 变体里存在, 记下该从哪张字体取轮廓
            new_names[nm] = (owner, cid, None)
        return cid_to_name[cid]

    cm_sc = col.fonts[2].getBestCmap()
    for cp in han:
        if cp not in cm_sc or cp not in cm_jp or cp not in cm_kr:
            continue
        a, b, s = cm_jp[cp], cm_kr[cp], cm_sc[cp]
        if a != s:
            owner = 0 if a in gs_jp else (1 if a in gs_kr else 0)
            ja_map[cp] = regional_name(a, owner)
        if b != s:
            owner = 0 if b in gs_jp else 1
            ko_map[cp] = regional_name(b, owner)
    log(f'日文地域差异 {len(ja_map)} 码位 / 韩文 {len(ko_map)} 码位 / 去重后字形 {len(cid_to_name)}')
    log(f'总字形预估: {main["maxp"].numGlyphs + len(new_names)}  (上限 65535)')
    assert main['maxp'].numGlyphs + len(new_names) <= 65535, 'glyph 数超 uint16 上限'

    # ---------------------------------------------------------------- 3. 逐个重绘并写入 glyf
    done = 0
    HANGUL = set(range(0xAC00, 0xD7A4)) | set(range(0x1100, 0x1200)) | \
                set(range(0x3130, 0x3190)) | set(range(0xA960, 0xA980)) | set(range(0xD7B0, 0xD800))
    for name, (idx, cid, cp) in new_names.items():
        f = jp if idx == 0 else kr
        gs = gs_jp if idx == 0 else gs_kr
        hm = hm_jp if idx == 0 else hm_kr
        pen = TTGlyphPen(None)
        try:
            gs[cid].draw(Cu2QuPen(pen, max_err=1.0, reverse_direction=True))
        except Exception as e:
            log('  skip', name, cid, type(e).__name__)
            continue
        g = pen.glyph()
        if g.numberOfContours == 0:              # 空格类
            g.numberOfContours = 0
        else:
            g.coordinates.scale((SCALE, SCALE))
        adv, _lsb = hm.get(cid, (1000, 0))
        adv = 1988 if (cp in HANGUL) else int(round(adv * SCALE))  # 韩文与汉字同宽坐齐
        coords = getattr(g, 'coordinates', None)
        lsb = int(round(min(c[0] for c in coords))) if coords is not None and len(coords) else 0
        try:
            g.recalcBounds(glyf)
        except Exception:
            pass
        glyf.glyphs[name] = g
        glyf.glyphOrder.append(name)
        hmtx.metrics[name] = (adv, lsb)
        done += 1
        if done % 4000 == 0:
            log(f'  重绘 {done}/{len(new_names)}  ({time.time()-t0:.0f}s)')
    log(f'重绘完成 {done} 个字形  ({time.time()-t0:.0f}s)')

    # cmap: 四张子表同步加码位 (全部 BMP, format 4 也收得下)
    for cp, name in cp_to_new.items():
        for t in cmap_tables:
            t.cmap[cp] = name
    main['maxp'].numGlyphs = len(glyf.glyphOrder)
    try:
        main['maxp'].recalc(main)
    except Exception as e:
        log('  maxp.recalc warn', e)
    # OS/2 Unicode Range: 有些软件靠它判断"这字体认不认假名/韩文", 按 Noto 的位补齐
    os2 = main['OS/2']; nos2 = jp['OS/2']
    for i in (1, 2, 3, 4):
        k = 'ulUnicodeRange%d' % i
        if hasattr(os2, k) and hasattr(nos2, k):
            setattr(os2, k, getattr(os2, k) | getattr(nos2, k))
    main['hhea'].numberOfHMetrics = len(glyf.glyphOrder)   # 全量 hmetrics, 避免新增字形取错步进
    # post 保持 format 2.0: fontTools 编译时会把新字形名自动追加进 extraNames

    # ---------------------------------------------------------------- 4. GSUB: 加 ja / ko 的 locl 与手动开关
    gsub = main['GSUB'].table
    feat_list = gsub.FeatureList.FeatureRecord
    lookup_list = gsub.LookupList.Lookup

    def add_single_subst(mapping, tag_note):
        lk = otTables.Lookup()
        lk.LookupType = 1
        lk.LookupFlag = 0
        st = otTables.SingleSubst()
        st.mapping = dict(mapping)
        st.Format = 2
        lk.SubTable = [st]
        lookup_list.append(lk)
        return len(lookup_list) - 1

    # 源字形: 默认 cmap 指向的简体字形名
    def src_name(cp):
        nm = 's_uni%04X' % cp
        return nm if nm in glyf.glyphs else ('t_uni%04X' % cp if 't_uni%04X' % cp in glyf.glyphs else None)

    ja_map2, ko_map2 = {}, {}
    for cp, dst in ja_map.items():
        s = src_name(cp)
        if s and dst in glyf.glyphs:
            ja_map2[s] = dst
    for cp, dst in ko_map.items():
        s = src_name(cp)
        if s and dst in glyf.glyphs:
            ko_map2[s] = dst
    log(f'locl 可替换映射: ja={len(ja_map2)} ko={len(ko_map2)}')

    lk_ja = add_single_subst(ja_map2, 'ja')
    lk_ko = add_single_subst(ko_map2, 'ko')

    def new_feature(tag, lookup_idx):
        fr = otTables.FeatureRecord()
        fr.FeatureTag = tag
        fr.Feature = otTables.Feature()
        fr.Feature.FeatureParams = None
        fr.Feature.LookupListIndex = [lookup_idx]
        fr.Feature.LookupCount = 1
        feat_list.append(fr)
        return len(feat_list) - 1

    fi_ja_locl = new_feature('locl', lk_ja)
    fi_ko_locl = new_feature('locl', lk_ko)
    fi_ss02 = new_feature('ss02', lk_ja)
    fi_ss03 = new_feature('ss03', lk_ko)

    # 通用 feature 索引 (排除所有 locl / ss01 / ss02 / ss03), 供新 LangSys 继承
    common_fi = [i for i, fr in enumerate(feat_list)
                 if fr.FeatureTag not in ('locl', 'ss01', 'ss02', 'ss03')]

    def add_lang(script_tag, lang_tag, extra_fi):
        for sr in gsub.ScriptList.ScriptRecord:
            if sr.ScriptTag != script_tag:
                continue
            ls = otTables.LangSys()
            ls.LookupOrder = None
            ls.ReqFeatureIndex = 0xFFFF
            ls.FeatureIndex = sorted(set(common_fi + extra_fi))
            ls.FeatureCount = len(ls.FeatureIndex)
            rec = otTables.LangSysRecord()
            rec.LangSysTag = lang_tag
            rec.LangSys = ls
            recs = list(sr.Script.LangSysRecord or []) + [rec]
            recs.sort(key=lambda r: r.LangSysTag)     # 规范要求有序, HarfBuzz 走二分查找
            sr.Script.LangSysRecord = recs
            sr.Script.LangSysCount = len(recs)
            return True
        return False

    for st in ('hani', 'hant'):
        add_lang(st, 'JAN ', [fi_ja_locl])       # 日文: 汉字自动走日文字形
        add_lang(st, 'KOR ', [fi_ko_locl])       # 韩文: 汉字自动走韩文字形
    # ss02 / ss03 是手动开关, 挂到所有 Script 的所有 LangSys (含汉字段)
    for sr in gsub.ScriptList.ScriptRecord:
        L = [sr.Script.DefaultLangSys] + [x.LangSys for x in (sr.Script.LangSysRecord or [])]
        for ls in L:
            if ls is None:
                continue
            ls.FeatureIndex = sorted(set(list(ls.FeatureIndex) + [fi_ss02, fi_ss03]))
            ls.FeatureCount = len(ls.FeatureIndex)
    feat_list_count = len(feat_list)
    log(f'GSUB: lookup {len(lookup_list)} / feature {feat_list_count} / lang JAN,KOR 已挂')

    # ---------------------------------------------------------------- 5. 三个变体
    def name_table(f, family, ps, note):
        nt = f['name']
        for r in nt.names:
            if r.platformID != 3:
                continue
            if r.nameID == 1: r.string = family.encode('utf-16-be')
            elif r.nameID == 3: r.string = (family + ' Regular; ' + note).encode('utf-16-be')
            elif r.nameID == 4: r.string = (family + ' Regular').encode('utf-16-be')
            elif r.nameID == 6: r.string = ps.encode('utf-16-be')
            elif r.nameID == 16: r.string = family.encode('utf-16-be')
            elif r.nameID == 17: r.string = b'Regular'
            elif r.nameID == 0:
                r.string = ('Portions of the CJK glyphs (c) 2014-2025 Adobe, '
                            'Source Han Sans / Noto Sans CJK, SIL OFL 1.1; '
                            'Latin: Anthropic Sans; SC/TC: OPPO Sans 4.0').encode('utf-16-be')

    # 保存一份"带全部特性"的基底, 分支从它派生
    pan_path = BASE / 'AnthropicSans-Regular-CJK-Pan.ttf'
    name_table(main, 'Anthropic Sans CJK Pan', 'AnthropicSansCJKPan-Regular',
               'CJK glyphs: OPPO Sans 4.0 + Noto Sans CJK JP/KR (OFL)')
    main.save(pan_path)
    log('saved', pan_path.name, pan_path.stat().st_size // 1024, 'KB')

    # 分支: cmap 默认指向该语言字形, 并移除会与之打架的 locl/ssXX feature
    for tag, emap, family, ps, fname in [
        ('JP', ja_map, 'Anthropic Sans CJK JP', 'AnthropicSansCJKJP-Regular',
         'AnthropicSans-Regular-CJK-JP.ttf'),
        ('KR', ko_map, 'Anthropic Sans CJK KR', 'AnthropicSansCJKKR-Regular',
         'AnthropicSans-Regular-CJK-KR.ttf'),
    ]:
        f = TTFont(pan_path)
        have = set(f.getBestCmap())
        # cmap 默认 (只改主字体已收录的码位, 三款覆盖保持一致)
        for t in f['cmap'].tables:
            for cp, dst in emap.items():
                if cp in have and dst in f['glyf'].glyphs:
                    t.cmap[cp] = dst
        # 移除 locl / ss01 / ss02 / ss03 的 FeatureRecord, 重挂 Script 的 FeatureIndex
        g = f['GSUB'].table
        keep = [i for i, fr in enumerate(g.FeatureList.FeatureRecord)
                if fr.FeatureTag not in ('locl', 'ss01', 'ss02', 'ss03')]
        remap = {old: new for new, old in enumerate(keep)}
        g.FeatureList.FeatureRecord = [g.FeatureList.FeatureRecord[i] for i in keep]
        for sr in g.ScriptList.ScriptRecord:
            L = [sr.Script.DefaultLangSys] + [x.LangSys for x in (sr.Script.LangSysRecord or [])]
            for ls in L:
                if ls is None: continue
                ls.FeatureIndex = [remap[x] for x in ls.FeatureIndex if x in remap]
                ls.FeatureCount = len(ls.FeatureIndex)
        name_table(f, family, ps, 'CJK glyphs: OPPO Sans 4.0 + Noto Sans CJK ' + tag + ' (OFL)')
        out = BASE / fname
        f.save(out)
        log('saved', out.name, out.stat().st_size // 1024, 'KB')
        f.close()

    col.close()
    main.close()
    log('ALL DONE', round(time.time() - t0, 1), 's')


if __name__ == '__main__':
    build()
