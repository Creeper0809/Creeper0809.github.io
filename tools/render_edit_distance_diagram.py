"""Render the BOJ 17161 example directly from its edit-distance values."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/images/algorithms/boj-17161"
OUT.mkdir(parents=True, exist_ok=True)
font_manager.fontManager.addfont("C:/Windows/Fonts/malgun.ttf")
plt.rcParams.update({"font.family": "Malgun Gothic", "axes.unicode_minus": False})

source, target = "abcde", "xabzdey"
n, m = len(source), len(target)
dp = [[0] * (n + 1) for _ in range(m + 1)]
for i in range(n + 1):
    dp[0][i] = i
for j in range(m + 1):
    dp[j][0] = j
for j in range(1, m + 1):
    for i in range(1, n + 1):
        dp[j][i] = min(dp[j][i - 1] + 1, dp[j - 1][i] + 1,
                       dp[j - 1][i - 1] + (source[i - 1] != target[j - 1]))
assert dp[-1][-1] == 3

path = [(0, 0), (0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (5, 7)]
operations = ["a", "c", "c", "m", "c", "c", "a"]
colors = {"a": "#DB4655", "c": "#1485BD", "m": "#B77908"}
tints = {"a": "#FFF0F2", "c": "#EAF6FC", "m": "#FFF5DB"}
fig, ax = plt.subplots(figsize=(8.2, 10.5), dpi=190)
fig.patch.set_facecolor("white")
fig.subplots_adjust(left=0.03, right=0.97, bottom=0.03, top=0.97)
ax.set_aspect("equal")
ax.set_xlim(-1.05, n + 0.55)
ax.set_ylim(m + 0.55, -1.05)
ax.axis("off")

for j in range(m + 1):
    for i in range(n + 1):
        ax.add_patch(Rectangle((i - .5, j - .5), 1, 1,
                     facecolor="#F5F7FA" if i == 0 or j == 0 else "white",
                     edgecolor="#D7DFE8", linewidth=.8))
for (i, j), op in zip(path[1:], operations):
    ax.add_patch(Rectangle((i - .49, j - .49), .98, .98,
                         facecolor=tints[op], edgecolor="none"))
for start, end, op in zip(path, path[1:], operations):
    i, j = end
    pi, pj = start
    cost = 0 if op == "c" else 1
    assert dp[j][i] == dp[pj][pi] + cost
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>",
                 mutation_scale=14, color=colors[op], linewidth=2.5,
                 shrinkA=17, shrinkB=17, zorder=3))
for j in range(m + 1):
    for i in range(n + 1):
        selected = (i, j) in path
        ax.text(i, j, str(dp[j][i]), ha="center", va="center", fontsize=17,
                color="#18304B" if selected else "#64748B",
                fontweight="bold" if selected else "normal", zorder=4)
for i, label in enumerate("∅" + source):
    ax.text(i, -.85, label, ha="center", va="center", fontsize=18, color="#18304B", fontfamily="DejaVu Sans")
for j, label in enumerate("∅" + target):
    ax.text(-.85, j, label, ha="center", va="center", fontsize=18, color="#18304B", fontfamily="DejaVu Sans")

fig.savefig(OUT / "edit-distance-dp.png", facecolor="white")
plt.close(fig)
print("Saved", OUT / "edit-distance-dp.png")
for row in dp:
    print(row)
