"""python var.py BASE OUTNAME 'eski' 'yeni' ['eski2' 'yeni2' ...]  -> ../varyantlar/OUTNAME.py (her eski metin en az 1 kez bulunmalı)"""
import sys
base, out, pairs = sys.argv[1], sys.argv[2], sys.argv[3:]
s = open(base, encoding='utf-8').read()
for a, b in zip(pairs[::2], pairs[1::2]):
    a = a.replace('\n', '\n'); b = b.replace('\n', '\n')
    assert a in s, a[:80]
    s = s.replace(a, b)
open(f'../varyantlar/{out}.py', 'w', encoding='utf-8', newline='\n').write(s)
