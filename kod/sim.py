import random, math, types, sys, collections

SRC = open("solution_v2_3.py").read()

def make_variant(name, guard=None, radius_mult=None):
    src = SRC
    if guard is not None:
        old = "            step = self.next_step(slope, variation, meaningful)\n"
        new = (f"            if contrast and distance >= {guard}:\n                return\n" + old)
        assert old in src; src = src.replace(old, new)
    if radius_mult is not None:
        old = "radius = 2*self.base_step if"
        assert old in src; src = src.replace(old, f"radius = {radius_mult}*self.base_step if")
    m = types.ModuleType(name); exec(compile(src, name, "exec"), m.__dict__); return m

def target_of(arr):
    n = len(arr); mx = max(arr)
    return min((i for i, v in enumerate(arr) if v == mx), key=lambda i: (abs(2*i-(n-1)), i))

def judge(arr, mod):
    n = len(arr); t = target_of(arr); path = []
    def run(i):
        path.append(i); return arr[i]
    mod.RunMotor = run
    try:
        mod.find_peak(n)
    except Exception as e:
        return dict(score=0, cause="error", O=0, Q=len(path))
    xs = [0] + path; Q = len(path)
    D = sum(abs(xs[k]-xs[k-1]) for k in range(1, len(xs)))
    R = 0; last = 0
    for k in range(1, len(xs)):
        s = (xs[k] > xs[k-1]) - (xs[k] < xs[k-1])
        if s:
            if last and s != last: R += 1
            last = s
    O = max(xs) - t; d = abs(xs[-1] - t)
    cause = None
    if O >= 200: cause = "O>=200"
    elif d > 3: cause = "d>3"
    elif Q >= 200 or R >= 7: cause = "Q/R"
    sc = 0 if cause else max(0, {0:3000,1:2800,2:2600,3:2400}[d] - Q - D - 30*R - O)
    return dict(score=sc, cause=cause, O=O, Q=Q, D=D, d=d)

def curve(rng, snr, two=False):
    n = rng.randint(400, 1000)
    p = rng.uniform(0.1, 0.85) * n; w = rng.uniform(15, 70)
    A = 1000.0; base = 200.0; sigma = A / snr
    arr = []
    p2 = rng.uniform(0.1, 0.9)*n; a2 = rng.uniform(0.6, 1.1)*A; w2 = rng.uniform(15, 70)
    for x in range(n):
        f = base + A*math.exp(-0.5*((x-p)/w)**2)
        if two: f += a2*math.exp(-0.5*((x-p2)/w2)**2)
        arr.append(max(0, int(round(f + rng.gauss(0, sigma)))))
    return arr

if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    variants = {
        "v2.3": make_variant("v23"),
        "guard184": make_variant("g184", guard=184),
        "guard150": make_variant("g150", guard=150),
        "radius x4": make_variant("r4", radius_mult=4),
        "guard150+r4": make_variant("g150r4", guard=150, radius_mult=4),
    }
    for two in (False, True):
        for snr in (100, 30, 15, 8, 4):
            rng = random.Random(1000*snr + two)
            arrs = [curve(rng, snr, two) for _ in range(N)]
            line = f"{'2-tepe' if two else '1-tepe'} SNR={snr:>3}:"
            for name, mod in variants.items():
                res = [judge(a, mod) for a in arrs]
                mean = sum(r["score"] for r in res)/N
                c = collections.Counter(r["cause"] for r in res if r["cause"])
                line += f" | {name}: {mean:7.1f} sıfır%={100*sum(c.values())/N:4.1f} (O:{c['O>=200']},d:{c['d>3']},err:{c['error']+c['Q/R']})"
            print(line, flush=True)
