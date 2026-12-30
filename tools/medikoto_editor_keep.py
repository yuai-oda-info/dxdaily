#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ポータル（index.html）の奥付にある「編集者紹介」を、毎朝の公開で消さないための保険（2026-12-30追加）。

編集者紹介（<!-- mk-editor:start -->〜<!-- mk-editor:end -->）は、奥付の「編集方針」の下・共通ナビの上に置く
折りたたみ（見出し「編集者紹介」＋小さな似顔絵。開くと名前と経歴）。中身の控えは tools/editor_note.html。

しくみ（政策・予算の基本資料の medikoto_yosan_keep.py と同じ）：先頭に版の印 <!-- mk-editor-rev:YYYYMMDD.N --> を置く。
  ・index.html に編集者紹介が無い          → 控えを奥付の共通ナビ（nav.sitenav.bottom）の直前に差し込む
  ・index.html の版が控えより古い／印が無い → 控えで置き換える
  ・index.html の版が控えより新しい        → 控えを index.html の内容で更新する（直した人が版を上げた場合）
  ・版が同じ                               → 何もしない
編集者紹介を直すときは、版の印の数字を必ず上げる。何度実行しても同じ結果になる。

単独でも実行できる： python3 tools/medikoto_editor_keep.py .
"""
import os, re, sys

S, E = '<!-- mk-editor:start -->', '<!-- mk-editor:end -->'
REV = re.compile(r'<!-- mk-editor-rev:(\d{8})\.(\d+) -->')
ANCHOR = re.compile(r'<nav class="sitenav bottom"')


def _block(h):
    a, b = h.find(S), h.find(E)
    if a < 0 or b < 0 or b < a:
        return None, -1, -1
    return h[a:b + len(E)], a, b + len(E)


def _rev(block):
    m = REV.search(block or '')
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


def run(root='.'):
    msgs = []
    here = os.path.dirname(os.path.abspath(__file__))
    keep = os.path.join(here, 'editor_note.html')
    idx = os.path.join(root, 'index.html')
    if not os.path.exists(idx):
        return msgs
    h = open(idx, encoding='utf-8').read()
    blk, a, b = _block(h)
    saved = open(keep, encoding='utf-8').read() if os.path.exists(keep) else ''
    sblk = _block(saved)[0]
    if not sblk:                                   # 控えがまだ無い：いまの内容を控える
        if blk and _rev(blk) > (0, 0):
            open(keep, 'w', encoding='utf-8').write(blk + '\n')
            msgs.append('編集者紹介：いまの内容を控えに保存（版 %d.%d）' % _rev(blk))
        return msgs
    if blk is None:                                # 無い：控えを差し込む
        o = h.find('id="okuzuke"')
        m = ANCHOR.search(h, o if o >= 0 else 0)
        if o < 0 or not m:
            return ['!! 編集者紹介：無く、差し込み先（奥付の共通ナビ）も見つからない']
        h = h[:m.start()] + sblk + '\n' + h[m.start():]
        open(idx, 'w', encoding='utf-8').write(h)
        return ['編集者紹介：無かったので控え（版 %d.%d）を差し込んだ' % _rev(sblk)]
    ri, rs = _rev(blk), _rev(sblk)
    if ri < rs:                                    # 古い内容に戻っている：控えで置き換える
        h = h[:a] + sblk + h[b:]
        open(idx, 'w', encoding='utf-8').write(h)
        msgs.append('編集者紹介：古い内容（版 %d.%d）に戻っていたので控え（版 %d.%d）で置き換えた' % (ri + rs))
    elif ri > rs:                                  # 新しく直された：控えを更新
        open(keep, 'w', encoding='utf-8').write(blk + '\n')
        msgs.append('編集者紹介：新しい版 %d.%d を控えに保存（前の控えは %d.%d）' % (ri + rs))
    return msgs


if __name__ == '__main__':
    for m in run(sys.argv[1] if len(sys.argv) > 1 else '.') or ['変更なし']:
        print(m)
