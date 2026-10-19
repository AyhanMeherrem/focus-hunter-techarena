import pickle, statistics as st, collections as C, sys
res = pickle.load(open(sys.argv[1], "rb"))
z = [r for r in res if len(r) > 3]
def tip(t, x):
    if x["O"] >= 200: return "H3"
    if x["R0"] < t - 3: return "H1"
    return "H2"
def genislik(arr, t):
    base = st.median(arr); h = arr[t] - base
    if h <= 0: return 0
    thr = base + 0.5 * h
    l = t
    while l > 0 and arr[l - 1] >= thr: l -= 1
    r = t
    while r < len(arr) - 1 and arr[r + 1] >= thr: r += 1
    return r - l + 1
def ikinci(arr, t):
    # hedefin ±30 dışındaki en yüksek değer / hedef (taban çıkarılmış)
    base = st.median(arr)
    o = max(v for i, v in enumerate(arr) if abs(i - t) > 30)
    return (o - base) / max(1e-9, arr[t] - base)
satir = []
for fam, t, _, x in z:
    arr = x["arr"]; yol = set(x["yol"])
    satir.append(dict(fam=fam, lib=fam[0], t=t, tip=tip(t, x), kor=not x["kurt"], kurt=x["kurt"],
                      gen=genislik(arr, t), okundu=t in yol, yakin=any(abs(i - t) <= 3 for i in yol),
                      ikinci=ikinci(arr, t), P=x["P"], Q=x["Q"], O=x["O"]))
kor = [s for s in satir if s["kor"]]
print(f"v82 sıfır, hedef<=166: {len(satir)}   elenen 6 sondanın hiçbirinin kurtaramadığı (kör): {len(kor)}")
print("tip (hepsi):", dict(C.Counter(s["tip"] for s in satir)), "  tip (kör):", dict(C.Counter(s["tip"] for s in kor)))
print("kör kütüphane:", dict(C.Counter(s["lib"] for s in kor)))
print("kör aile (ilk 12):", C.Counter(s["fam"] for s in kor).most_common(12))
for ad, grup in (("kör", kor), ("kurtarılan", [s for s in satir if not s["kor"]])):
    if not grup: continue
    g = sorted(s["gen"] for s in grup)
    print(f"{ad}: yarı-yükseklik genişliği medyan {st.median(g)}  p25 {g[len(g)//4]}  p75 {g[3*len(g)//4]}  <=3: {sum(x<=3 for x in g)}/{len(g)}"
          f" | hedef okundu {sum(s['okundu'] for s in grup)}  ±3 okundu {sum(s['yakin'] for s in grup)}"
          f" | ikinci tepe/hedef medyan {st.median(s['ikinci'] for s in grup):.2f}"
          f" | park-hedef medyan {st.median(s['P']-s['t'] for s in grup)}  Q medyan {st.median(s['Q'] for s in grup)}")
print("kör, tip x (hedef ±3 okundu mu):", dict(C.Counter((s["tip"], s["yakin"]) for s in kor)))
print("kör, genişlik<=3 olanların tipi:", dict(C.Counter(s["tip"] for s in kor if s["gen"] <= 3)))
print()
z2 = {id(r): r for r in z}
for (fam, t, _, x), s in zip(z, satir):
    if not s["kor"]: continue
    arr = x["arr"]; yol = x["yol"]
    base = st.median(arr)
    okunan_max_i = max(set(yol), key=lambda i: arr[i])
    # tepe 1 bölgesinde (hedef ±30) okunan en iyi / hedef
    yakin_ok = [arr[i] for i in set(yol) if abs(i - t) <= 30]
    oran1 = (max(yakin_ok) - base) / (arr[t] - base) if yakin_ok else 0
    oranP = (arr[x["P"]] - base) / (arr[t] - base)
    print(f"{fam:16s} n={x['n']:4d} t={t:3d} tip={s['tip']} gen={s['gen']:3d} park={x['P']:4d} R0={x['R0']:4d} Q={x['Q']} | tepe1'de okunan en iyi/hedef={oran1:.2f}  park değeri/hedef={oranP:.2f}  okunan en yüksek konum={okunan_max_i}")
