"""Draws the step-by-step edge function diagrams used in one_pixel_gradient.ipynb (Part 1).

    python make_edge_figures.py        ->  images/edge_step1_vectors.png ... edge_step5_weights.png
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, Polygon, Rectangle

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
W = H = 16
V = np.array([[2.5, 2.0], [12.3, 5.2], [6.0, 13.5]])            # same triangle as the notebook
RGB = np.array([[1.0, 0.2, 0.2], [0.2, 0.9, 0.3], [0.2, 0.4, 1.0]])
A, B, C = V
P = np.array([7.5, 7.5])                                        # the pixel center we follow
U, VV = B - A, P - A
C_U, C_V, GOLD = "tab:blue", "tab:orange", "#f2c230"

ys, xs = np.mgrid[0:H, 0:W]
CENTERS = np.stack([xs + 0.5, ys + 0.5], axis=-1).reshape(-1, 2)
gy, gx = np.mgrid[-1:17:361j, -1:21:441j]
FINE = np.stack([gx, gy], axis=-1)


def edge(a, b, p):
    return (b[0] - a[0]) * (p[..., 1] - a[1]) - (b[1] - a[1]) * (p[..., 0] - a[0])


def bary(p):
    return np.stack([edge(B, C, p), edge(C, A, p), edge(A, B, p)], axis=-1) / edge(A, B, C)


def frame(ax, title, xlim=(0, W), ylim=(H, 0), pixels=True):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)                      # y points down, like image rows
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=10.5)
    ax.tick_params(labelsize=7)
    if pixels:
        ax.scatter(CENTERS[:, 0], CENTERS[:, 1], s=4, color="0.82", zorder=1)


def arrow(ax, start, end, color, lw=2.4):
    ax.annotate("", xy=end, xytext=start, zorder=6,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, shrinkA=0, shrinkB=0, mutation_scale=16))


def dot(ax, xy, label, offset=(7, 5), color="k", size=11, box=False):
    ax.scatter(*xy, s=42, color=color, zorder=7, edgecolors="k", linewidths=0.6)
    ax.annotate(label, xy, textcoords="offset points", xytext=offset, fontsize=size, zorder=8,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85) if box else None)


def triangle(ax, ls="--", color="0.45", lw=1.0):
    ax.add_patch(Polygon(V, closed=True, fill=False, ec=color, lw=lw, ls=ls, zorder=2))


def vertices(ax, labels=("a", "b", "c")):
    first = (-13, -5) if len(labels[0]) == 1 else (-4, 9)
    for xy, name, rgb, off in zip(V, labels, RGB, (first, (8, -3), (7, 9))):
        dot(ax, xy, name, off, color=rgb)


def line_ab(ax, **kw):
    t = np.array([-1.0, 2.5])
    pts = A + np.outer(t, U)
    ax.plot(pts[:, 0], pts[:, 1], **{"color": "k", "lw": 0.9, "ls": ":", "zorder": 2, **kw})


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, name), dpi=130, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", name)


# ------------------------------------------------------------------ step 1: two vectors
def step1():
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.4))

    ax = axes[0]
    frame(ax, "The question for every pixel center p:\nwhich side of the edge a-b am I on?")
    triangle(ax, ls="-", color="0.3", lw=1.3)
    ax.plot(*np.stack([A, B]).T, color=C_U, lw=3.2, zorder=3)
    vertices(ax)
    dot(ax, P, "p", color="k")
    ax.annotate("one pixel center", P, textcoords="offset points", xytext=(18, 26), fontsize=9,
                arrowprops=dict(arrowstyle="-", color="0.4"))
    ax.annotate("the edge we test", 0.5 * (A + B), textcoords="offset points", xytext=(6, -30), fontsize=9,
                color=C_U, arrowprops=dict(arrowstyle="-", color=C_U))

    ax = axes[1]
    frame(ax, "Step 1. Two vectors that both start at a")
    triangle(ax)
    arrow(ax, A, B, C_U)
    arrow(ax, A, P, C_V)
    ang_u, ang_v = np.degrees(np.arctan2(U[1], U[0])), np.degrees(np.arctan2(VV[1], VV[0]))
    ax.add_patch(Arc(A, 5.0, 5.0, theta1=ang_u, theta2=ang_v, color="k", lw=1.2, zorder=6))
    ax.text(5.35, 3.95, r"$\theta$", fontsize=13)
    ax.text(6.3, 2.35, f"u = b - a = ({U[0]:.1f}, {U[1]:.1f})", color=C_U, fontsize=10.5)
    ax.text(0.5, 6.4, f"v = p - a\n  = ({VV[0]:.1f}, {VV[1]:.1f})", color=C_V, fontsize=10.5)
    vertices(ax)
    dot(ax, P, "p", color="k")
    fig.tight_layout()
    save(fig, "edge_step1_vectors.png")


# ------------------------------------------------------------------ step 2: cross product = area
def step2():
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.4))
    E = float(edge(A, B, P))
    foot = A + U * (VV @ U) / (U @ U)

    ax = axes[0]
    frame(ax, "Step 2. The cross product is the area of the parallelogram\nspanned by u and v:  base x height", xlim=(0, 19), ylim=(13, 0), pixels=False)
    ax.add_patch(Polygon([A, B, B + VV, P], closed=True, fc=GOLD, ec="k", lw=0.8, alpha=0.35, zorder=2))
    ax.add_patch(Polygon([A, B, P], closed=True, fc=GOLD, ec="k", lw=0.8, alpha=0.75, zorder=3))
    arrow(ax, A, B, C_U)
    arrow(ax, A, P, C_V)
    ax.plot(*np.stack([P, foot]).T, color="k", lw=1.4, ls="--", zorder=5)
    n_hat = (P - foot) / np.linalg.norm(P - foot)
    u_hat = U / np.linalg.norm(U)
    sq = 0.45
    ax.add_patch(Polygon([foot, foot + sq * u_hat, foot + sq * (u_hat + n_hat), foot + sq * n_hat],
                         closed=True, fill=False, ec="k", lw=0.9, zorder=5))
    ax.text(*(0.5 * (A + B) + [-0.6, -0.55]), f"base = |u| = {np.linalg.norm(U):.2f}", color=C_U, fontsize=10, rotation=-18)
    ax.annotate(f"height = |v| sin$\\theta$ = {E / np.linalg.norm(U):.2f}", 0.5 * (P + foot), xytext=(12.6, 1.5), fontsize=10,
                arrowprops=dict(arrowstyle="-", color="0.3"))
    ax.text(12.4, 8.1, "whole parallelogram\narea = E = %.1f" % E, fontsize=10.5, ha="center", va="center")
    ax.text(6.75, 4.45, "triangle (a, b, p)\narea = E / 2", fontsize=8.5, ha="center", va="center")
    dot(ax, A, "a", (-13, -5), color=RGB[0])
    dot(ax, B, "b", (8, -3), color=RGB[1])
    dot(ax, P, "p", (-4, -16), color="k")

    ax = axes[1]
    frame(ax, "The same number from the components:\n" + r"$E = u_x v_y - u_y v_x$", xlim=(0, 19), ylim=(13, 0), pixels=False)
    arrow(ax, A, B, C_U)
    arrow(ax, A, P, C_V)
    for start, vec, color, dy in ((A, U, C_U, -0.45), (A, VV, C_V, 0.0)):
        corner = start + [vec[0], 0.0]
        ax.plot(*np.stack([start, corner, start + vec]).T, color=color, lw=1.1, ls=":", zorder=4)
    ax.text(9.0, 1.55, f"$u_x$ = {U[0]:.1f}", color=C_U, fontsize=10.5)
    ax.text(12.55, 3.7, f"$u_y$ = {U[1]:.1f}", color=C_U, fontsize=10.5)
    ax.text(4.0, 1.55, f"$v_x$ = {VV[0]:.1f}", color=C_V, fontsize=10.5)
    ax.text(7.75, 5.6, f"$v_y$ = {VV[1]:.1f}", color=C_V, fontsize=10.5)
    ax.text(9.6, 10.2,
            f"E = ({U[0]:.1f})({VV[1]:.1f}) - ({U[1]:.1f})({VV[0]:.1f})\n"
            f"   = {U[0] * VV[1]:.2f} - {U[1] * VV[0]:.2f}\n"
            f"   = {E:.2f}",
            fontsize=12, family="monospace", bbox=dict(boxstyle="round", fc="white", ec="0.5"))
    dot(ax, A, "a", (-13, -5), color=RGB[0])
    dot(ax, B, "b", (8, -3), color=RGB[1])
    dot(ax, P, "p", (-4, -16), color="k")
    fig.tight_layout()
    save(fig, "edge_step2_area.png")


# ------------------------------------------------------------------ step 3: sign, magnitude, linearity
def step3():
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.6))
    field = edge(A, B, FINE)
    n_hat = np.array([-U[1], U[0]]) / np.linalg.norm(U)
    foot = A + U * (VV @ U) / (U @ U)

    ax = axes[0]
    frame(ax, "Sign = which side of the line\n(0 exactly on it)")
    ax.contourf(gx, gy, field, levels=[-1e9, 0, 1e9], colors=["tab:blue", "tab:red"], alpha=0.13)
    line_ab(ax)
    arrow(ax, A, B, C_U)
    samples = ((P, "p", (7, 6)), (np.array([9.5, 1.6]), "q", (7, -4)), (A + 0.62 * U, "r", (4, -13)))
    for xy, name, off in samples:
        arrow(ax, A, xy, "0.35", lw=1.2)
        value = float(edge(A, B, xy))
        dot(ax, xy, f"{name}:  E = {value:+.1f}" if abs(value) > 1e-9 else f"{name}:  E = 0", off, size=10)
    ax.text(1.0, 14.6, "E > 0 on this side", color="darkred", fontsize=11)
    ax.text(8.6, 0.9, "E < 0 on this side", color="navy", fontsize=11)
    dot(ax, A, "a", (-13, -5), color=RGB[0])
    dot(ax, B, "b", (8, -3), color=RGB[1])

    ax = axes[1]
    frame(ax, "Magnitude = base x height:\nsame base, farther point, bigger area")
    line_ab(ax)
    arrow(ax, A, B, C_U)
    for d, alpha in ((6.0, 0.25), (4.0, 0.45), (2.0, 0.75)):
        q = foot + d * n_hat
        ax.add_patch(Polygon([A, B, q], closed=True, fc=GOLD, ec="k", lw=0.7, alpha=alpha, zorder=3))
        dot(ax, q, f"distance {d:.0f}:  E = {float(edge(A, B, q)):.1f}", (11, -12), size=9.5, box=True)
    ax.plot(*np.stack([foot, foot + 6.0 * n_hat]).T, color="k", lw=1.1, ls="--", zorder=5)
    dot(ax, A, "a", (-13, -5), color=RGB[0])
    dot(ax, B, "b", (8, -3), color=RGB[1])

    ax = axes[2]
    frame(ax, "Linear in p: lines of equal E are parallel\nto the edge and evenly spaced")
    ax.contourf(gx, gy, field, levels=[-1e9, 0, 1e9], colors=["tab:blue", "tab:red"], alpha=0.10)
    lines = ax.contour(gx, gy, field, levels=np.arange(-40, 121, 20), colors="0.35", linewidths=0.8)
    ax.clabel(lines, fmt="E=%d", fontsize=7.5)
    arrow(ax, A, B, C_U)
    mid = A + 0.5 * U
    arrow(ax, mid, mid + 3.0 * n_hat, "k", lw=1.8)
    ax.text(*(mid + 3.0 * n_hat + [0.3, 0.5]), "n: the direction\nin which E grows", fontsize=9.5)
    dot(ax, A, "a", (-13, -5), color=RGB[0])
    dot(ax, B, "b", (8, -3), color=RGB[1])
    fig.tight_layout()
    save(fig, "edge_step3_meaning.png")


# ------------------------------------------------------------------ step 4: three half-planes
def step4():
    fig, axes = plt.subplots(1, 4, figsize=(19, 5.2))
    w = bary(FINE)
    edges = ((A, B, 2, "edge a-b", "tab:purple"), (B, C, 0, "edge b-c", "tab:olive"), (C, A, 1, "edge c-a", "tab:cyan"))
    for ax, (s, e, k, name, color) in zip(axes, edges):
        frame(ax, f"{name}: keep the shaded side")
        ax.contourf(gx, gy, w[..., k], levels=[0, 1e9], colors=[color], alpha=0.30)
        t = np.array([-2.0, 3.0])
        pts = s + np.outer(t, e - s)
        ax.plot(pts[:, 0], pts[:, 1], color=color, lw=1.6, zorder=3)
        triangle(ax)
        arrow(ax, s, e, "k", lw=1.8)
        vertices(ax)
    ax = axes[3]
    frame(ax, "Step 4. All three at once:\ninside = shaded by all three", pixels=False)
    for _, _, k, _, color in edges:
        ax.contourf(gx, gy, w[..., k], levels=[0, 1e9], colors=[color], alpha=0.22)
    inside = (bary(CENTERS) >= 0).all(axis=-1)
    ax.scatter(CENTERS[~inside][:, 0], CENTERS[~inside][:, 1], s=7, color="0.6", zorder=3)
    ax.scatter(CENTERS[inside][:, 0], CENTERS[inside][:, 1], s=16, color="k", zorder=4)
    triangle(ax, ls="-", color="k", lw=1.4)
    vertices(ax)
    ax.text(8.0, 15.2, "black dots: pixel centers that pass all 3 tests", fontsize=8.5, ha="center",
            bbox=dict(boxstyle="round", fc="white", ec="0.6"), zorder=9)
    fig.tight_layout()
    save(fig, "edge_step4_inside.png")


# ------------------------------------------------------------------ step 5: areas -> weights -> interpolation
def pieces(ax, p, p_offset=(7, 5)):
    w = bary(p)
    for i, (e0, e1) in enumerate(((B, C), (C, A), (A, B))):      # the piece opposite vertex i
        ax.add_patch(Polygon([p, e0, e1], closed=True, fc=RGB[i], ec="k", lw=0.8, alpha=0.65, zorder=3))
        ax.text(*((p + e0 + e1) / 3), f"$w_{i}$={w[i]:.2f}", ha="center", va="center", fontsize=10, fontweight="bold", zorder=6)
    dot(ax, p, "p", p_offset)
    vertices(ax, labels=("a = v0", "b = v1", "c = v2"))
    return w


def step5():
    fig, axes = plt.subplots(1, 4, figsize=(19.5, 5.4))

    ax = axes[0]
    frame(ax, "Step 5. p cuts the triangle into 3 pieces.\nweight of a vertex = piece OPPOSITE to it / whole")
    w = pieces(ax, P)

    ax = axes[1]
    frame(ax, "Move p toward v0: the red piece (opposite v0)\ngrows, so v0 gets more weight")
    near = 0.70 * A + 0.15 * B + 0.15 * C
    pieces(ax, near, p_offset=(-13, 3))

    ax = axes[2]
    frame(ax, "One weight over the whole triangle:\n1 at its vertex, 0 on the opposite edge", pixels=False)
    wf = bary(FINE)
    w0 = np.where((wf >= 0).all(axis=-1), wf[..., 0], np.nan)
    im = ax.imshow(w0, extent=(-1, 21, 17, -1), cmap="Reds", vmin=0, vmax=1, zorder=1)
    lines = ax.contour(gx, gy, w0, levels=[0.25, 0.5, 0.75], colors="k", linewidths=0.8)
    ax.clabel(lines, fmt="%.2f", fontsize=8)
    triangle(ax, ls="-", color="k", lw=1.2)
    vertices(ax, labels=("v0", "v1", "v2"))
    fig.colorbar(im, ax=ax, fraction=0.046, label="$w_0$")

    ax = axes[3]
    ax.set_title("Interpolation = mix the vertex colors\nin the proportions of the weights", fontsize=10.5)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    left = 0.5
    for i in range(3):
        width = 9.0 * w[i]
        ax.add_patch(Rectangle((left, 6.6), width, 1.8, fc=RGB[i], ec="k", lw=0.8))
        ax.text(left + width / 2, 7.5, f"{w[i]:.2f}", ha="center", va="center", fontsize=11, fontweight="bold")
        ax.text(left + width / 2, 8.75, f"color of v{i}", ha="center", fontsize=9)
        left += width
    mixed = w @ RGB
    ax.text(5.0, 5.55, "blended", ha="center", fontsize=10)
    ax.annotate("", xy=(5.0, 4.6), xytext=(5.0, 5.4), arrowprops=dict(arrowstyle="-|>", color="k", lw=1.6))
    ax.add_patch(Rectangle((3.6, 1.7), 2.8, 2.8, fc=mixed, ec="k", lw=1.0))
    ax.text(5.0, 0.9, f"color at p = ({mixed[0]:.2f}, {mixed[1]:.2f}, {mixed[2]:.2f})", ha="center", fontsize=10.5)
    fig.tight_layout()
    save(fig, "edge_step5_weights.png")


if __name__ == "__main__":
    step1()
    step2()
    step3()
    step4()
    step5()
