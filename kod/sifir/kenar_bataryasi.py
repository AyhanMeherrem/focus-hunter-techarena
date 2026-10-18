"""Kenar durumu bataryası (2026-10-16): bir çözümü, problem metninin izin verdiği ama yerel kütüphanelerin üretmediği eğrilerde dener.

  python kod/sifir/kenar_bataryasi.py COZUM.py [ADET=60] [kategori1,kategori2,...]

Hedef problem metnindeki kuralla hesaplanır (en yüksek değerlerden ortaya en yakını)."""
import sys, os, random, math, collections, json
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, R + "/kod")
os.environ["FH_CASE15"] = R + "/datasets/starter_kit_data/usecase/case15.txt"
import fhx
from multiprocessing import Pool

def hedef(a):  # problem metni: en yüksek değerlerden ortaya en yakını
    n = len(a); mx = max(a)
    return min((i for i, v in enumerate(a) if v == mx), key=lambda i: (abs(2 * i - (n - 1)), i))

def taban(r, n, t, w, H=20000, B=6000, gur=0.01):
    return [max(0, int(B + H * math.exp(-0.5 * ((i - t) / w) ** 2) * (1 + r.gauss(0, gur)) + r.gauss(0, B * gur))) for i in range(n)]

def gen(kat, r):
    n = r.randint(400, 1000)
    t = r.randint(int(0.1 * n), int(0.9 * n)); w = r.choice([8, 15, 30, 60])
    a = taban(r, n, t, w)
    if kat == "kontrol":
        pass
    elif kat in ("esit_iki_tepe_sagda_ortaya_yakin", "esit_iki_tepe_solda_ortaya_yakin"):
        mid = (n - 1) / 2
        # birinci tepe: ortadan uzak; ikinci: ortaya daha yakın, eşit değer
        if kat.endswith("sagda_ortaya_yakin"):
            t1 = r.randint(int(0.1 * n), int(0.3 * n)); t2 = r.randint(int(0.45 * n), int(0.55 * n))
        else:
            t1 = r.randint(int(0.7 * n), int(0.9 * n)); t2 = r.randint(int(0.45 * n), int(0.55 * n))
        a = [max(x, y) for x, y in zip(taban(r, n, t1, w), taban(r, n, t2, w))]
        M = max(a) + 50; a[t1] = M; a[t2] = M
    elif kat.startswith("doyma_platosu"):
        # tepe doyuyor: üst kısım kesilir → geniş düz tepe; hedef platonun ortaya en yakın noktası
        cap = int(6000 + 20000 * r.uniform(0.6, 0.9))
        a = [min(v, cap) for v in a]
    elif kat == "tepe_dizinin_basinda":
        a = taban(r, n, r.randint(0, 3), w)
    elif kat == "tepe_dizinin_sonunda":
        a = taban(r, n, n - 1 - r.randint(0, 3), w)
    elif kat == "dar_sivri_ani_tepe":
        # hareketli nesne: odaktan bağımsız tek örneklik sıçrama, asıl tepeden yüksek
        s = r.randint(0, n - 1); a[s] = max(a) + r.randint(500, 5000)
    elif kat == "3_genis_sivri_tepe":
        s = r.randint(1, n - 2); M = max(a) + r.randint(500, 5000); a[s - 1] = M - 100; a[s] = M; a[s + 1] = M - 100
    elif kat == "karanlik_bolge_sifirlar":
        z0 = r.randint(0, n // 3); z1 = z0 + r.randint(20, n // 3)
        for i in range(z0, min(n, z1)):
            if abs(i - t) > 3 * w: a[i] = 0
    elif kat == "basta_sifirlar":
        k = r.randint(5, 80)
        for i in range(k):
            if abs(i - t) > 3 * w: a[i] = 0
    elif kat == "basamak_dogrudan_doyma":
        # monoton artıp doyan eğri: hedef platonun ortaya en yakın (çoğunlukla sol) ucu
        s = r.randint(int(0.2 * n), int(0.8 * n)); cap = 26000
        a = [min(cap, int(6000 + 20000 / (1 + math.exp(-(i - s) / max(3, w / 4))) * (1 + r.gauss(0, 0.002)))) for i in range(n)]
    elif kat == "karanlik_bolge_dusuk_ama_sifir_degil":
        z0 = r.randint(0, n // 3); z1 = z0 + r.randint(20, n // 3)
        for i in range(z0, min(n, z1)):
            if abs(i - t) > 3 * w: a[i] = max(1, int(r.gauss(120, 30)))
    elif kat == "basta_dusuk_degerler":
        k = r.randint(5, 80)
        for i in range(k):
            if abs(i - t) > 3 * w: a[i] = max(1, int(r.gauss(120, 30)))
    elif kat == "basta_tek_sifir":
        if abs(0 - t) > 3 * w: a[0] = 0
    elif kat == "arka_plan_seviye_kaymasi":
        s = r.randint(int(0.2 * n), int(0.8 * n)); f = r.choice([0.5, 1.6])
        a = [int(v * (f if i >= s else 1)) if abs(i - t) > 3 * w else v for i, v in enumerate(a)]
    elif kat == "egimli_arka_plan_tepe_hala_max":
        g = r.uniform(0.3, 0.8) * 20000 / n
        a = [int(v + g * i) for i, v in enumerate(a)]
        if hedef(a) not in range(t - 3 * w, t + 3 * w + 1): return gen(kat, r)
    elif kat == "neredeyse_esit_iki_tepe_sagdaki_1_yuksek":
        t1 = r.randint(int(0.1 * n), int(0.4 * n)); t2 = r.randint(int(0.6 * n), int(0.9 * n))
        a = [max(x, y) for x, y in zip(taban(r, n, t1, w), taban(r, n, t2, w))]
        M = max(a) + 50; a[t1] = M; a[t2] = M + 1
    elif kat == "cok_kucuk_degerler":
        a = [max(0, int(round(v / 5000))) for v in a]
    elif kat == "cok_buyuk_degerler":
        a = [v * 100000 for v in a]
    elif kat == "n400":
        n = 400; t = r.randint(40, 360); a = taban(r, n, t, w)
    elif kat == "n1000":
        n = 1000; t = r.randint(100, 900); a = taban(r, n, t, w)
    return a

KAT = ["kontrol", "karanlik_bolge_dusuk_ama_sifir_degil", "basta_dusuk_degerler", "basta_tek_sifir", "arka_plan_seviye_kaymasi",
       "egimli_arka_plan_tepe_hala_max", "neredeyse_esit_iki_tepe_sagdaki_1_yuksek", "esit_iki_tepe_sagda_ortaya_yakin", "esit_iki_tepe_solda_ortaya_yakin", "doyma_platosu",
       "basamak_dogrudan_doyma", "tepe_dizinin_basinda", "tepe_dizinin_sonunda", "dar_sivri_ani_tepe", "3_genis_sivri_tepe",
       "karanlik_bolge_sifirlar", "basta_sifirlar", "cok_kucuk_degerler", "cok_buyuk_degerler", "n400", "n1000"]
M = None
def init(p):
    global M; M = fhx.load(p)
def job(arg):
    kat, seed = arg; r = random.Random(f"{kat}:{seed}")
    a = gen(kat, r); t = hedef(a)
    sc, path = fhx.run(M, a, ) if False else fhx.run(M, a)
    sc = fhx.score(path, a, t) if sc[5] != 999 else sc
    mx = max(a); nmax = sum(1 for v in a if v == mx)
    return kat, sc, path[-1] if path else None, t, len(a), nmax
if __name__ == "__main__":
    sol = sys.argv[1]; K = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    with Pool(4, initializer=init, initargs=(sol,)) as p:
        res = p.map(job, [(k, s) for k in (sys.argv[3].split(",") if len(sys.argv) > 3 else KAT) for s in range(K)], chunksize=4)
    by = collections.defaultdict(list)
    for kat, sc, P, t, n, nm in res: by[kat].append((sc, P, t, nm))
    print(f"{'kategori':<36} {'sıfır':>6} {'çökme':>6} {'ort. puan':>9}  sıfırların tipi")
    for k in (sys.argv[3].split(",") if len(sys.argv) > 3 else KAT):
        L = by[k]; z = [x for x in L if x[0][0] == 0]; c = sum(1 for x in L if x[0][5] == 999)
        tip = collections.Counter(("çökme" if x[0][5] == 999 else "Q≥200" if x[0][1] >= 200 else "R≥7" if x[0][3] >= 7 else "aşım≥200" if x[0][4] >= 200 else f"d>3") for x in z)
        ok = [x[0][0] for x in L if x[0][0] > 0]
        print(f"{k:<36} {len(z):>3}/{len(L):<3} {c:>5} {sum(ok)/max(1,len(ok)):>9.0f}  {dict(tip)}")
