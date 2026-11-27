# Focus Hunter — TechArena France 2026 (Optical)

The team's shared working repository. Everything here was written so that anyone joining the project can pick up where we left off without rebuilding context from scratch. The detailed experiment log is `docs/analiz_gunlugu.md`, version notes are in `docs/surumler/`, and all platform scores are in `docs/platform_skorlari.md`.

**Current best:** `cozumler/solution_v67_dusukdolgu.py`, public **2373.4** (Ayhan line, built on v58a). The best of the team line is `cozumler/solution_v58a_tepesonrasi60.py`, public 2321.3.

There are two solution lines:
- **Team line (Murat):** v51a → v58a. Most of the sections below describe this line.
- **Ayhan line (agent):** v61 → v62 → v67 on top of v58a. Details: `docs/surumler/README_v61_v62_v67.md`. The training scripts for LSX and Z1C are under `kod/ajan/`.

**Warning, number clash:** the Ayhan line's v54–v58 files (e.g. `solution_v54_final_birlesik.py`, `solution_v58_F2b_agresif.py`) differ from the team line's files with the same numbers. Always refer to a version by its full file name.

---

## 1. Problem

- The motor starts at 0. `RunMotor(i)` reads the focus value at position `i`. Array length ≤ 1000, read limit 199, 10 s per case, Python stdlib only.
- **Score:** `3000 − 200·d − Q − D − 30·R − O`
  - d: distance of the final position from the target
  - Q: number of reads
  - D: total distance travelled
  - R: number of direction changes
  - O: overshoot beyond the target
- **A case scores zero if:** d > 3, O ≥ 200, R ≥ 7 or Q ≥ 200.
- The final evaluation uses a hidden (private) dataset. The public set has about 100 cases: a case rescued from zero, or dropped to zero, is worth ≈ ±20–25 points.

## 2. Calibration learned from the platform (the most important section)

1. **Efficiency changes that flip no cases:** the platform difference is ≈ **0.45 × E**. E is the mean score difference over cases where both sides succeed, across the 8 libraries.
   - Four independent measurements: v53a 0.46, v56a 0.44, v56b 0.45, v57a/b within the predicted range.
   - Prediction formula: **Δplatform ≈ 0.45·E_all + 25·(net cases rescued on public)**.
2. **Post-stop window cost** (extending the scan) transfers to the platform at ~0.8×. v55a/v55b taught us this with −12 / −40.
3. **Rescues on public are discrete and largely exhausted.**
   - Z2 (overshoot): 2 cases rescued (v50a, v51a).
   - Z1 (early stop): 1 case (v54s2, model band 0.5).
   - Widening the Z1 band to 0.3–0.5 gave 0 rescues on public and only added cost.
4. **Rescuing multi-peak families is worth ≈ 0 on public.** The losses in these families also rarely show up on public.
5. **Gains seen on the o/r libraries (synthetic) do not transfer to the platform** (v53b meta-gate −2). In the acceptance criterion, t + h (and p, s, g) matter. h (`lib8`) is the platform-signature library.
   - **Conflicting finding (Ayhan line, v61–v67):** LSX's +44 public gain showed up locally almost entirely in **r** (`lib2`); on the real-texture libraries it was ≈ 0. So the public set resembles r, at least with respect to weak / low-contrast peaks. r should be added to the acceptance criterion as well.
7. **Loosening the gate for rescues is net negative on public.** Even with a local loss/rescue ratio of 1:2, the losses are real on the platform while the rescues mostly do not appear: v64 (Z2 0.4) −80.7, v68 (LSX 0.65/0.45) −27.9. **Rule:** do not submit if there is even a single new single-peak loss on r or the real-texture libraries.
6. **Step-policy changes without retraining are a disaster.** All gates were trained with the current step distribution. See the v57 probes and `pipe58`.

## 3. Architecture (v58a)

A rule engine plus layered learned gates. All gates are converted into platform-weighted GBMs and pure-Python trees (`gbmexport.export`).

| Layer | Function / model | Role |
|---|---|---|
| Rule engine | `scan`, `next_step`, `horizon` | Step choice from noise / floor / slope; stopping rules (horizon, decline, single peak, the 184 envelope) |
| L1–L4 perception | `_hook0`: `gbm_score`, `gbm_score2`, `gbm_stop`, `gbm_adv`, `gbm_astop` | Veto stack, early stop, advantage gate, A-stop |
| Learned fill | `fill46` (external v46a) + `fgate` veto (`gbm_fill`, 0.65) | Reading intermediate points during the climb |
| Refinement | `ppgate` + consecutive P (`gbm_ptgt`, 0.0007), `gbm_rgate` (R1 right-only) | Pruning unnecessary refinement reads |
| Z2 deadline | `dgate` (`gbm_dl`, 0.8) | "Turn back now" once 185+ away from the best |
| Z1 rescue | `z1gate` (`gbm_z1`): > 0.9 gives a 150 window; in the 0.5–0.9 band a limited window (≤ 100, ≤ best+185, once per best) | At the stopping moment: "is the real peak ahead?" |
| Perception chain | `perc` (12 numbers) | Heteroskedasticity, template residual in σ units, CUSUM, slope t-statistic, second-peak prominence |
| Early-stop expert | `esgate` (`gbm_es`, 0.7) | Relaxed astop (> 0.5, dominance ≥ 0.8) + counterfactual veto |
| Post-peak stop expert | `sgate` (`gbm_sx`, 0.6) | At every post-peak step: "stop now, is it better than the policy?" |

**Layers the Ayhan line added to v58a (v67):**

| Layer | Function / model | Role | Contribution by ablation (r / real, per case) |
|---|---|---|---|
| LSX: weak-peak stop expert | `lgate` (`gbm_lsx`, 300 trees): only 0.05 ≤ log-dominance < 0.4; threshold 0.7, 0.5 when 100+ away from the peak | "Stop now" on weak peaks the other experts do not look at | **−36.6** / −0.2 (the one big contributor) |
| Z1C: zero rescue | `gbm_z1c` > 0.9 inside `z1gate`, only at the first stopping moment, 150 window | "The real peak is ahead" | −0.4 / −2.8 (0 losses, 18 rescues) |
| Z2 threshold | `dgate` 0.8 → **0.6** | Prevent zeros from 200+ overshoot | −4.1 / +0.1 |
| Low-contrast fill | `fill46` contrast threshold 0.3 → **0.05** | Don't leave the left of the peak empty, avoid a second turn | −4.3 / −0.3 |
| Refinement settings | P 0.0007 → 0.0008, dominance margin 0.01·h → 0.005·h | Fewer refinement reads | −1.0 / −1.4 |
| Early-stop expert | `esgate` 0.7 → 0.6 | | +1.2 / −0.0 (disputed) |

A negative number means the score drops when the component is removed, i.e. the component is useful. Measurement: removing components from v67 one at a time, 6 new seeds, 21,420 cases.

**Gate training method (all new gates):**
1. Record the decision points under the current policy.
2. Replay each event with the counter-decision, which gives an exact label A = score(alternative) − score(policy).
3. Train a platform-weighted GBM: efficiency ×1, case loss ×5…8, rescue ×0.3, t/h ×2.
4. Choose the threshold from loss/rescue counts on fresh seeds.
5. Leave-one-library-out (LOLO) check.

The chain `escollect.py` → `estrain.py` → `gen56.py` can be used as a template.

## 4. Version history (important steps)

| Version | Content | Public |
|---|---|---|
| v43a / v44 | Team baseline | 2244.0 |
| v45–v47a | F-gate (fill skipping), P-gate (refinement pruning) | 2249.8 → 2255.7 |
| v49a | Consecutive P | 2256.7 |
| v50a | Z2 end-point rescue | 2277.2 |
| v51a | Z2 threshold 0.8 + Z1 window | 2298.3 |
| v53a | External learned fill (fill46) + our veto | 2301.5 |
| v54s2 | Z1 model band 0.5–0.9, limited window | 2313.1 |
| v56b | Perception chain + early-stop expert (0.7) | 2317.8 |
| v57b | Post-peak stop expert (0.7) | 2320.9 |
| v58a | Same, threshold 0.6 | 2321.3 |
| v58_F2b_agresif (Ayhan) | S2 + early-stop TA 0.6, dominance ≥ 1.2 + refinement settings | 2322 |
| v61_lsx09 (Ayhan) | v58a + LSX + refinement settings | 2365.0 |
| v62_lsxc_dl06 (Ayhan) | LSX thresholds 0.7/0.5 + Z2 0.6 | 2370.7 |
| **v67_dusukdolgu (Ayhan)** | + Z1C + es 0.6 + low-contrast fill | **2373.4** |

## 5. Closed levers (do not try again)

- Fixed threshold / parameter tuning: refinement radius, P 0.0008, margin 0.005. Each one loses cases in a different regime (hetero, G, H_broad80).
- A teammate's F-P protections (dominance margin, P off at σ/h ≥ 0.08): neutral or negative on our stack. The refinement zeros they target are 3 out of 648 for us.
- Lowering the Z1 band to 0.4 / 0.3 (v55a −11.9, v55b −39.6).
- Lowering the Z2 threshold to 0.7, or a DAgger Z2 model (v52a ±0, v52b −24).
- Fill meta-gate (v53b −2).
- Step changes without retraining (initial step, max step in a meaningless region, 3× max on flat ground).
- Post-peak stop with a threshold < 0.6: loss risk rises, gain ≤ +0.5.
- Z2 threshold 0.4 (v64: **−80.7**): on late-peak cases the scan turns back without seeing the real peak. The right value for Z2 is 0.6.
- Lowering the LSX thresholds to 0.65/0.45 (v68: **−27.9**): on one weak-peak case it stops at the bump before the real peak.
- A separately trained Z1 window, Z1W (v56_z1w_09: 2293): it missed the only Z1 rescue case on public.
- Enlarging the approach step, cutting the fill budget, shortening the horizon, P > 0.0008, retraining LSX with DAgger: all negative locally.

## 6. Open levers and work in progress

| # | Lever | Status | Expectation (public) |
|---|---|---|---|
| 1 | Reads on the approach to the peak (~45 per case: climb 11, floor 9, fill 7, start 7) | `kod/pipe58.py`: step change + retraining the es/sx experts, running in the background | +5…+7 |
| 2 | Far-peak rescue (P_drift / P_dark in p: target 160–460 ahead, single peak) | `kod/farcollect.py` → `gen59.py`: an "is the best a background trace?" gate, unlimited window | +25 per case if public has such cases |
| 3 | Retrain the old gates with the current policy (P, R1, Z2, F veto, the v45–v51 era) | Collectors in `kod/` (`rdump`, `genrp`, `genseq`, `fcollect`, `dlcollect3`, `z1collect`) | +1.5…+3 |
| 4 | Reversals (R ≈ 1.4) | Together with #3 (R1 gate) | +1…+3 |
| 5 | A DAgger round for the stop experts | `escollect` / `sxcollect` with the new policy | +0.5…+1 |

**For the final:** the difference between threshold 0.6 (v58a) and 0.7 (v57b) in post-peak stopping is 0.4 on public. On private, the risk of losing a case is slightly higher at 0.6; choose in the last week by looking at loss counts on a few fresh seeds.

## 7. Running

All tools sit flat in `kod/`; run them from that folder. The solution files run standalone (stdlib).

```bash
cd kod
# Paired evaluation: 8 libraries, seed 4401, 40 cases per family
LIBS=orxtpsgh python3 eval42.py 4401 40 ../cozumler/solution_v57b_tepesonrasi70.py ../cozumler/solution_v58a_tepesonrasi60.py
# Technical check (violations, time, memory, edge cases)
python3 techcheck.py ../cozumler/solution_v58a_tepesonrasi60.py
# Example gate pipeline: early-stop expert
python3 escollect.py 4001 40 es4001.npz      # counterfactual data
python3 estrain.py es4001.npz,... es4007.npz # proxy + threshold table
```

**`eval42` output, per library:**
- `fark` (difference): mean score difference
- `E` / `Es`: efficiency, over all cases and over single-peak cases
- `kayıp` / `kazanç` (loss / gain): number of cases dropped to zero and rescued from zero
- `kal2`: the teammate's calibrator

Libraries:

| Code | File | Content |
|---|---|---|
| o | `lib` | Synthetic |
| r | `lib2` | Synthetic |
| x | `lib7` | Synthetic |
| t | `lib3` | Real texture |
| p | `lib4` | Real texture |
| s | `lib5` | Real texture |
| g | `lib6` | Real texture, multi-peak |
| h | `lib8` | Platform signature: far / wide peaks |

## 8. Folders

| Path | Content |
|---|---|
| `cozumler/` | Team line (v51a, v53a, v54s2, v56b, v57b, v58a), baselines (v43a, v44, v45) and the Ayhan line (v46–v48, v53a_takim–v68, v73–v77). Scores: `docs/platform_skorlari.md` |
| `kod/` | Evaluation, libraries, collectors, trainers, source generators (`genNN.py`), background pipelines |
| `modeller/` | Latest expert models (`gbm_es2_L5w2.py`, `gbm_sx_L5.py`) |
| `docs/analiz_gunlugu.md` | Dated log of all experiments |
| `docs/surumler/` | Version READMEs (v45–v57; Ayhan line: v58_F2b, v61, v62/v64, v61–v67 with ablations) |
| `docs/ajan/` | Summary of the Ayhan (agent) line, experiment log, candidate READMEs, their results, and old documents (v2–v44) |
| `kod/ajan/` | Tools of the Ayhan line: LSX, Z1C, Z1b, SX2 training, evaluation, calibrator (archive; paths need fixing, see the README inside) |
| `docs/platform_skorlari.md` | Public score of every submitted file |

Training data (`*.npz`) is not in the repo because it is large; regenerate it with the collectors.

**Working rules:**
- Add every new platform score to `docs/platform_skorlari.md`.
- Write new experiments, with dates, into `docs/analiz_gunlugu.md`.
- Acceptance criterion: consistent t+h gain on ≥ 2 fresh seeds and no single-peak loss.
