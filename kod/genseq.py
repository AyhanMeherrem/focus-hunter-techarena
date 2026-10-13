"""Sequential P-gate: re-evaluate each planned refine point just before reading it, with all reads so far."""
BASE = "solution_v47a_rafinebudama_s07.py"
def source(TAU2=0.0007):
    s = open(BASE).read()
    i = s.index("    def ppgate(self, selected):"); j = s.index("\n    def ", i + 10)
    old = s[i:j]
    # factor out per-point probability
    new = old.replace("    def ppgate(self, selected):", "    def pscore_all(self, cands):").replace(
        "            z = gbm_ptgt(f)\n", "            z = gbm_ptgt(f)\n            out[x] = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))\n            continue\n").replace(
        "        keep = set()\n", "        keep = set(); out = {}\n").replace("        for x in selected:", "        for x in cands:").replace("        return keep", "        return out")
    s = s[:j] + "\n" + new + s[j:]
    seq = f'''if self.pscore_all([position]).get(position, 1.0) < {TAU2}:
                        continue
                    '''
    a = "                for position in sorted(selected, reverse=True):\n                    self.measure(position)"
    b = "        for position in sorted(selected, reverse=True):\n            self.measure(position)"
    assert s.count(a) == 1 and s.count(b) == 1
    s = s.replace(a, "                for position in sorted(selected, reverse=True):\n                    " + seq + "self.measure(position)")
    seq2 = f"if self.pscore_all([position]).get(position, 1.0) < {TAU2}:\n                continue\n            "
    s = s.replace(b, "        for position in sorted(selected, reverse=True):\n            " + seq2 + "self.measure(position)")
    return s
if __name__ == "__main__":
    for t in (0.0007, 0.0015, 0.003):
        open(f"cand49_seq{int(t*10000)}.py", "w").write(source(t))
    print(open("cand49_seq7.py").read().count("pscore_all("))
