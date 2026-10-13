import sys, json
from ev import evaluate
D = dict(DROPF=0.7, DROPP=0.5, DROPMODE=2, DROPMIN=1)
G = dict(MEDK=0.6, MEDKU=0.1, MEDMODE=2, MEDREG=0.5)
C21 = dict(G, **D, MEDW=6, MEDSHAPE=10, MEDSHAPEF=0.8)
X3 = dict(C21, TEXZL=9, TEXRT=2.3, TEXDIST=45, MEDKU=0.3, MEDW=5, LHMIN=90, LHMAX=112, NEARTOP=3, FILLGAIN=0.06, MEDSHAPEL=0.3, HZL=4, HRT=1.8)
X4 = dict(X3, DEAD=200, DEADTOL=0.1)
X5 = dict(X4, EBX=1.6, EBPOS=100, EBSIG=8)
def run(changes, label, base=C21, seeds=(971, 972), refpath="solution_v21_sampiyon.py", ref="v21"):
    named = {k: dict(base, **v) for k, v in changes.items()}
    return evaluate(named, seeds=seeds, label=label, ref=ref, refpath=refpath)
if __name__ == "__main__":
    which = sys.argv[1]
    if which == "A":
        ch = {"shL.3": dict(MEDSHAPEL=0.3), "shL.6": dict(MEDSHAPEL=0.6), "ku.2": dict(MEDKU=0.2), "ku.3": dict(MEDKU=0.3),
              "k.5": dict(MEDK=0.5), "k.7": dict(MEDK=0.7), "w5": dict(MEDW=5), "w8": dict(MEDW=8),
              "rho.75": dict(RHO=0.75), "rho.85": dict(RHO=0.85), "lh70": dict(LHMIN=70, LHMAX=96), "lh90": dict(LHMIN=90, LHMAX=112),
              "env170": dict(ENV=170), "env196": dict(ENV=196), "decl.1": dict(DECL=0.1), "decl.15": dict(DECL=0.15),
              "fq.03": dict(FLOORQ=0.03), "fq.1": dict(FLOORQ=0.1)}
    else:
        ch = {"fmk5": dict(FLOORMK=5), "fmk8": dict(FLOORMK=8), "nz14": dict(NEARZONE=14), "nz28": dict(NEARZONE=28),
              "hw48": dict(HWADD=48), "hw80": dict(HWADD=80), "nt1": dict(NEARTOP=1), "nt3": dict(NEARTOP=3),
              "fc30": dict(FILLCAP=30), "fc55": dict(FILLCAP=55), "fg.08": dict(FILLGAIN=0.08), "fg.16": dict(FILLGAIN=0.16),
              "fcon.9": dict(FILLCONC=0.9), "ps3": dict(PRUNESIG=3), "ps6": dict(PRUNESIG=6), "sig3": dict(SIGNIF=3), "sig5": dict(SIGNIF=5),
              "fx2": dict(FLOOREXCL=2), "fx4": dict(FLOOREXCL=4)}
    run(ch, "s22" + which)
