"""Fig. 5.4 inset: ZnPc carbon sites of the StoBe transition-potential runs, overlaid on panel b.

C1 alpha (pyrrole, bound to N), C2 bridgehead benzo carbon, C3 inner benzo CH (C4, outer benzo CH, unlabeled).
Resonance A is dominated by C2, B by C3, D by C1. The inset is drawn to an exact size and merged as
vectors onto fig5-04_znpc-tdm-depth_base.pdf, giving fig5-04_znpc-tdm-depth.pdf.
Usage: python fig5_04_inset.py figures/dissertation   (needs rdkit and pypdf)
"""
import sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from rdkit import Chem
from rdkit.Chem import AllChem
from pypdf import PdfReader, PdfWriter, Transformation

FIGDIR = sys.argv[1] if len(sys.argv) > 1 else "."
W_PT, H_PT, X_PT, YTOP_PT = 57.0, 92.0, 326.5, 46.0  # inset box (upper left of panel b) on the 753 x 447 pt base page
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 6})
RED, BLACK, GREY, LGREY = "#C0392B", "#1A1A1A", "#7F7F7F", "#C8C8C8"

mh = Chem.AddHs(Chem.MolFromSmiles("c1ccc2c(c1)c1nc3nc(nc4[nH]c(nc5nc(nc2[nH]1)c1ccccc51)c1ccccc41)c1ccccc31"))
AllChem.EmbedMolecule(mh, randomSeed=7); AllChem.MMFFOptimizeMolecule(mh, maxIters=5000)
m = Chem.RemoveHs(mh)
P = np.array([list(m.GetConformer().GetAtomPosition(i)) for i in range(m.GetNumAtoms())])
P -= P.mean(0); _, _, vt = np.linalg.svd(P); xy = P @ vt[:2].T
rings = [set(r) for r in m.GetRingInfo().AtomRings()]
five = [r for r in rings if len(r) == 5]
inner_N = [i for i in range(m.GetNumAtoms()) if m.GetAtomWithIdx(i).GetSymbol() == "N" and any(i in r for r in five)]
xy -= xy[inner_N].mean(0)
n0 = inner_N[0]; a = np.arctan2(xy[n0, 1], xy[n0, 0])
b = np.pi / 2 - a
xy = xy @ np.array([[np.cos(b), -np.sin(b)], [np.sin(b), np.cos(b)]]).T     # isoindole of n0 pointing up
def kind(i):
    at = m.GetAtomWithIdx(i)
    if at.GetSymbol() != "C": return None
    if sum(n.GetSymbol() == "N" for n in at.GetNeighbors()) == 2: return "C1"
    if any(i in r for r in five): return "C2"
    return "C3" if any(n.GetIdx() in set().union(*five) for n in at.GetNeighbors()) else "C4"
r5 = next(r for r in five if n0 in r); unit = r5 | next(r for r in rings if len(r) == 6 and len(r & r5) == 2)
sel = {k: max((i for i in unit if kind(i) == k), key=lambda i: xy[i, 0]) for k in ("C1", "C2", "C3")}

# zoom on one arm: the isoindole of n0, its two meso N, Zn, and stubs to the rest of the ring
meso = {n.GetIdx() for i in unit if kind(i) == "C1" for n in m.GetAtomWithIdx(i).GetNeighbors()
        if n.GetSymbol() == "N" and n.GetIdx() != n0}
frag = unit | {n0} | meso
fig = plt.figure(figsize=(W_PT / 72, H_PT / 72))
ax = fig.add_axes([0, 0, 1, 1]); fig.patch.set_alpha(0)
from matplotlib.patches import Rectangle
ax.add_patch(Rectangle((0, 0), 1, 1, transform=ax.transAxes, color="white", zorder=0))
for b in m.GetBonds():
    i, j = b.GetBeginAtomIdx(), b.GetEndAtomIdx()
    if i in frag and j in frag:
        ax.plot(*xy[[i, j]].T, color=LGREY, lw=1.8, zorder=1, solid_capstyle="round")
    elif i in frag or j in frag:  # stub toward the neighboring arm
        a_, b_ = (i, j) if i in frag else (j, i)
        ax.plot(*np.array([xy[a_], xy[a_] + 0.45 * (xy[b_] - xy[a_])]).T, color=LGREY, lw=1.3, zorder=1)
ax.plot([0, xy[n0, 0]], [0, xy[n0, 1]], color=LGREY, lw=0.8, ls=(0, (2, 1.5)), zorder=1)
for i in frag:
    if m.GetAtomWithIdx(i).GetSymbol() == "N":
        ax.scatter(*xy[i], s=30, color="white", edgecolor=GREY, lw=0.8, zorder=3)
ax.scatter(0, 0, s=120, color=BLACK, zorder=4)
ax.text(0, 0, "Zn", color="white", ha="center", va="center", fontsize=7, zorder=5)
col = {"C1": GREY, "C2": RED, "C3": BLACK}
res = {"C1": "D", "C2": "A", "C3": "B"}
for k, i in sel.items():
    ax.scatter(*xy[i], s=60, color=col[k], zorder=4)
    ax.text(xy[i, 0] + 0.5, xy[i, 1], k, ha="left", va="center", fontsize=9.5, zorder=5)
F = xy[list(frag)]
ax.set_aspect("equal"); ax.axis("off")
y0, y1 = -0.6, F[:, 1].max() + 0.6; h = y1 - y0; w = h * W_PT / H_PT
x0 = F[:, 0].min() + 1.2
ax.set_xlim(x0, x0 + w); ax.set_ylim(y0, y1)
fig.savefig(f"{FIGDIR}/fig5-04_inset.pdf", transparent=True)

base = PdfReader(f"{FIGDIR}/fig5-04_znpc-tdm-depth_base.pdf").pages[0]
H = float(base.mediabox.height)
ins = PdfReader(f"{FIGDIR}/fig5-04_inset.pdf").pages[0]
base.merge_transformed_page(ins, Transformation().translate(X_PT, H - YTOP_PT - H_PT))
w = PdfWriter(); w.add_page(base); w.write(f"{FIGDIR}/fig5-04_znpc-tdm-depth.pdf")
print("written", X_PT, H - YTOP_PT - H_PT)
