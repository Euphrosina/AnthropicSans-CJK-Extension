# -*- coding: utf-8 -*-
"""字体样张渲染器 · 纸样风 (Paper Specimen)

依据 specimen.md:
  - 成品宽 1600~2400px, 2 倍图, 逻辑宽 = 成品宽 / 2 (此处 900)
  - 安全边距 8~10% (取 9%), 单栏流共用一条左边界与基线
  - 五区块顺序固定: 头部 / 字符集总览 / 字号阶梯 / 段落样本 / 细节特写
  - 主体版式: 单栏流 + 反白块; 附加页脚台账 (合计 3 项)
  - 纸样风: 暖白 #F5F1E8 + 极轻颗粒; 无描边/投影/渐变/结构分隔线
  - 每字体出浅底深字 + 深底浅字两版, 兼顾小字与反白检验
  - 只列字体真正覆盖的字符, 缺字跳过并打印警告
  - 标注字号 = 所在区块正文低 1~2 级且 >=10; 非阶梯字号取 0.7 倍
"""
import argparse, math, sys, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

# ------------------------------------------------------------------ 全局
S = 2                       # 2 倍图: 逻辑值只在这里乘一次
LOG_W = 900
W = LOG_W * S               # 1800 成品宽, 落在 1600~2400
PAD = round(LOG_W * 0.09)   # 81 逻辑 = 9% 安全边距
CW = LOG_W - 2 * PAD        # 738 逻辑内容宽
LADDER = [10, 12, 16, 24, 36, 48, 72]
LINE = 1.45                 # 行距系数 (1.4~1.5)
GAP = 26                    # 区块间留白, 介于半个到一个行高

PAPER = dict(
    bg=(245, 241, 232),      # #F5F1E8 暖白
    ink=(42, 39, 33),        # 深墨
    sub=(107, 100, 89),      # 次级, 对比度 > 4.5:1
    accent=(140, 59, 46),    # 赭红, 全图唯一强调色
    rev_bg=(42, 39, 33),     # 反白块
    rev_ink=(245, 241, 232),
)
DARK = dict(
    bg=(20, 18, 15),         # 近黑暖调 (反白检验版)
    ink=(240, 236, 226),
    sub=(184, 176, 162),
    accent=(200, 121, 95),
    rev_bg=(245, 241, 232),  # dark 版里反白块改为纸色块, 检验浅底小字
    rev_ink=(42, 39, 33),
)

# ------------------------------------------------------------------ 字符集候选
LATIN_UP = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
LATIN_LO = 'abcdefghijklmnopqrstuvwxyz'
DIGITS = '0123456789'
PUNCT = '.,:;!?()[]{}<>«»‹›—–…·\'"“”‘’/\\@#$%&*+-=<>~^|`'
CJK_PUNCT = '　、。〃々〇〈〉《》「」『』【】〔〕！？，．：；～￥'
COMMON_HAN = (
    '的一是在不了有人这中大为上个国我以要他时来用们生到作地于出就分对成会可主发年动同工也能下过子说产种面而方后多定行学法所民'
    '得经十三之进着等部度家电力里如水化高自二理起小物现实加量都两体制机当使点从业本去把性好应开它合还因由其些然前外天政四日那'
    '社义事平形相全表间样与关各重新线内数正心反你明看原又么利比或但质气第向道命此变条只没结解问意建月公无系军很情者最立代想已'
    '通并提直题党程展五果料象员革位入常文总次品式活设及管特件长求老头基资边流路级少图山统接知较将组见计别她手角期根论运农指几'
)
TC_DIFF = '體門數說為這國風發會東樂書長體臺灣與歸舊體'
KANA = (
    'あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん'
    'アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン'
    'ゃゅょっャュョッがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽゐゑゔヴヵヶ'
    'ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉｰ｡｢｣､･'
)
HANGUL = (
    '가나다라마바사아자차카타파하거너더러머버서어저처커터퍼허고노도로모보소오조초코토포호'
    '한글음절대한민국서울부산글꼴서체인쇄조판자모받침'
    'ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ'
)
JA_HAN = '日本語東京大阪京都令和年月日時分働畑辻込峠'
KO_HAN = '大韓民國서울釜山한글경제문화사회歷史骨直令次'

PARAGRAPH = (
    '把一枚西文字体摊开，让汉字住进同一间两千格的小屋，笔画要站得一样齐，行气才不会断。'
    '拉丁的骨架原样留住，简体的笔形与繁体的笔形各自备好，日文假名与韩文音节也挨着坐下。'
    '同一行里西文不高不矮，汉字按全角跟上；小到十像素仍认得出，大到海报尺寸也不空心。'
    '字腔里留着呼吸，收笔有角度，端点干净，反白的时候墨色不糊成一团。'
    '这不是给谁看的说明书，是一张让人不装字体也能下判断的纸：长什么样，小字能不能读，粗细差在哪。'
)

STEP_TEXT = 'Anthropic 中文日本語한국어 2026 · 字形标本 文骨あ한 Abc 123'


def label_sz(body):
    """标注取比正文低一到两级、且 >=10; 非阶梯字号取 0.7 倍."""
    if body in LADDER:
        i = LADDER.index(body)
        j = i - 2 if body >= 36 else i - 1
        return LADDER[max(0, j)]
    return max(10, round(body * 0.7))


class Specimen:
    def __init__(self, path, name, sub, theme, version='1.1.0-dev', license='SIL OFL 1.1'):
        self.path = str(path)
        self.name = name
        self.sub = sub
        self.T = theme
        self.version = version
        self.license = license
        self.cmap = set(TTFont(self.path).getBestCmap().keys())
        self._fc = {}
        self.blocks = []
        self.warnings = []

    def font(self, sz):
        k = max(6, int(round(sz * S)))
        if k not in self._fc:
            self._fc[k] = ImageFont.truetype(self.path, k)
        return self._fc[k]

    # ---------------------------------------------------------------- 绘制原语 (入参全为逻辑值)
    def txt(self, d, x, y, s, sz, fill=None, anchor='ls', tr=0):
        f = self.font(sz)
        if tr:
            for c in s:
                d.text((round(x * S), round(y * S)), c, font=f,
                       fill=fill or self.T['ink'], anchor=anchor)
                x += f.getlength(c) / S + tr
        else:
            d.text((round(x * S), round(y * S)), s, font=f,
                   fill=fill or self.T['ink'], anchor=anchor)
        return f.getlength(s) / S

    def grid_line(self, d, x, y, chars, sz, fill=None, step=None):
        """统一按 em 框对齐: 固定步进, 不逐字微调位置."""
        f = self.font(sz)
        em = f.getlength('文') / S if step is None else step
        cur = x
        for c in chars:
            d.text((round(cur * S), round(y * S)), c, font=f,
                   fill=fill or self.T['ink'], anchor='ls')
            cur += em
        return em

    def covered(self, s):
        """只列字体真正覆盖的字, 缺字跳过并记警告."""
        out, miss, seen = [], [], set()
        for c in s:
            if ord(c) not in self.cmap:
                miss.append(c)
            elif c not in seen:
                seen.add(c); out.append(c)
        for c in dict.fromkeys(miss):
            self.warnings.append('U+%04X %s' % (ord(c), c))
        return ''.join(out)

    def wrap(self, s, sz, max_chars=36, max_w=None):
        f = self.font(sz)
        lim = (CW if max_w is None else max_w)
        lines, cur = [], ''
        for c in s:
            t = cur + c
            if len(t) > max_chars or f.getlength(t) / S > lim:
                lines.append(cur); cur = c
            else:
                cur = t
        if cur: lines.append(cur)
        return lines

    # ---------------------------------------------------------------- 区块
    def b_header(self):
        T = self.T
        # 1.333 等比: 54 / 40.5 / 30.375 / 22.78
        sizes = [54, 40.5, 30.375, 22.78]
        h = 54 * 1.45 + 40.5 * 1.45 + 30.375 * 1.45 + 22.78 * 1.45 * 3 + 34

        def fn(d, y):
            self.txt(d, PAD, y + 54 * 0.82, self.name, sizes[0], T['ink'])
            y += 54 * 1.45
            self.txt(d, PAD, y + 40.5 * 0.82, self.sub, sizes[1], T['accent'])
            y += 40.5 * 1.45
            self.txt(d, PAD, y + 30.375 * 0.82,
                     '字体样张 / TYPE SPECIMEN · 纸样风', sizes[2], T['ink'])
            y += 30.375 * 1.45
            meta = [
                'Version ' + self.version + '   ·   2× 图 / 成品 1800 px / 逻辑宽 900 px',
                'License ' + self.license + '（Noto CJK 部分）· 上游条款见 FONT-NOTICES',
                '2026-12-07   ·   浅底检验版' if T is PAPER else '2026-12-07   ·   深底反白检验版',
            ]
            for m in meta:
                self.txt(d, PAD, y + 22.78, m, sizes[3], T['sub'])
                y += 22.78 * 1.45
        return fn, h

    def b_charset(self):
        T = self.T
        groups = [
            ('拉丁大写 / LATIN CAPS', self.covered(LATIN_UP)),
            ('拉丁小写 / LATIN LOWER', self.covered(LATIN_LO)),
            ('数字与西文标点 / DIGITS & PUNCT', self.covered(DIGITS + PUNCT)),
            ('中文标点 / CJK PUNCT', self.covered(CJK_PUNCT)),
            ('中文常用字 / COMMON HAN', self.covered(COMMON_HAN)),
            ('繁体差异字 / TC FORMS', self.covered(TC_DIFF)),
            ('日文假名 / KANA', self.covered(KANA)),
            ('韩文与字母 / HANGUL & JAMO', self.covered(HANGUL)),
            ('日文汉字 / JA HAN', self.covered(JA_HAN)),
            ('韩文汉字 / KO HAN', self.covered(KO_HAN)),
        ]
        sz, lab = 20, 14          # 非阶梯字号 20 -> 标注 0.7 倍 = 14
        lh = sz * LINE
        step = self.font(sz).getlength('文') / S
        per = max(1, int(CW // step))
        rows = {g: [s[i:i + per] for i in range(0, len(s), per)] or ['']
                for g, s in groups}
        nlines = sum(len(v) for v in rows.values())
        h = nlines * lh + len(groups) * (lab * 1.45 + 8) + 12

        def fn(d, y):
            for title, s in groups:
                self.txt(d, PAD, y + lab, title + '   ·   ' + str(len(s)) + ' 字',
                         lab, T['sub'])
                y += lab * 1.45 + 8
                for line in rows[title]:
                    self.grid_line(d, PAD, y + sz * 0.82, line, sz, T['ink'], step)
                    y += lh
        return fn, h

    def b_steps(self):
        T = self.T
        h = sum(sz * LINE for sz in LADDER) + 12

        def fn(d, y):
            f_cache = {}
            for sz in LADDER:
                f = self.font(sz)
                lab = label_sz(sz)
                reserve = lab * 4.8 + 14          # 给右对齐标注留出净空
                # 该级能放下的前缀, 不硬塞
                s, acc = '', 0.0
                for c in STEP_TEXT:
                    w = f.getlength(c) / S
                    if acc + w > CW - reserve: break
                    s += c; acc += w
                self.txt(d, PAD, y + sz * 0.82, s, sz, T['ink'])
                self.txt(d, PAD + CW - 10, y + sz * 0.82,
                         str(sz) + ' px', lab, T['sub'], anchor='rs')
                y += sz * LINE
        return fn, h

    def b_paragraph(self):
        T = self.T
        sz, lab = 20, 14
        lines = self.wrap(PARAGRAPH, sz, max_chars=36)
        lh = sz * LINE
        h = len(lines) * lh + lab * 1.45 + 10

        def fn(d, y):
            self.txt(d, PAD, y + lab, '段落样本 / PARAGRAPH   ·   行宽 36 字 / 行距 1.45',
                     lab, T['sub'])
            y += lab * 1.45 + 10
            for ln in lines:
                self.txt(d, PAD, y + sz * 0.82, ln, sz, T['ink'])
                y += lh
        return fn, h

    def b_detail(self):
        T = self.T
        chars = self.pick_detail()
        target_h = 220                       # 220 逻辑 px = 440 成品 px
        box_w = 260                          # 按实测 ink 宽留足, 不越安全边距
        gapx = CW - 2 * box_w - 16
        lab = 12
        note_h = lab * 1.45 * 2 + 10
        h = target_h + 26 + note_h + 14

        def fit(ch):
            lo, hi = 20.0, 400.0
            for _ in range(20):
                mid = (lo + hi) / 2
                bb = self.font(mid).getbbox(ch)
                if (bb[3] - bb[1]) / S < target_h: lo = mid
                else: hi = mid
            return lo

        def fn(d, y):
            top = y
            sizes = [fit(c) for c in chars]
            # 三字并排, 左边界对齐, 共用同一基线
            base = top + target_h * 0.86
            for i, (c, sz) in enumerate(zip(chars, sizes)):
                x = PAD + i * (box_w + gapx)
                self.txt(d, x, base, c, sz, T['ink'])
            # 第一个字上标三处: 字腔 / 收笔角度 / 笔画端点 (真实轮廓实测)
            self.mark(d, PAD, base, chars[0], sizes[0], box_w, target_h, T)
            y = top + target_h + 26
            self.txt(d, PAD, y + lab,
                     '1 字腔 / counter   2 收笔角度 / terminal angle   3 笔画端点 / stroke end',
                     lab, T['sub'])
            y += lab * 1.45
            self.txt(d, PAD, y + lab,
                     '细节字高 220 逻辑 px / 440 成品 px · 真实轮廓，非替代稿 · 标注亦用本字体',
                     lab, T['sub'])
        return fn, h

    def mark(self, d, x, base, ch, sz, box_w, target_h, T):
        """用真实墨迹像素找三处特征, 画 4px 实心方标 (非描边非投影)."""
        pad = 6
        lw, lh = int((box_w + 2 * pad) * S), int((target_h + 2 * pad) * S)
        tmp = Image.new('L', (lw, lh), 0)
        td = ImageDraw.Draw(tmp)
        px = pad * S
        py = int((target_h * 0.86 + pad) * S)
        td.text((px, py), ch, font=self.font(sz), fill=255, anchor='ls')
        a = np.array(tmp)
        ink = a > 110
        ys, xs = np.nonzero(ink)
        if len(xs) == 0: return
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        # 端点: 最左上
        k = np.argmin(xs + ys)
        p_end = (xs[k], ys[k])
        # 收笔: 最右下 (x 大且 y 大)
        k = np.argmax(xs * 1.0 + ys * 0.6)
        p_term = (xs[k], ys[k])
        # 字腔: bbox 内最靠近中心、且邻域无墨迹的空白点
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        best, bd = None, 1e18
        for yy in range(y0 + 8, y1 - 8, 6):
            for xx in range(x0 + 8, x1 - 8, 6):
                blk = ink[yy - 6:yy + 6, xx - 6:xx + 6]
                if blk.size and blk.mean() > 0.02: continue
                dist = (xx - cx) ** 2 + (yy - cy) ** 2
                if dist < bd: bd, best = dist, (xx, yy)
        p_counter = best or (int(cx), int(cy))
        for idx, (p, lab) in enumerate(zip([p_counter, p_term, p_end], '123')):
            lx = x + (p[0] / S) - pad
            ly = base - target_h * 0.86 - pad + (p[1] / S)
            r = 4
            d.rectangle((round((lx - r) * S), round((ly - r) * S),
                         round((lx + r) * S), round((ly + r) * S)), fill=T['accent'])
            self.txt(d, lx + 11, ly + 1, lab, 12, T['accent'], anchor='ms')

    def b_reverse(self):
        T = self.T
        lab = 10
        block_h = 3 * (12 * LINE) + 24      # 不少于三个行高

        def fn(d, y):
            d.rectangle((round(PAD * S), round(y * S),
                         round((PAD + CW - 12) * S), round((y + block_h) * S)),
                        fill=T['rev_bg'])
            yy = y + 18
            for sz in (10, 12):
                f = self.font(sz)
                s, acc = '', 0.0
                for c in STEP_TEXT:
                    w = f.getlength(c) / S
                    if acc + w > CW - 40: break
                    s += c; acc += w
                self.txt(d, PAD + 16, yy + sz * 0.82, s, sz, T['rev_ink'])
                self.txt(d, PAD + CW - 26, yy + sz * 0.82, str(sz) + ' px',
                         lab, T['rev_ink'], anchor='rs')
                yy += 12 * LINE
        return fn, block_h

    def b_footer(self):
        T = self.T
        sz = 10
        h = sz * 1.45 + 8

        def fn(d, y):
            self.txt(d, PAD, y + sz,
                     self.version + '  ·  63,860 glyphs  ·  ' + self.license +
                     ' (Noto CJK)  ·  build 20261207-pancjk', sz, T['sub'])
        return fn, h

    def pick_detail(self):
        if 'Pan' in self.name: return ['あ', '文']
        if 'JP' in self.name: return ['あ', '骨']
        return ['한', '骨']

    def build(self, out):
        T = self.T
        makers = [self.b_header(), self.b_charset(), self.b_steps(),
                  self.b_paragraph(), self.b_detail(), self.b_reverse()]
        for fn, h in makers: self.blocks.append((fn, h))
        footer, fh = self.b_footer()
        total = PAD + sum(h for _, h in self.blocks) + GAP * (len(self.blocks) - 1) \
                + GAP + fh + PAD
        H = int(math.ceil(total * S))
        # 暖白/近黑 + 极轻颗粒 (缩略图看不见), 铺底在画字之前
        arr = np.empty((H, W, 3), np.uint8)
        arr[:] = T['bg']
        n = np.random.default_rng(20261207).integers(-2, 3, (H, W, 1), dtype=np.int16)
        arr = np.clip(arr.astype(np.int16) + n, 0, 255).astype(np.uint8)
        img = Image.fromarray(arr, 'RGB')
        d = ImageDraw.Draw(img)
        y = float(PAD)
        for fn, h in self.blocks:
            fn(d, y)
            y += h + GAP
        footer(d, y)
        img.save(out, 'PNG', optimize=True)
        return img.size, total

    def report(self):
        if self.warnings:
            print('  [缺字跳过] ' + ' '.join(sorted(set(self.warnings))[:40]))
        else:
            print('  [缺字跳过] 无')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('font')
    ap.add_argument('--name', required=True)
    ap.add_argument('--sub', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--version', default='1.1.0-dev')
    ap.add_argument('--license', default='SIL OFL 1.1')
    ap.add_argument('--theme', choices=['light', 'dark', 'both'], default='both')
    a = ap.parse_args()
    themes = {'light': PAPER, 'dark': DARK} if a.theme == 'both' else {a.theme: (PAPER if a.theme == 'light' else DARK)}
    for key, T in themes.items():
        t0 = time.time()
        sp = Specimen(a.font, a.name, a.sub, T, a.version, a.license)
        size, logical_h = sp.build('%s-%s.png' % (a.out, key))
        print('%s: %s  逻辑高 %.0f px  %.1fs' %
              (a.name, size, logical_h, time.time() - t0), flush=True)
        sp.report()


if __name__ == '__main__':
    main()
