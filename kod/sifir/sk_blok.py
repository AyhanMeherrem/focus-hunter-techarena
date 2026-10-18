"""SK (sağ kurtarma) ortak kod blokları: çözüm dosyalarına metin olarak gömülür.

SK_FEAT: tarama durduğu anda (refine öncesi) tetik özellikleri. Hiç okuma yapmaz, durum değiştirmez.
"""

SK_FEAT = r'''

# ---------------- SK (sağ kurtarma): durma anı özellikleri ----------------
def _sk_feats(s):
    """Tarama durduğu anda (refine öncesi) 47 özellik. Okuma yapmaz, durum değiştirmez."""
    import math
    fw = s.forward
    if len(fw) < 9 or s.best_value < 0:
        return None
    index, value = fw[-1]
    b = s.best_index; bv = s.best_value
    n = s.length
    fl = s.floor_level(); h = max(bv - fl, 1.0); sig = _sigma(fw) or 1.0
    try:
        pf = s.pfeat(index, value)
        pt = s.pfit(index)
    except Exception:
        return None
    f = pf + pt + [index / n, (n - 1 - index) / n]
    z1 = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, gbm_z1(f)))))
    right = [v for x, v in fw if x > b + 10]
    rmax = (max(right) - fl) / h if right else 0.0
    tail = [v for _, v in fw[-6:]]
    tslope = (tail[-1] - tail[0]) / h
    tlvl = (value - fl) / h
    left = [v for x, v in fw if x < b - 20]
    lmax = (max(left) - fl) / h if left else 0.0
    mn = s.minimum if s.minimum is not None else fl
    return f + [z1,
                1.0 if getattr(s, "_gu", None) is not None else 0.0,
                1.0 if getattr(s, "_z1b", None) is not None else 0.0,
                1.0 if getattr(s, "_z1c_done", False) else 0.0,
                1.0 if getattr(s, "_dl_best", None) is not None else 0.0,
                n / 1000.0, b / n, (index - b) / 100.0, (b + 196 - index) / 100.0,
                s.queries / 100.0, len(fw) / 50.0, len(s.fills) / 50.0,
                min(h / sig, 200.0) / 50.0, math.log1p(max(bv - fl, 0) / max(fl, 1)), (bv - mn) / max(fl, 1),
                rmax, lmax, tslope, tlvl]
'''

SK_STOP = r'''

def _sk_stop(s):
    """Durma anı referansları: tepe bölgesinin sol ucu (en yüksek okumadan sola bitişik, yarı yükseklik ya da 3σ bandındaki okumaların en solu; en fazla 80),
    en yüksek okuma ve gürültü ölçeği. Sınırlı uzatma bu sol uçtan ölçülür: taban doğruysa hedef bu uçtan
    solda olamaz, bu yüzden aşım < 200 kalır."""
    fw = s.forward
    sig = _sigma(fw) or 1.0
    bv = max(s.samples.values())
    fl = s.floor_level(); h = max(bv - fl, 1.0)
    pts = sorted(s.samples.items())
    b = max(s.samples, key=lambda x: s.samples[x])
    k = next(i for i, (x, _) in enumerate(pts) if x == b)
    while k > 0 and pts[k - 1][1] >= min(bv - 3.0 * sig, fl + 0.5 * h) and b - pts[k - 1][0] <= 80:
        k -= 1
    # örnekler arasında kalmış dar bir tepe en iyi bölgenin bir adım solunda olabilir: 2·max_step pay
    left = max(0, min(pts[k][0], s.best_index) - 2 * s.max_step)
    return left, bv, max(3.0 * sig, 0.03 * h)
'''

def sk_hucre_kodu(hucre_json):
    """Parmak izi hücresi: n (8 bölme), z1 (8), pt3 (5). Kenarlar eğitim tohumlarındaki başarılı vakaların
    çeyreklik/oktil sınırları (sk_hucre.json). bisect_right = numpy searchsorted(side='right')."""
    import json
    h = json.load(open(hucre_json))
    return (f"\n_SK_HUCRE = {json.dumps([[h[k]['j'], h[k]['kenar']] for k in ('n', 'z1', 'pt3')])}\n" + r'''

def _sk_hucre(x):
    """(n bölmesi 0-7, z1 bölmesi 0-7, pt3 bölmesi 0-4)"""
    import bisect
    return tuple(bisect.bisect_right(kenar, x[j]) for j, kenar in _SK_HUCRE)
''')


FEAT_NAMES = (["pf%d" % i for i in range(16)] + ["pt%d" % i for i in range(10)] + ["idx_n", "kalan_n"] +
              ["z1", "gu", "z1b", "z1c_done", "dl", "n", "b_n", "idx_b", "erisim", "Q", "len_fw", "len_fill",
               "h_sig", "kontrast", "bv_min", "rmax", "lmax", "tslope", "tlvl"])
