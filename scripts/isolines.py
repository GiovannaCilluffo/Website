"""Isolines of a sum of Gaussian bumps — the "map" motif of the site.

Pure Python (no numpy): a density field on a grid, marching squares, segment
joining into rings, and Catmull-Rom smoothing into SVG cubic Béziers.
Deterministic, so the hero and the logo are identical at every build.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Bump:
    x: float          # centre (viewBox units)
    y: float
    sx: float         # spread along x / y
    sy: float
    w: float = 1.0    # height
    rot: float = 0.0  # rotation in degrees (elongated peaks look like real relief)


def field(bumps, width, height, step):
    nx, ny = int(width / step) + 1, int(height / step) + 1
    rots = [(b, math.cos(math.radians(b.rot)), math.sin(math.radians(b.rot))) for b in bumps]
    grid = []
    for j in range(ny):
        y = j * step
        row = []
        for i in range(nx):
            x = i * step
            v = 0.0
            for b, c, s in rots:
                dx, dy = x - b.x, y - b.y
                u, w = dx * c + dy * s, -dx * s + dy * c
                v += b.w * math.exp(-0.5 * ((u / b.sx) ** 2 + (w / b.sy) ** 2))
            row.append(v)
        grid.append(row)
    # zero border so that every isoline closes into a ring
    for row in grid:
        row[0] = row[-1] = 0.0
    grid[0] = [0.0] * nx
    grid[-1] = [0.0] * nx
    return grid


def _segments(grid, level, step):
    segs = []
    ny, nx = len(grid), len(grid[0])

    def interp(p1, p2, v1, v2):
        t = 0.5 if v1 == v2 else (level - v1) / (v2 - v1)
        return (p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1]))

    for j in range(ny - 1):
        for i in range(nx - 1):
            a, b, c, d = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
            idx = (a > level) * 8 + (b > level) * 4 + (c > level) * 2 + (d > level)
            if idx in (0, 15):
                continue
            pa, pb, pc, pd = (i * step, j * step), ((i + 1) * step, j * step), ((i + 1) * step, (j + 1) * step), (i * step, (j + 1) * step)
            top, right = interp(pa, pb, a, b), interp(pb, pc, b, c)
            bottom, left = interp(pd, pc, d, c), interp(pa, pd, a, d)
            centre = (a + b + c + d) / 4
            table = {
                1: [(left, bottom)], 2: [(bottom, right)], 3: [(left, right)], 4: [(top, right)],
                5: [(left, top), (bottom, right)] if centre > level else [(left, bottom), (top, right)],
                6: [(top, bottom)], 7: [(left, top)], 8: [(left, top)], 9: [(top, bottom)],
                10: [(left, bottom), (top, right)] if centre > level else [(left, top), (bottom, right)],
                11: [(top, right)], 12: [(left, right)], 13: [(bottom, right)], 14: [(left, bottom)],
            }
            segs.extend(table[idx])
    return segs


def _key(p):
    return (round(p[0], 4), round(p[1], 4))


def _join(segs):
    """Chain segments sharing end points into polylines (rings when closed)."""
    adj: dict = {}
    for k, (p, q) in enumerate(segs):
        adj.setdefault(_key(p), []).append(k)
        adj.setdefault(_key(q), []).append(k)
    used = [False] * len(segs)
    lines = []
    for k in range(len(segs)):
        if used[k]:
            continue
        used[k] = True
        line = [segs[k][0], segs[k][1]]
        for forward in (True, False):
            while True:
                end = line[-1] if forward else line[0]
                nxt = None
                for m in adj.get(_key(end), []):
                    if not used[m]:
                        nxt = m
                        break
                if nxt is None:
                    break
                used[nxt] = True
                p, q = segs[nxt]
                new = q if _key(p) == _key(end) else p
                if forward:
                    line.append(new)
                else:
                    line.insert(0, new)
        lines.append(line)
    return lines


def _simplify(pts, min_dist):
    out = [pts[0]]
    for p in pts[1:]:
        if math.dist(p, out[-1]) >= min_dist:
            out.append(p)
    return out


def smooth_path(pts, closed=True, ndigits=1) -> str:
    """Catmull-Rom spline through the points, as an SVG path of cubic Béziers."""
    if closed and math.dist(pts[0], pts[-1]) < 1e-6:
        pts = pts[:-1]
    n = len(pts)
    if n < 3:
        return ""
    f = lambda v: f"{v:.{ndigits}f}"
    d = [f"M{f(pts[0][0])} {f(pts[0][1])}"]
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if closed or i > 0 else pts[i]
        p1, p2 = pts[i], pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed or i + 2 < n else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(p2[0])} {f(p2[1])}")
    if closed:
        d.append("Z")
    return "".join(d)


def point_in_ring(pt, ring) -> bool:
    x, y = pt
    inside = False
    n = len(ring)
    for i in range(n):
        (x1, y1), (x2, y2) = ring[i], ring[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def isolines(bumps, width, height, levels, step=6.0, min_dist=None):
    """Return [{'level': i, 'value': v, 'points': [...], 'closed': bool}] for each ring."""
    grid = field(bumps, width, height, step)
    out = []
    for li, lv in enumerate(levels):
        for line in _join(_segments(grid, lv, step)):
            closed = math.dist(line[0], line[-1]) < 1e-6
            pts = _simplify(line, min_dist or step * 0.9)
            if len(pts) >= 4:
                out.append({"level": li, "value": lv, "points": pts, "closed": closed})
    return out
