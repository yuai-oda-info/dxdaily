#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ポータル（index.html）の「政策・予算の基本資料」の面を、毎朝の公開で古い内容に戻さないための保険（2026-12-28追加）。

経緯：この面は 2026-12-26（令和9年度予算案の閣議決定）と 2026-12-28（医療団体の要望・概算要求の前とあと）に
公開サイトの index.html を直接直した。作成側の正本スクリプトには古い内容が残っているため、面が作り直されると
古い内容に戻るおそれがある。そこで、面の中身を tools/yosan_face.html に控えておき、毎朝ここで照合する。

しくみ：面の先頭（<!-- mk-yosan:start --> の直後）に版の印 <!-- mk-yosan-rev:YYYYMMDD.N --> を置く。
  ・index.html に面が無い            → 控えを「紙面をすべて見る」(section#all) の直前に差し込む
  ・index.html の版が控えより古い／印が無い → 控えで置き換える（古い内容に戻ったとみなす）
  ・index.html の版が控えより新しい      → 控えを index.html の内容で更新する（直した人が版を上げた場合）
  ・版が同じ                   → 何もしない
面を直すときは、版の印の数字を必ず上げる（上げないと、この道具は直した内容を「同じ版」とみなして控えを更新しない。
作成側で面を作り直した結果、印が消えた場合は控えに戻る）。何度実行しても同じ結果になる。

単独でも実行できる： python3 tools/medikoto_yosan_keep.py .
"""
import os, re, sys

S, E = '<!-- mk-yosan:start -->', '<!-- mk-yosan:end -->'
REV = re.compile(r'<!-- mk-yosan-rev:(\d{8})\.(\d+) -->')
ANCHOR = re.compile(r'<section[^>]*\bid="all"[^>]*>')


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
    keep = os.path.join(here, 'yosan_face.html')
    idx = os.path.join(root, 'index.html')
    if not os.path.exists(idx):
        return msgs
    h = open(idx, encoding='utf-8').read()
    blk, a, b = _block(h)
    saved = open(keep, encoding='utf-8').read() if os.path.exists(keep) else ''
    sblk = _block(saved)[0]
    if not sblk:                                   # 控えがまだ無い：いまの面を控える
        if blk and _rev(blk) > (0, 0):
            open(keep, 'w', encoding='utf-8').write(blk + '\n')
            msgs.append('政策・予算の基本資料：いまの面を控えに保存（版 %d.%d）' % _rev(blk))
        return msgs
    if blk is None:                                # 面が無い：控えを差し込む
        m = ANCHOR.search(h)
        if not m:
            return ['!! 政策・予算の基本資料：面が無く、差し込み先（section#all）も見つからない']
        h = h[:m.start()] + sblk + '\n' + h[m.start():]
        open(idx, 'w', encoding='utf-8').write(h)
        return ['政策・予算の基本資料：面が無かったので控え（版 %d.%d）を差し込んだ' % _rev(sblk)]
    ri, rs = _rev(blk), _rev(sblk)
    if ri < rs:                                    # 古い内容に戻っている：控えで置き換える
        h = h[:a] + sblk + h[b:]
        open(idx, 'w', encoding='utf-8').write(h)
        msgs.append('政策・予算の基本資料：古い内容（版 %d.%d）に戻っていたので控え（版 %d.%d）で置き換えた' % (ri + rs))
    elif ri > rs:                                  # 新しく直された：控えを更新
        open(keep, 'w', encoding='utf-8').write(blk + '\n')
        msgs.append('政策・予算の基本資料：新しい版 %d.%d を控えに保存（前の控えは %d.%d）' % (ri + rs))
    return msgs


if __name__ == '__main__':
    for m in run(sys.argv[1] if len(sys.argv) > 1 else '.') or ['変更なし']:
        print(m)
