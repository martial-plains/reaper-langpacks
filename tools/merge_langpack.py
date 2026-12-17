#!/usr/bin/env python3
"""Merge an existing REAPER language pack into a newer English template.

Keeps every translation you already have, adds new strings from the template
as untranslated (';HASH=English') lines, and drops strings that no longer exist.

Usage:
  python3 merge_langpack.py NEW_TEMPLATE.ReaperLangPack Icelandic.ReaperLangPack \
          [-o Icelandic-merged.ReaperLangPack] [--old-template OLD_TEMPLATE]

--old-template (optional): the template your pack was made from (for the pack I
sent you, the REAPER 5.01 one). With it, strings whose ID changed but whose
English text is unchanged keep their translation.
"""
import argparse, re, sys

ENTRY = re.compile(r'^(;\^|;)?([0-9A-Fa-f]{16})=(.*)$')
SECTION = re.compile(r'^\[(.+)\]\s*$')


def read_lines(path):
    """Read a pack/template; UTF-8 (BOM ok) with per-line cp1252 fallback."""
    out = []
    for i, b in enumerate(open(path, 'rb').read().split(b'\n')):
        if i == 0 and b.startswith(b'\xef\xbb\xbf'):
            b = b[3:]
        try:
            s = b.decode('utf-8')
        except UnicodeDecodeError:
            s = b.decode('cp1252')
        out.append(s.rstrip('\r'))
    if out and out[-1] == '':
        out.pop()
    return out


def parse(lines):
    """Return (header_lines, entries) where entries maps (section, id) -> (prefix, text)."""
    header, entries, order = [], {}, []
    sec = ''   # entries before the first [section] belong to the unnamed top section
    for l in lines:
        m = SECTION.match(l)
        if m:
            sec = m.group(1)
            continue
        m = ENTRY.match(l)
        if m:
            entries[(sec, m.group(2).upper(), m.group(1) == ';^')] = (m.group(1) or '', m.group(3))
    return header, entries


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('template')
    ap.add_argument('pack')
    ap.add_argument('-o', '--output')
    ap.add_argument('--old-template')
    a = ap.parse_args()

    tpl_lines = read_lines(a.template)
    pack_lines = read_lines(a.pack)
    _, pack = parse(pack_lines)
    def head_len(lines):
        n = 0
        while n < len(lines) and not SECTION.match(lines[n]) and not ENTRY.match(lines[n]):
            n += 1
        return n
    pack_header = pack_lines[:head_len(pack_lines)]

    # English text -> translation, from the old template, for changed IDs
    by_english = {}
    if a.old_template:
        _, old = parse(read_lines(a.old_template))
        for k, (pfx, eng) in old.items():
            p = pack.get(k)
            if p and p[0] == '':
                by_english.setdefault(eng, p[1])

    out = []
    # header: keep the pack's own header (#NAME, #AUTHOR, ...) and the template's
    # explanatory comment lines.
    tpl_head = tpl_lines[:head_len(tpl_lines)]
    own = [l for l in pack_header if l.startswith('#')]
    notes = [l for l in tpl_head if not l.startswith('#')]
    out.extend(own or [l for l in tpl_head if l.startswith('#')])
    out.extend(notes)

    sec = ''
    n_kept = n_new = n_carried = 0
    for l in tpl_lines[len(tpl_head):]:
        m = SECTION.match(l)
        if m:
            sec = m.group(1)
            out.append(l)
            continue
        m = ENTRY.match(l)
        if not m:
            out.append(l)
            continue
        pfx, hid, eng = m.group(1) or '', m.group(2).upper(), m.group(3)
        p = pack.get((sec, hid, pfx == ';^'))
        if pfx == ';^':
            # optional override: keep the pack's own override if it has one
            if p and p[0] == '':
                out.append(f'{hid}={p[1]}')
                n_kept += 1
            else:
                out.append(l)
            continue
        if p and p[0] == '':
            out.append(f'{hid}={p[1]}')
            n_kept += 1
        elif eng in by_english:
            out.append(f'{hid}={by_english[eng]}')
            n_carried += 1
        else:
            out.append(f';{hid}={eng}')
            n_new += 1

    text = '\n'.join(out) + '\n'
    if a.output:
        with open(a.output, 'w', encoding='utf-8-sig', newline='') as f:
            f.write(text)
    else:
        sys.stdout.buffer.write(('﻿' + text).encode('utf-8'))
    print(f'kept {n_kept} translations, carried over {n_carried} by English text, '
          f'{n_new} strings still untranslated', file=sys.stderr)


if __name__ == '__main__':
    main()
