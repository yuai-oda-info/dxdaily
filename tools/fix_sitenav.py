#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MediKoto：全HTMLの共通ナビ（20項目・v13＋学会・セミナー）とCSSをそろえ、
v13（2026-10-20）：「栄養」の右に「介護職」（care.html）「医事・事務」（office.html）「リハビリ」（rehab.html）「医療技術」（medtech.html）を追加して19項目。PCは10列×2段・中幅5列×4段・スマホ3列×7段。ポータル v6（#roles の職種10リンク・バックナンバー18表）に対応。
v12（2026-10-16）：「病院SE」の右に「栄養」（nutrition.html・MediKoto Nutrition）を追加。PCは8列×2段・中幅5列×3段・スマホ3列×5段。
  続けて medikoto_searchdata.py（ポータルの本文検索データを search-data.json に分離）と medikoto_portal_check.py（締切の日付判定・重複統合・検証）を呼ぶ。
事例DX・海外DXの保存版とポータルのバックナンバー表を作る。
v10（2026-10-02）：「国の医療DX」の右に「サイバーDX」「感染症DX」を追加。PCは7列×2段。
同じフォルダの medikoto_themes.py があれば呼び、ポータルに THEME MAP・サイバーDX／感染症DXのバックナンバー・データソース（ボタンとポップアップ）を差し込み、
data/sources.json（情報源の一覧）を更新して sources.html を作り直す。
v11（2026-10-05）：続けて同じフォルダの medikoto_feed.py があれば呼び、RSS（feed.xml・1日1件・直近10日）を作り直し、
ポータルに RSS の自動検出の1行と「RSS配信」チップ（→ rss.html）を入れ、rss.html を sitemap に載せる。共通ナビ・CSS（v10）は変えない。
v11b（2026-10-07）：続けて同じフォルダの medikoto_backnumber.py があれば呼び、ポータルのバックナンバー表（ヘッドライン・勉強会・職種別5・診療報酬・国の医療DX）を
リポジトリにある日付つきファイルから作り直す（移行元・移行先どちらのアカウントで作った号も抜けないように）。共通ナビ・CSS（v10）は変えない。
v12b（2026-10-17）：共通ナビを新聞型（枠と塗りをやめた色文字・細い罫・現在のページは黒文字＋色の下線）にする CSS（papernav v2）を足す。
  サイバーDX（cyber*.html）は題字の横にナビを置く独自の新聞型があるので足さない。
  あわせてサイバーDX・感染症DXのバックナンバー表（#c-bn／#i-bn）から「変わったこと」の列を外す（「変わったことの記録」と重なるため）。
使い方: python3 tools/fix_sitenav.py . [--check]
"""
import os, re, sys, glob, datetime, json

MARK = 'MediKoto sitenav v13'
MARK_RE = re.compile(r'\n?<style>/\* MediKoto sitenav v\d+ \*/.*?</style>\n?', re.S)

NAV = [
    ('portal',  'ポータル',      'sn-portal', './'),
    ('news',    'ヘッドライン',  'sn-news',   'news.html'),
    ('study',   '今日の勉強会',  'sn-study',  'study.html'),
    ('weekly',  '事例DX',      'sn-study',  'weekly-study.html'),
    ('gov',     '国の医療DX',    'sn-gov',    'gov.html'),
    ('cyber',   'サイバーDX',    'sn-cyb',    'cyber.html'),       # 2026-10-02追加
    ('infection', '感染症DX',    'sn-inf',    'infection.html'),   # 2026-10-02追加
    ('nursing', '看護',          'sn-nurs',   'nursing.html'),
    ('doctors', '医師',          'sn-doc',    'doctors.html'),
    ('pharm',   '薬剤師',        'sn-pharm',  'pharmacists.html'),
    ('connect', '相談支援・連携', 'sn-conn',   'connect.html'),
    ('se',      '病院SE',        'sn-se',     'hospitalit.html'),
    ('nutrition', '栄養',        'sn-nutr',   'nutrition.html'),    # 2026-10-16追加（MediKoto Nutrition）
    ('care', '介護職', 'sn-care', 'care.html'),    # 2026-10-20追加
    ('admin', '医事・事務', 'sn-admin', 'office.html'),    # 2026-10-20追加
    ('rehab', 'リハビリ', 'sn-rehab', 'rehab.html'),    # 2026-10-20追加
    ('tech', '医療技術', 'sn-tech', 'medtech.html'),    # 2026-10-20追加
    ('reim',    '診療報酬',      'sn-reim',   'reimbursement.html'),
    ('global',  '海外DX',        'sn-ovs',    'global.html'),      # 2026-09-26追加（MediKoto Global）
    # 2026-11-25追加：学会・セミナー＝海外DXの右。専用ページは作らず、ポータルの学会・セミナー欄（#events）へ飛ぶ
    # （2026-11-21 利用者の決定・11-24 本番承認。20項目＝PCは10列×2段にちょうど収まるのでCSSは変えない。消さない）
    ('events',  '学会・セミナー', 'sn-portal', './#events'),
]
# claude.ai 側のポータル固定URL。本文に「…#events」（勉強会14題目・ヘッドラインの勉強会一覧）で出てくるので、公開サイトでは ./#events に直す
PORTAL_ARTS = ('https://claude.ai/code/artifact/6718b32b-58e6-477d-9100-2397bd288e9c', 'https://claude.ai/artifact/DjPPZ6hfJm4wndBvh1iqvs')

CSS = """<style>/* __MARK__ */
.sitenav{--sn-portal:#163672;--sn-news:#163672;--sn-study:#C56A15;--sn-nurs:#C25573;--sn-doc:#285F9D;--sn-pharm:#2F8F6B;--sn-conn:#7A5230;--sn-se:#8E7414;--sn-nutr:#D9603A;--sn-care:#176F68;--sn-admin:#765098;--sn-rehab:#4F7A12;--sn-tech:#245F89;--sn-reim:#5B3FA6;--sn-gov:#0FA9BC;--sn-ovs:#4E6E8E;--sn-cyb:#2F3B47;--sn-inf:#B5382D;--sn-bg:#F2F3EF;--sn-line:#D9DDE0;
  display:flex;flex-wrap:wrap;gap:.35rem;border:1px solid var(--sn-line);border-radius:12px;padding:.45rem;margin:.6rem 0 0;font-family:"Zen Kaku Gothic New","BIZ UDPGothic","BIZ UDPゴシック",sans-serif;}
.sitenav a{flex:1 1 auto;text-align:center;font-size:.8rem;font-weight:700;text-decoration:none;border:1px solid var(--sn-line);border-radius:8px;padding:.4rem .5rem;background:var(--sn-bg);color:var(--sn-c);white-space:nowrap;line-height:1.5;}
.sitenav a:hover{border-color:var(--sn-c);}
.sitenav a.cur{background:var(--sn-c);color:#fff;border-color:var(--sn-c);}
.sitenav a:focus-visible{outline:2px solid var(--sn-c);outline-offset:2px;}
.sitenav.top{margin:.6rem 0 1.1rem;}
.sitenav.bottom{margin:2rem 0 0;}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) .sitenav{--sn-portal:#8FB7F4;--sn-news:#8FB7F4;--sn-study:#E89A55;--sn-nurs:#E794B0;--sn-doc:#7FB3F0;--sn-pharm:#5FCB9E;--sn-conn:#D2A27E;--sn-se:#E3C64F;--sn-nutr:#F19B7C;--sn-care:#7CD4BA;--sn-admin:#D2B0F0;--sn-rehab:#A9D46A;--sn-tech:#95C5EC;--sn-reim:#B79DF5;--sn-gov:#6FD8E6;--sn-ovs:#8FB0CC;--sn-cyb:#C5CFD9;--sn-inf:#F2998E;--sn-bg:#18232B;--sn-line:#2E3C46;}
  :root:not([data-theme="light"]) .sitenav a.cur{color:#10181E;}}
:root[data-theme="dark"] .sitenav{--sn-portal:#8FB7F4;--sn-news:#8FB7F4;--sn-study:#E89A55;--sn-nurs:#E794B0;--sn-doc:#7FB3F0;--sn-pharm:#5FCB9E;--sn-conn:#D2A27E;--sn-se:#E3C64F;--sn-nutr:#F19B7C;--sn-care:#7CD4BA;--sn-admin:#D2B0F0;--sn-rehab:#A9D46A;--sn-tech:#95C5EC;--sn-reim:#B79DF5;--sn-gov:#6FD8E6;--sn-ovs:#8FB0CC;--sn-cyb:#C5CFD9;--sn-inf:#F2998E;--sn-bg:#18232B;--sn-line:#2E3C46;}
:root[data-theme="dark"] .sitenav a.cur{color:#10181E;}
@media (min-width:641px){.sitenav a{padding:.4rem .42rem;font-size:.8rem;}}
/* 20項目（2026-11-25 学会・セミナーを追加）：PCは10列×2段、中幅は5列×4段、スマホは3列×7段（全部同じ大きさ。2026-10-20） */
@media (min-width:901px){.sitenav{display:grid;grid-template-columns:repeat(10,1fr);}.sitenav a{flex:none;min-width:0;overflow:hidden;text-overflow:ellipsis;padding:.4rem .3rem;font-size:.78rem;}}
@media (min-width:641px) and (max-width:900px){.sitenav{display:grid;grid-template-columns:repeat(5,1fr);}.sitenav a{flex:none;min-width:0;overflow:hidden;text-overflow:ellipsis;}}
@media (max-width:640px){.sitenav{display:grid;grid-template-columns:repeat(3,1fr);}.sitenav a{font-size:.76rem;padding:.38rem .3rem;flex:none;min-width:0;overflow:hidden;text-overflow:ellipsis;}}
@media (max-width:380px){.sitenav{grid-template-columns:repeat(2,1fr);}}
/* バックナンバー枠の色（HTMLだけ増えてCSSが抜ける事故を防ぐため、ここでも定義する） */
.bnc-gov{background:var(--govbg,#E3F7FA);}
.bnc-gov .sub4{color:var(--gov,#0A8E9C);}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) .bnc-gov{background:#0C262B;}
  :root:not([data-theme="light"]) .bnc-gov .sub4{color:#6FD8E6;}}
:root[data-theme="dark"] .bnc-gov{background:#0C262B;}
:root[data-theme="dark"] .bnc-gov .sub4{color:#6FD8E6;}
.bnc-global{--bk:var(--ovs,#4E6E8E);background:transparent;}
.bnc-global .sub4{color:var(--ovs,#4E6E8E);}
.bnc-nutrition{--bk:var(--nutr,#D9603A);background:transparent;}
.bnc-nutrition .sub4{color:var(--nutr,#D9603A);}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) .bnc-nutrition{--bk:#F19B7C;}
  :root:not([data-theme="light"]) .bnc-nutrition .sub4{color:#F19B7C;}}
:root[data-theme="dark"] .bnc-nutrition{--bk:#F19B7C;}
:root[data-theme="dark"] .bnc-nutrition .sub4{color:#F19B7C;}
.bnc-care{--bk:var(--care,#176F68);background:transparent;}
.bnc-care .sub4{color:var(--care,#176F68);}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) .bnc-care{--bk:#7CD4BA;}
  :root:not([data-theme="light"]) .bnc-care .sub4{color:#7CD4BA;}}
:root[data-theme="dark"] .bnc-care{--bk:#7CD4BA;}
:root[data-theme="dark"] .bnc-care .sub4{color:#7CD4BA;}
.bnc-admin{--bk:var(--admin,#765098);background:transparent;}
.bnc-admin .sub4{color:var(--admin,#765098);}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) .bnc-admin{--bk:#D2B0F0;}
  :root:not([data-theme="light"]) .bnc-admin .sub4{color:#D2B0F0;}}
:root[data-theme="dark"] .bnc-admin{--bk:#D2B0F0;}
:root[data-theme="dark"] .bnc-admin .sub4{color:#D2B0F0;}
.bnc-rehab{--bk:var(--rehab,#4F7A12);background:transparent;}
.bnc-rehab .sub4{color:var(--rehab,#4F7A12);}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) .bnc-rehab{--bk:#A9D46A;}
  :root:not([data-theme="light"]) .bnc-rehab .sub4{color:#A9D46A;}}
:root[data-theme="dark"] .bnc-rehab{--bk:#A9D46A;}
:root[data-theme="dark"] .bnc-rehab .sub4{color:#A9D46A;}
.bnc-tech{--bk:var(--tech,#245F89);background:transparent;}
.bnc-tech .sub4{color:var(--tech,#245F89);}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) .bnc-tech{--bk:#95C5EC;}
  :root:not([data-theme="light"]) .bnc-tech .sub4{color:#95C5EC;}}
:root[data-theme="dark"] .bnc-tech{--bk:#95C5EC;}
:root[data-theme="dark"] .bnc-tech .sub4{color:#95C5EC;}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]) .bnc-global{--bk:#8FB0CC;}
  :root:not([data-theme="light"]) .bnc-global .sub4{color:#8FB0CC;}}
:root[data-theme="dark"] .bnc-global{--bk:#8FB0CC;}
:root[data-theme="dark"] .bnc-global .sub4{color:#8FB0CC;}
/* 疑義解釈まとめ（別ページ）への入口。色変数だけに頼らずリテラルの控えを必ず添える */
.gigi{display:flex;flex-wrap:wrap;align-items:center;gap:.35rem 1rem;margin:1.1rem 0 0;
  text-decoration:none;color:inherit;background:var(--panel,#F2F3EF);
  border:1.5px solid var(--reim,#5B3FA6);border-left:6px solid var(--reim,#5B3FA6);
  border-radius:10px;padding:.8rem 1.1rem;}
.gigi:hover{background:var(--reimbg,#F1EDF9);}
.gigi:focus-visible{outline:2px solid var(--reim,#5B3FA6);outline-offset:2px;}
.gigi-ic{font-size:1.5rem;line-height:1;flex:none;}
.gigi-b{flex:1 1 20rem;min-width:0;}
.gigi-lab{display:block;font-size:.7rem;font-weight:700;letter-spacing:.08em;color:var(--mut,#7C8A94);}
.gigi-t{display:block;font-family:"Zen Kaku Gothic New","BIZ UDPGothic",sans-serif;font-weight:700;
  font-size:1.08rem;line-height:1.5;color:var(--reim,#5B3FA6);margin:.05rem 0 .15rem;}
.gigi-d{display:block;font-size:.82rem;color:var(--sub,#4A5A66);line-height:1.7;}
.gigi-go{flex:none;font-weight:700;font-size:.88rem;color:var(--paper,#FBFAF7);
  background:var(--reim,#5B3FA6);border-radius:999px;padding:.32rem 1.1rem;white-space:nowrap;}
@media (max-width:560px){.gigi-go{width:100%;text-align:center;}}
</style>""".replace('__MARK__', MARK)

PREFIX = [('weekly-study', 'weekly'), ('index', 'portal'), ('news', 'news'), ('study', 'study'), ('nursing', 'nursing'),
          ('doctors', 'doctors'), ('pharmacists', 'pharm'), ('pharm', 'pharm'),
          ('connect', 'connect'), ('hospitalit', 'se'), ('nutrition', 'nutrition'),   # 2026-10-16追加
          ('care', 'care'), ('office', 'admin'), ('rehab', 'rehab'), ('medtech', 'tech'),   # 2026-10-20追加（介護職・医事・事務・リハビリ・医療技術）
          ('reimbursement', 'reim'), ('gov', 'gov'),
          ('global', 'global'),       # 海外DX（MediKoto Global）
          ('cyber', 'cyber'), ('infection', 'infection'),   # 2026-10-02追加
          ('gigikaishaku', 'reim')]   # 疑義解釈まとめは診療報酬の下位ページ扱い

def page_key(path):
    b = os.path.basename(path)
    for pre, key in PREFIX:
        if b == pre + '.html' or b.startswith(pre + '-'):
            return key
    return None            # contact.html・doc-*.html など（どの項目も塗らない）

def nav_html(pos, cur):
    a = []
    for key, label, var, href in NAV:
        c = ' class="cur" aria-current="page"' if key == cur else ''
        a.append('<a href="%s" style="--sn-c:var(--%s)"%s>%s</a>' % (href, var, c, label))
    return '<nav class="sitenav %s" aria-label="MediKotoのページ">%s</nav>' % (pos, ''.join(a))

PAPER_MARK = 'MediKoto papernav v2'
PAPER_RE = re.compile(r'\n?<style>/\* MediKoto papernav v\d+.*?</style>\n?', re.S)
PAPER_CSS = """<style>/* MediKoto papernav v2（2026-10-17：共通ナビを新聞型に。枠と塗りをやめた色文字を細い罫で挟み、現在のページは黒文字＋色の下線。スマホは横に流れる1行で、ポータルの「ページ一覧」ボタンは使わない） */
:root:not(#x) nav.sitenav{display:flex!important;flex-wrap:wrap!important;justify-content:flex-start!important;gap:.15rem 1.1rem!important;
  grid-template-columns:none!important;background:transparent!important;border:0!important;border-radius:0!important;box-shadow:none!important;padding:.45rem 0!important;}
:root:not(#x) nav.sitenav.top{border-top:2px solid var(--ink,#1A242E)!important;border-bottom:1px solid var(--ink,#1A242E)!important;margin:.6rem 0 1.1rem!important;}
:root:not(#x) nav.sitenav.bottom{border-top:1px solid var(--rule,#D9DDE0)!important;margin:2rem 0 0!important;padding:.6rem 0 0!important;}
:root:not(#x) nav.sitenav a,:root:not(#x) nav.sitenav a:not(.cur){flex:none!important;min-width:0;border:0!important;border-radius:0!important;
  background:transparent!important;padding:.15rem 0!important;font-size:.8rem!important;line-height:1.6;color:var(--sn-c)!important;overflow:visible!important;}
:root:not(#x) nav.sitenav.bottom a,:root:not(#x) nav.sitenav.bottom a:not(.cur){font-size:.72rem!important;}
:root:not(#x) nav.sitenav a.cur{color:var(--ink,#1A242E)!important;background:transparent!important;border-bottom:2px solid var(--sn-c)!important;}
nav.sitenav a:hover{text-decoration:underline;}
@media (max-width:640px){:root:not(#x) nav.sitenav.top{flex-wrap:nowrap!important;overflow-x:auto;scrollbar-width:none;
  -webkit-mask-image:linear-gradient(90deg,#000 88%,transparent);mask-image:linear-gradient(90deg,#000 88%,transparent);}
  nav.sitenav.top::-webkit-scrollbar{display:none;}
  :root:not(#x) .mkfold:not(.mkfold-gov){display:none!important;}}
</style>"""


def put_paper(h, path):
    if os.path.basename(path).startswith('cyber'):
        return h                   # サイバーDXは独自の新聞型（題字の横のナビ）
    if PAPER_MARK in h:
        return h
    h = PAPER_RE.sub('\n', h)
    i = h.rfind('</body>')
    if i < 0:
        i = h.rfind('</html>')
    if i >= 0:
        return h[:i] + PAPER_CSS + '\n' + h[i:]
    return h.rstrip() + '\n' + PAPER_CSS + '\n'


def slim_bn(h, path):
    """サイバーDX・感染症DXのバックナンバー表から「変わったこと」の列を外す（日付と「開く」だけにする）。"""
    if os.path.basename(path) not in ('cyber.html', 'infection.html'):
        return h
    m = re.search(r'<section class="men" id="[ci]-bn">.*?</section>', h, re.S)
    if not m or '<th>変わったこと</th>' not in m.group(0):
        return h
    s = m.group(0).replace('<th>変わったこと</th>', '')
    s = re.sub(r'(<tr><td class="d">.*?</td>)<td>.*?</td>(<td><a )', r'\1\2', s, flags=re.S)
    return h[:m.start()] + s + h[m.end():]


def put_css(h):
    if MARK in h:
        return h
    h = MARK_RE.sub('\n', h)       # 古い版（v8以前）の共通CSSは置き換える
    i = h.rfind('</body>')
    if i < 0:
        i = h.rfind('</html>')
    if i >= 0:
        return h[:i] + CSS + '\n' + h[i:]
    return h.rstrip() + '\n' + CSS + '\n'

def put_nav(h, cur, insert_if_missing):
    top, bot = nav_html('top', cur), nav_html('bottom', cur)
    n = len(re.findall(r'<nav class="sitenav (?:top|bottom)"', h))
    if n:
        h = re.sub(r'<nav class="sitenav top"[^>]*>.*?</nav>', lambda m: top, h, flags=re.S)
        h = re.sub(r'<nav class="sitenav bottom"[^>]*>.*?</nav>', lambda m: bot, h, flags=re.S)
        return h, ('ナビ差し替え(%d本)' % n)
    if not insert_if_missing:
        return h, 'ナビ無し・対象外'
    done = []
    m = (re.search(r'<header[^>]*>\s*<a [^>]*>\s*<img src="data:image/png;base64,[^"]+"[^>]*>\s*</a>', h, re.S)
         or re.search(r'<h1 class="logowrap"[^>]*>.*?</h1>', h, re.S)
         or re.search(r'<img src="data:image/png;base64,[^"]+"[^>]*>\s*</a>', h, re.S))
    if m:
        h = h[:m.end()] + '\n' + top + h[m.end():]
        done.append('上')
    i = h.find('<p class="disclaimer">')
    if i < 0:
        m2 = re.search(r'<(?:p|footer|div)[^>]*class="[^"]*\bcredit\b', h)
        i = m2.start() if m2 else -1
    if i >= 0:
        h = h[:i] + bot + '\n' + h[i:]
        done.append('下')
    return h, ('ナビ挿入(%s)' % '＋'.join(done) if done else '!! 挿入位置が見つからない')

GIGI_ART = 'https://claude.ai/code/artifact/9a8233e1-dc26-4415-87d7-3caa667630f5'
DSRC_ART = 'https://claude.ai/artifact/N5QcYaxoRpmkFbHjt4jN7w'
MK_BG = ('<style id="mk-bg">/* MediKoto bg v1（2026-10-20「背景は限りなく白に近いグレーで」→16:53「#F5F9FC にして」→16:57 トップの職種の枠などクリーム地の箱は白→17:00「テーマから深く知る」も同じ白地。17:02「画面は前に戻して。色だけ変更」＝枠線・余白は元のまま、地の色だけ白。17:04「間も白にして」＝入口の間の隙間も白） */'
         '@media (prefers-color-scheme: light){html:not([data-theme="dark"]),html:not([data-theme="dark"]) body{background:#F5F9FC!important}'
         'html:not([data-theme="dark"]) div.mkf-box{background:transparent!important}'
         'html:not([data-theme="dark"]) a.clean-role,html:not([data-theme="dark"]) div.evcard,html:not([data-theme="dark"]) #pastTg,html:not([data-theme="dark"]) #farTg{background:#FFFFFF!important}'
         'html:not([data-theme="dark"]) .clean-theme-entries{background:#FFFFFF!important}html:not([data-theme="dark"]) .clean-theme-entries a{background:#FFFFFF!important}'
         'html:not([data-theme="dark"]) a.clean-role:hover,html:not([data-theme="dark"]) .clean-theme-entries a:hover{background:#EEF3F7!important}}'
         ':root[data-theme="light"],:root[data-theme="light"] body{background:#F5F9FC!important}</style>\n')

GIGI_BAND = ('<a class="gigi" href="%s" rel="noopener">'
             '<span class="gigi-ic" aria-hidden="true">\U0001F4D1</span>'
             '<span class="gigi-b">'
             '<span class="gigi-lab">別ページ／改定内容と疑義解釈を調べる</span>'
             '<span class="gigi-t">令和8年度改定 実務まとめ（個別改定項目＋疑義解釈）</span>'
             '<span class="gigi-d">令和8年度改定で何がどう変わったか%sと、その後に出た疑義解釈を、'
             '同じテーマ分けで1ページに。改定項目を開くと、その項目の問と答えがぶら下がります。</span>'
             '</span><span class="gigi-go">開く →</span></a>')

def gigi_count(root):
    f = os.path.join(root, 'gigikaishaku.html')
    if not os.path.exists(f):
        return ''
    n = len(re.findall(r'"kd":"', open(f, encoding='utf-8').read()))
    return ('（改定項目%d件）' % n) if n else ''

def put_gigi(h, href, note_n=''):
    if 'class="gigi"' in h:
        return h, ''
    m = re.search(r'<nav class="hub"[^>]*>.*?</nav>', h, re.S)
    if not m:
        return h, '!! hubナビが見つからない（入口を入れられない）'
    return h[:m.end()] + '\n' + (GIGI_BAND % (href, note_n)) + h[m.end():], '疑義解釈まとめへの入口を挿入'

# ---- 2026-10-29：枠の混入・裸のCSSの修復（公開タスクが枠を外しそこねても崩れないための保険） ----
# 10/25〜29、作成側のページの先頭に Artifact の外枠（<!doctype…<style>…</style></head><body>）が混入し、
# 共通ナビのCSSがその <style> の中に入った。公開タスクの切り方が日によって違い、10/29 は <style> ごと
# 削られてCSSが本文として表示された。作成側は正本スクリプト版70で直したが、ここでも毎朝修復する。
WRAP_HEAD = re.compile(r'<!doctype html>\s*<html[^>]*>\s*<head>\s*<meta charset=utf8>\s*<meta name=viewport[^>]*>', re.I)
WRAP_CSS = ':root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top'

def repair_wrap(h):
    """<body> の中に残った枠と裸のCSSを直す。戻り値＝(直したHTML, 説明。何もなければ空文字)"""
    i = h.find('<body')
    if i < 0: return h, ''
    j = h.find('>', i) + 1
    head, body = h[:j], h[j:]
    notes = []
    # (a) 本文に混入した枠（2つ目の doctype〜）：その枠の </head><body> まで、無ければタグ列だけを外す
    while True:
        m = WRAP_HEAD.search(body)
        if not m: break
        k = body.find('</head><body>', m.end())
        if 0 <= k - m.end() <= 6000:
            body = body[:m.start()] + body[k + len('</head><body>'):]
        else:
            body = body[:m.start()] + body[m.end():]
        notes.append('本文に混入した枠を除去')
    # (b) 枠のCSSだけが <style> で残っているもの（枠の :root{color-scheme…} で始まる style）は外す
    body, n = re.subn(r'<style>' + re.escape(WRAP_CSS) + r'.*?</style>\s*', '', body, count=1, flags=re.S)
    if n: notes.append('枠のCSSを除去')
    # (c) 裸のCSS：<body> 直後がCSSらしく、次に来るのが <style ではなく </style> のとき <style> を補う
    m = re.match(r'\s*(?=(?:/\*|:root|@media|\.[A-Za-z]|[a-z]+\s*\{))', body)
    if m:
        a = body.find('<style'); b2 = body.find('</style>')
        if b2 >= 0 and (a < 0 or b2 < a):
            x = body[m.end():b2]
            x2 = re.sub(r'^' + re.escape(WRAP_CSS) + r'[^\n]*\n', '', x)   # 枠のCSSが混ざっていれば落とす
            body = body[:m.end()] + '<style>\n' + x2 + body[b2:]
            notes.append('裸のCSSに<style>を補った')
    h2 = head + body
    if h2.count('<style') != h2.count('</style>'):
        notes.append('!! <style>と</style>の数が合わない（%d/%d）' % (h2.count('<style'), h2.count('</style>')))
    return h2, '／'.join(notes)

def fix(path, check=False, gigi_href=GIGI_ART, gigi_n=''):
    src = open(path, encoding='utf-8').read()
    cur = page_key(path)
    h, wnote = repair_wrap(src)   # 2026-10-29：枠の混入・裸のCSSを先に直す
    h = put_css(h)
    # 2026-10-20：奥付の「データソース」は claude.ai の非公開アーティファクトを指したままだと公開サイトで開けない。
    # リポジトリに sources.html があれば、そちらへ付け替える（毎朝の公開でも元に戻らないように）。
    if DSRC_ART in h and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(path)), 'sources.html')):
        h = h.replace(DSRC_ART, 'sources.html')
    # 2026-11-25：ポータルの学会・セミナー欄へのリンク（claude.ai の固定URL＋#events）を、公開サイトのポータルへ付け替える
    for _pa in PORTAL_ARTS:
        h = h.replace(_pa + '#events', './#events')
    # 2026-10-20：背景を「限りなく白に近いグレー」#FAFAFA に（全ページ共通・ライト表示だけ。ダークは各ページのまま。検索欄の白は各ページの指定で残る）
    h = re.sub(r'<style id="mk-bg">.*?</style>\n?', '', h, flags=re.S)
    k = h.rfind('</body>')
    h = (h[:k] + MK_BG + h[k:]) if k >= 0 else (h + '\n' + MK_BG)
    # 2026-10-20：検索バーで「その場で」本文検索する findbar v2（findbar.js）を読み込む。旧 v1 はEnterでトップへ移動していた
    if 'id="mkq"' in h and 'findbar.js' not in h and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(path)), 'findbar.js')):
        k = h.rfind('</body>')
        tag = '<script src="findbar.js" defer></script>\n'
        h = (h[:k] + tag + h[k:]) if k >= 0 else (h + '\n' + tag)
    h = put_paper(h, path)
    h = slim_bn(h, path)
    h, note = put_nav(h, cur, insert_if_missing=(cur is not None))
    if os.path.basename(path) == 'reimbursement.html':
        h, n2 = put_gigi(h, gigi_href, gigi_n)
        if n2:
            note = (note + '／' + n2) if note else n2
    if wnote:
        note = (wnote + '／' + note) if note else wnote
        if wnote.startswith('!!') or '!!' in wnote: note = '!! ' + note.lstrip('! ')
    changed = (h != src)
    if changed and not check:
        open(path, 'w', encoding='utf-8').write(h)
    return changed, note

# ---- 事例DX：日付つき保存版とポータルのバックナンバー表（2026-09-18追加） ----
BASE = 'https://yuai-oda-info.github.io/dxdaily/'
WD = '月火水木金土日'

def set_canon(h, url):
    h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, h)
    return re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, h)

def jirei(root):
    w = os.path.join(root, 'weekly-study.html')
    if not os.path.exists(w):
        return '!! 事例DX: weekly-study.html が無い'
    today = (datetime.datetime.utcnow() + datetime.timedelta(hours=9)).date().isoformat()
    dn = 'weekly-study-%s.html' % today
    h = set_canon(open(w, encoding='utf-8').read(), BASE + dn)
    for f in (w, os.path.join(root, dn)):
        open(f, 'w', encoding='utf-8').write(h)
    rows = []
    for f in sorted(glob.glob(os.path.join(root, 'weekly-study-2*.html')), reverse=True):
        ds = os.path.basename(f)[13:23]
        if ds == today:
            continue
        d = datetime.date.fromisoformat(ds)
        names = [re.sub(r'（[^）]*）', '', x).strip() for x in
                 re.findall(r'<b>事例</b>\s*(.*?)\s*／', open(f, encoding='utf-8').read())]
        rows.append('<tr><td class="d">%d年%d月%d日（%s）</td><td>%s</td><td><a href="%s" rel="noopener">開く</a></td></tr>'
                    % (d.year, d.month, d.day, WD[d.weekday()], '／'.join(names) or '事例DX', os.path.basename(f)))
    n = len(rows)
    if not rows:
        rows = ['<tr class="bn-empty"><td colspan="3">バックナンバーは明日から1日1行ずつ増えます。</td></tr>']
    blk = ('<div class="bnc bnc-jirei"><style>.bnc-jirei{--bk:var(--study,#C56A15);background:transparent;}.bnc-jirei .sub4{color:var(--study,#C56A15);}</style>\n<details class="bnfold"><summary><h4 class="sub4">事例DXのバックナンバー</h4></summary>\n'
           '<div id="bn-jirei"><div class="tablewrap"><table>\n<thead><tr><th>日付</th><th>取り上げた事例（医師／薬剤師／相談支援・連携／病院SE／栄養／診療報酬／海外DX）</th><th>リンク</th></tr></thead>\n<tbody>\n'
           + '\n'.join(rows) + '\n</tbody>\n</table></div></div>\n</details></div>')
    p = os.path.join(root, 'index.html')
    if not os.path.exists(p):
        return '!! 事例DX: index.html が無い'
    x = re.sub(r'\n?<div class="bnc bnc-jirei">.*?</details></div>', '', open(p, encoding='utf-8').read(), flags=re.S)
    m = re.search(r'<div class="bnc bnc-study">.*?</details></div>', x, re.S)
    if not m:
        return '!! 事例DX: ポータルに勉強会のバックナンバー枠が無い'
    x = x[:m.end()] + '\n' + blk + x[m.end():]
    open(p, 'w', encoding='utf-8').write(x)
    return 'OK: 事例DXの保存版 %s を作成・ポータルのバックナンバー %d行' % (dn, n)

# ---- 海外DX（MediKoto Global）：ポータルのバックナンバー表と archive-data（2026-09-26追加） ----
def global_theme_of(path, ds):
    """海外DXページの search-lite（[日付, 日付表記, k, テーマ] の配列）から、その日の k=global のテーマを取る。"""
    h = open(path, encoding='utf-8').read()
    m = re.search(r'id="search-lite"[^>]*>(.*?)</script>', h, re.S)
    if m:
        try:
            for row in json.loads(m.group(1)):
                if isinstance(row, list) and len(row) >= 4 and row[0] == ds and row[2] == 'global':
                    return row[3]
        except Exception:
            pass
    m = re.search(r'<title>MediKoto Global｜(.*?)</title>', h)
    return m.group(1) if m else '海外DX'

def global_bn(root):
    p = os.path.join(root, 'index.html')
    if not os.path.exists(p):
        return '!! 海外DX: index.html が無い'
    today = (datetime.datetime.utcnow() + datetime.timedelta(hours=9)).date().isoformat()
    files = sorted(glob.glob(os.path.join(root, 'global-2*.html')), reverse=True)
    if not files and not os.path.exists(os.path.join(root, 'global.html')):
        return '海外DX: まだ global-*.html が無い（表は作らない）'
    # 固定入口 global.html が無ければ最新号を写す
    g = os.path.join(root, 'global.html')
    if files and not os.path.exists(g):
        open(g, 'w', encoding='utf-8').write(open(files[0], encoding='utf-8').read())
    rows = []
    for f in files:
        ds = os.path.basename(f)[7:17]
        if ds == today:
            continue                     # 実行日の号は載せない（ポータルと同じ規則）
        d = datetime.date.fromisoformat(ds)
        rows.append('<tr><td class="d">%d年%d月%d日（%s）</td><td>%s</td><td><a href="%s" rel="noopener">開く</a></td></tr>'
                    % (d.year, d.month, d.day, WD[d.weekday()], global_theme_of(f, ds), os.path.basename(f)))
    n = len(rows)
    if not rows:
        rows = ['<tr class="bn-empty"><td colspan="3">初号を発行したばかりのため、過去の号はまだありません。翌日から前日の号がここに並びます。</td></tr>']
    blk = ('<div class="bnc bnc-global"><style>.bnc-global{--bk:var(--ovs,#4E6E8E);background:transparent;}.bnc-global .sub4{color:var(--ovs,#4E6E8E);}</style>\n'
           '<details class="bnfold"><summary><h4 class="sub4">MediKoto Global（海外DX）のバックナンバー</h4></summary>\n'
           '<p style="font-size:.78rem;color:var(--mut);margin:.1rem 0 .4rem">各ページに載った海外の医療・介護DXを1枚に集めた面。毎日更新。最新号は共通ナビの「海外DX」からどうぞ。</p>\n'
           '<div id="bn-global"><div class="tablewrap"><table>\n<thead><tr><th>日付</th><th>テーマ</th><th>リンク</th></tr></thead>\n<tbody>\n'
           + '\n'.join(rows) + '\n</tbody>\n</table></div></div>\n</details></div>')
    x = open(p, encoding='utf-8').read()
    x = re.sub(r'\n*<div class="bnc bnc-global">.*?</details></div>\n*', '', x, flags=re.S)  # v10：前後の空行ごと外す
    m = re.search(r'<div class="bnc bnc-reim">.*?</details></div>', x, re.S)
    if not m:
        return '!! 海外DX: ポータルに診療報酬のバックナンバー枠が無い'
    x = x[:m.end()] + '\n\n' + blk + '\n\n' + x[m.end():].lstrip('\n')
    # archive-data の global_url が claude.ai のままなら、その日付の保存版へ
    a0 = x.find('id="archive-data">')
    if a0 > 0:
        a0 += len('id="archive-data">'); a1 = x.find('</script>', a0)
        try:
            A = json.loads(x[a0:a1])
            ents = [A.get('latest')] + list(A.get('archive', []))
            for e in ents:
                if not isinstance(e, dict):
                    continue
                u = e.get('global_url', '')
                if 'claude.ai' in u and e.get('date'):
                    cand = 'global-%s.html' % e['date']
                    if os.path.exists(os.path.join(root, cand)):
                        e['global_url'] = cand
            x = x[:a0] + json.dumps(A, ensure_ascii=False) + x[a1:]
        except Exception as ex:
            print('!! 海外DX: archive-data を読めない', ex)
    open(p, 'w', encoding='utf-8').write(x)
    return 'OK: 海外DX：ポータルのバックナンバー %d行（global-*.html %d本）' % (n, len(files))

def main():
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    check = '--check' in sys.argv
    jr = jirei(root) if not check else ''   # 先に保存版を作り、下の一括処理の対象に含める
    gb = global_bn(root) if not check else ''  # 海外DXのバックナンバー表（ポータル）
    th = []                                       # サイバーDX・感染症DX・データソース（2026-10-02追加）
    if not check:
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import medikoto_themes
            th = medikoto_themes.run(root)
        except Exception as ex:
            th = ['!! テーマ: %s（ナビの処理は続ける）' % ex]
        # RSS配信（2026-10-05追加）。事例DXの保存版を作った後に動かし、その日のページへのリンクに含める
        try:
            import medikoto_feed
            th += medikoto_feed.run(root)
        except Exception as ex:
            th.append('!! RSS: %s（ナビの処理は続ける）' % ex)
        # バックナンバー表（2026-10-07追加）。どのアカウントで作った号も、リポジトリにある日付つきファイルから表を作り直す
        try:
            import medikoto_backnumber
            th += medikoto_backnumber.run(root)
        except Exception as ex:
            th.append('!! バックナンバー: %s（ナビの処理は続ける）' % ex)
        # ポータルの推進方針・予算概算要求の2行（2026-10-13追加）。推進方針を上に（色は2行で別）
        try:
            import medikoto_header_rows
            th += medikoto_header_rows.run(os.path.join(root, 'index.html'))
        except Exception as ex:
            th.append('!! 推進方針・予算の行: %s（ナビの処理は続ける）' % ex)
        # 政策・予算の基本資料の面（2026-12-28追加）。作成側で面が作り直されて古い内容に戻っても、控え（tools/yosan_face.html）で元に戻す
        try:
            import medikoto_yosan_keep
            th += medikoto_yosan_keep.run(root)
        except Exception as ex:
            th.append('!! 政策・予算の基本資料: %s（ナビの処理は続ける）' % ex)
        # 奥付の編集者紹介（2026-12-30追加）。作成側で消えても、控え（tools/editor_note.html）で元に戻す
        try:
            import medikoto_editor_keep
            th += medikoto_editor_keep.run(root)
        except Exception as ex:
            th.append('!! 編集者紹介: %s（ナビの処理は続ける）' % ex)
        # 本文検索データの分離（2026-10-16追加）：index.html の search-data を search-data.json に合流させ、ページ側は直近分だけ残す
        try:
            import medikoto_searchdata
            th += medikoto_searchdata.run(root)
        except Exception as ex:
            th.append('!! 検索データ: %s（ナビの処理は続ける）' % ex)
        # ポータルの日付判定・締切表の重複統合・検証（2026-10-16追加）
        try:
            import medikoto_portal_check
            th += medikoto_portal_check.run(root)
        except Exception as ex:
            th.append('!! ポータル検証: %s（ナビの処理は続ける）' % ex)
        # ヘッダーの並び（2026-10-19追加）：ロゴを「医療・介護の現場のためのデジタル新聞」の左へ、その行を共通ナビの上へ。
        # アーティファクトのHTMLで上書きされても毎朝ここでそろえる
        try:
            import medikoto_logo_row
            th += medikoto_logo_row.run(root)
        except Exception as ex:
            th.append('!! ヘッダーの並び: %s（ナビの処理は続ける）' % ex)
        # ヘッドラインの図解（2026-11-11追加）：「数字で見る」の数字が重ならないようにし、出典名を出典URLへのリンクにする。
        # 正本のHTMLで上書きされても毎朝ここでそろえる
        try:
            import medikoto_v6fig
            th += medikoto_v6fig.run(root)
        except Exception as ex:
            th.append('!! 図解: %s（ナビの処理は続ける）' % ex)
    files = sorted(f for f in glob.glob(os.path.join(root, '*.html')))
    gigi_href = 'gigikaishaku.html' if os.path.exists(os.path.join(root, 'gigikaishaku.html')) else GIGI_ART
    gigi_n = gigi_count(root)
    nchg = 0
    for f in files:
        changed, note = fix(f, check, gigi_href, gigi_n)
        if changed:
            nchg += 1
            print('%-34s %s' % (os.path.basename(f), note))
        if note.startswith('!!'):
            print('%-34s %s' % (os.path.basename(f), note))
    print('---- %d / %d ファイルを%s' % (nchg, len(files), '要修正として検出' if check else '更新'))
    bad = []
    for f in files:
        h = open(f, encoding='utf-8').read()
        for m in re.finditer(r'<nav class="sitenav[^"]*"[^>]*>.*?</nav>', h, re.S):
            hrefs = re.findall(r'<a href="([^"]*)"', m.group(0))
            if len(hrefs) != len(NAV) or any(re.search(r'-\d{4}-\d{2}-\d{2}\.html$', u) or 'claude.ai' in u for u in hrefs):
                bad.append(os.path.basename(f))
                break
    if bad:
        print('!! ナビが正しくないファイル:', ', '.join(sorted(set(bad))))
        return 1
    print('OK: 全ファイルの共通ナビは%d項目・日付なしリンク' % len(NAV))
    for t in th:
        print(t)
    if jr:
        print(jr)
    if gb:
        print(gb)
        if gb.startswith('!!'):
            return 1
    r = os.path.join(root, 'reimbursement.html')
    if os.path.exists(r):
        ok = 'class="gigi"' in open(r, encoding='utf-8').read()
        print(('OK: 診療報酬ページに疑義解釈まとめへの入口あり（' + gigi_href + gigi_n + '）') if ok
              else '!! 診療報酬ページに疑義解釈まとめへの入口が無い')
        if not ok:
            return 1
    return 0

if __name__ == '__main__':
    sys.exit(main())
