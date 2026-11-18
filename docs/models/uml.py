"""Tiny UML-to-SVG renderer used for the SaigonBite Part 2 models.

Every diagram in the report is written as Python data in the files next to
this one (the model "source files"); this module only draws them. Render with
`python3 build_diagrams.py`, which writes SVG and PNG into ../diagrams/.
"""
from html import escape
import math

FONT = "Arial, Helvetica, sans-serif"
INK = "#1f2933"
FILL = "#fdfdf6"
FILL2 = "#eef4fb"
GREY = "#8a94a0"


def t(s):
    return escape(str(s))


class SVG:
    def __init__(self, w, h, title="", author=""):
        self.w, self.h = w, h
        self.parts = []
        self.title, self.author = title, author

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, s, size=12, anchor="start", weight="normal", style="normal", color=INK):
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" '
                 f'text-anchor="{anchor}" font-weight="{weight}" font-style="{style}" fill="{color}" '
                 f'stroke="white" stroke-width="3.2" stroke-linejoin="round" paint-order="stroke">{t(s)}</text>')

    def rect(self, x, y, w, h, fill=FILL, stroke=INK, rx=0, dash=None, sw=1.2):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def line(self, x1, y1, x2, y2, dash=None, sw=1.2, color=INK, end=None, start=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        me = f' marker-end="url(#{end})"' if end else ""
        ms = f' marker-start="url(#{start})"' if start else ""
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" '
                 f'stroke-width="{sw}"{d}{me}{ms}/>')

    def poly(self, pts, dash=None, end=None, start=None, sw=1.2):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        me = f' marker-end="url(#{end})"' if end else ""
        ms = f' marker-start="url(#{start})"' if start else ""
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.add(f'<polyline points="{p}" fill="none" stroke="{INK}" stroke-width="{sw}"{d}{me}{ms}/>')

    def render(self):
        defs = f'''<defs>
<marker id="open" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="11" markerHeight="11" orient="auto-start-reverse"><path d="M1,1 L11,6 L1,11" fill="none" stroke="{INK}" stroke-width="1.4"/></marker>
<marker id="filled" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="10" markerHeight="10" orient="auto-start-reverse"><path d="M1,1 L11,6 L1,11 z" fill="{INK}"/></marker>
<marker id="tri" viewBox="0 0 16 16" refX="15" refY="8" markerWidth="16" markerHeight="16" orient="auto-start-reverse"><path d="M1,1 L15,8 L1,15 z" fill="white" stroke="{INK}" stroke-width="1.3"/></marker>
<marker id="diamond" viewBox="0 0 20 12" refX="19" refY="6" markerWidth="20" markerHeight="12" orient="auto-start-reverse"><path d="M1,6 L10,1 L19,6 L10,11 z" fill="{INK}"/></marker>
<marker id="odiamond" viewBox="0 0 20 12" refX="19" refY="6" markerWidth="20" markerHeight="12" orient="auto-start-reverse"><path d="M1,6 L10,1 L19,6 L10,11 z" fill="white" stroke="{INK}"/></marker>
</defs>'''
        head = ""
        extra = 0
        if self.title:
            head += (f'<text x="14" y="22" font-family="{FONT}" font-size="15" font-weight="bold" fill="{INK}">{t(self.title)}</text>')
        if self.author:
            clash = len(self.title) * 8.6 + len(self.author) * 6.0 + 50 > self.w
            if clash:
                extra = 24
            ay = self.h + 16 if clash else 22
            head += (f'<text x="{self.w-14}" y="{ay}" font-family="{FONT}" font-size="11" text-anchor="end" fill="#4a5560">{t(self.author)}</text>')
        H = self.h + extra
        self.rh = H
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{H}" viewBox="0 0 {self.w} {H}">'
                f'{defs}<rect width="100%" height="100%" fill="white"/>{head}{"".join(self.parts)}</svg>')


def wrap(s, n):
    words, lines, cur = str(s).split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines or [""]


def clip(cx, cy, w, h, tx, ty, shape="rect"):
    """Point on the border of a box centred at cx,cy toward tx,ty."""
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    if shape == "ellipse":
        a, b = w / 2, h / 2
        k = 1 / math.sqrt((dx * dx) / (a * a) + (dy * dy) / (b * b))
        return cx + dx * k, cy + dy * k
    sx = (w / 2) / abs(dx) if dx else float("inf")
    sy = (h / 2) / abs(dy) if dy else float("inf")
    k = min(sx, sy)
    return cx + dx * k, cy + dy * k


# ---------------------------------------------------------------- sequence
def sequence(title, author, participants, steps, width=None, actor_kinds=None, note=None):
    """participants: list of (key, label). steps: list of tuples
    ("msg", a, b, label) | ("ret", a, b, label) | ("self", a, label)
    | ("frame", kind, guard) ... ("else", guard) ... ("end",)"""
    actor_kinds = actor_kinds or {}
    gap = 175
    n = len(participants)
    W = width or max(640, 90 + gap * n)
    gap = (W - 170) / max(n - 1, 1) if n > 1 else gap
    xs = {k: 80 + i * gap for i, (k, _) in enumerate(participants)}
    # height
    rows = sum(1 if s[0] in ("msg", "ret", "self", "frame", "else", "note") else 0 for s in steps)
    rows += sum(1 for s in steps if s[0] == "self")
    H = 120 + rows * 34 + 70
    g = SVG(W, H, title, author)
    top = 44
    for k, lab in participants:
        x = xs[k]
        if actor_kinds.get(k) == "actor":
            stick(g, x, top + 2, 0.8)
            g.text(x, top + 62, lab, 13, "middle", "bold")
        else:
            lines = wrap(lab, 18)
            bw = max(110, min(gap - 8, 8.2 * max(len(l) for l in lines) + 18))
            g.rect(x - bw / 2, top + 12, bw, 20 + 16 * len(lines), FILL2)
            for i, l in enumerate(lines):
                g.text(x, top + 29 + 16 * i, l, 13, "middle", "bold")
    y0 = top + 80
    li = len(g.parts)
    y = y0 + 14
    frames = []
    for s in steps:
        kind = s[0]
        if kind == "msg" or kind == "ret":
            a, b, lab = xs[s[1]], xs[s[2]], s[3]
            dash = "6,4" if kind == "ret" else None
            mk = "open" if kind == "ret" else "filled"
            g.line(a, y, b, y, dash=dash, end=mk)
            mid = (a + b) / 2
            anc = "middle"
            if len(lab) * 7.4 > abs(b - a) - 14:
                mid, anc = min(a, b) + 8, "start"
            g.text(mid, y - 6, lab, 13.5, anc, style="italic" if kind == "ret" else "normal")
            y += 40
        elif kind == "self":
            a, lab = xs[s[1]], s[2]
            g.poly([(a, y), (a + 38, y), (a + 38, y + 22), (a + 4, y + 22)], end="filled")
            g.text(a + 44, y + 15, lab, 13.5)
            y += 72
        elif kind == "frame":
            frames.append({"kind": s[1], "guard": s[2], "y": y - 18, "elses": []})
            y += 24
        elif kind == "else":
            frames[-1]["elses"].append((y - 14, s[1]))
            y += 18
        elif kind == "note":
            g.text(xs[s[1]] + 8, y - 4, s[2], 12.5, style="italic", color="#5a6570")
            y += 26
        elif kind == "end":
            f = frames.pop()
            depth = len(frames)
            x1 = 22 + depth * 8
            x2 = W - 18 - depth * 8
            g.rect(x1, f["y"], x2 - x1, y - f["y"] - 8, fill="none", stroke="#55606b", sw=1)
            lw = 10 + 8.5 * len(f["kind"])
            g.add(f'<path d="M{x1},{f["y"]} h{lw} v12 l-6,6 h-{lw-6} z" fill="#e9edf2" stroke="#55606b"/>')
            g.text(x1 + 4, f["y"] + 13, f["kind"], 12, weight="bold")
            g.text(x1 + lw + 6, f["y"] + 14, f"[{f['guard']}]", 12.5, style="italic")
            for ey, guard in f["elses"]:
                g.line(x1, ey, x2, ey, dash="6,3", color="#55606b")
                g.text(x1 + 6, ey + 15, f"[{guard}]", 12.5, style="italic")
            y += 6
    if note:
        g.text(14, y + 22, note, 12, style="italic", color="#5a6570")
    g.h = y + 30
    for k, _ in participants:
        g.parts.insert(li, f'<line x1="{xs[k]:.1f}" y1="{y0-8:.1f}" x2="{xs[k]:.1f}" y2="{y+6:.1f}" stroke="{GREY}" stroke-width="1" stroke-dasharray="5,4"/>')
    return g


def stick(g, x, y, s=1.0):
    g.add(f'<circle cx="{x}" cy="{y+8*s}" r="{8*s}" fill="white" stroke="{INK}" stroke-width="1.3"/>')
    g.line(x, y + 16 * s, x, y + 38 * s, sw=1.3)
    g.line(x - 14 * s, y + 24 * s, x + 14 * s, y + 24 * s, sw=1.3)
    g.line(x, y + 38 * s, x - 12 * s, y + 54 * s, sw=1.3)
    g.line(x, y + 38 * s, x + 12 * s, y + 54 * s, sw=1.3)


# ---------------------------------------------------------------- class diagram
def class_box_size(c):
    lines = [c["name"]] + c.get("attrs", []) + c.get("ops", [])
    w = max(130, 6.6 * max(len(l) for l in lines) + 22)
    h = 26 + (16 if c.get("stereo") else 0) + 8 + 15 * max(len(c.get("attrs", [])), 0) + \
        (8 + 15 * len(c.get("ops", [])) if c.get("ops") is not None else 0) + 6
    return c.get("w", w), h


def classes(title, author, cls, rels, W, H, legend=None):
    """cls: dict key -> {name, pos:(x,y), attrs, ops, stereo, abstract, grey}
    rels: (a, b, kind, label, mult_a, mult_b) kind in assoc|gen|comp|agg|dep|nav|assoc_class"""
    g = SVG(W, H, title, author)
    geo = {}
    for k, c in cls.items():
        w, h = class_box_size(c)
        x, y = c["pos"]
        geo[k] = (x + w / 2, y + h / 2, w, h)
    # relations first (under boxes)
    for r in rels:
        a, b, kind = r[0], r[1], r[2]
        lab = r[3] if len(r) > 3 else ""
        ma = r[4] if len(r) > 4 else ""
        mb = r[5] if len(r) > 5 else ""
        via = r[6] if len(r) > 6 else None
        if kind == "assoc_class":
            # b is the association class, a is "k1|k2" -> dashed to midpoint
            k1, k2 = a.split("|")
            x1, y1 = geo[k1][:2]
            x2, y2 = geo[k2][:2]
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            bx, by, bw, bh = geo[b]
            px, py = clip(bx, by, bw, bh, mx, my)
            g.line(mx, my, px, py, dash="6,4")
            continue
        ax, ay, aw, ah = geo[a]
        bx, by, bw, bh = geo[b]
        if via:
            p1 = clip(ax, ay, aw, ah, *via[0])
            p2 = clip(bx, by, bw, bh, *via[-1])
            pts = [p1] + list(via) + [p2]
        else:
            p1 = clip(ax, ay, aw, ah, bx, by)
            p2 = clip(bx, by, bw, bh, ax, ay)
            pts = [p1, p2]
        style = dict(gen=dict(end="tri"), comp=dict(end="diamond"), agg=dict(end="odiamond"),
                     dep=dict(dash="6,4", end="open"), nav=dict(end="open"), assoc=dict())[kind]
        g.poly(pts, **style)
        (x1, y1), (x2, y2) = pts[0], pts[-1]
        if lab:
            mx, my = (pts[len(pts)//2 - 1][0] + pts[len(pts)//2][0]) / 2, (pts[len(pts)//2 - 1][1] + pts[len(pts)//2][1]) / 2
            g.text(mx + 4, my - 5, lab, 10.5, "middle", style="italic", color="#374151")
        def mult(px, py, qx, qy, s):
            if not s:
                return
            dx, dy = qx - px, qy - py
            L = math.hypot(dx, dy) or 1
            ox, oy = px + dx / L * 18, py + dy / L * 18
            nx, ny = -dy / L * 10, dx / L * 10
            g.text(ox + nx, oy + ny + 4, s, 10.5, "middle", color="#111")
        nxt = pts[1]
        prv = pts[-2]
        mult(x1, y1, nxt[0], nxt[1], ma)
        mult(x2, y2, prv[0], prv[1], mb)
    for k, c in cls.items():
        cx, cy, w, h = geo[k]
        x, y = cx - w / 2, cy - h / 2
        stroke = GREY if c.get("grey") else INK
        fill = "#f3f4f6" if c.get("grey") else (FILL2 if c.get("stereo") else FILL)
        g.rect(x, y, w, h, fill=fill, stroke=stroke, dash="5,3" if c.get("grey") else None)
        yy = y + 16
        if c.get("stereo"):
            g.text(cx, yy, f"«{c['stereo']}»", 10.5, "middle", color="#374151")
            yy += 15
        g.text(cx, yy + 1, c["name"], 12.5, "middle", "bold", "italic" if c.get("abstract") else "normal",
               color=GREY if c.get("grey") else INK)
        yy += 10
        g.line(x, yy, x + w, yy, color=stroke)
        yy += 4
        for a_ in c.get("attrs", []):
            yy += 15
            g.text(x + 8, yy - 3, a_, 11)
        if c.get("ops") is not None:
            yy += 7
            g.line(x, yy - 3, x + w, yy - 3, color=stroke)
            for o in c.get("ops", []):
                yy += 15
                g.text(x + 8, yy - 3, o, 11)
    if legend:
        for i, l in enumerate(legend):
            g.text(14, H - 12 - 15 * (len(legend) - 1 - i), l, 10.5, style="italic", color="#4b5563")
    return g


# ---------------------------------------------------------------- state machine
def states(title, author, nodes, trans, W, H, legend=None):
    """nodes: key -> dict(label, pos=(cx,cy), kind=state|init|final|choice, w, h, sub=[...])
    trans: (a, b, label, via=[points], label_pos=(x,y))"""
    g = SVG(W, H, title, author)
    geo = {}
    for k, n in nodes.items():
        kind = n.get("kind", "state")
        cx, cy = n["pos"]
        if kind == "init":
            geo[k] = (cx, cy, 18, 18, "ellipse")
        elif kind == "final":
            geo[k] = (cx, cy, 24, 24, "ellipse")
        elif kind == "choice":
            geo[k] = (cx, cy, 26, 26, "rect")
        else:
            w = n.get("w", max(110, 7.2 * len(n["label"]) + 30))
            h = n.get("h", 40 + 14 * len(n.get("sub", [])))
            geo[k] = (cx, cy, w, h, "rect")
    for tr in trans:
        a, b, lab = tr[0], tr[1], tr[2]
        via = tr[3] if len(tr) > 3 and tr[3] else []
        lp = tr[4] if len(tr) > 4 else None
        ax, ay, aw, ah, ash = geo[a]
        bx, by, bw, bh, bsh = geo[b]
        if a == b:
            x0, y0 = ax + aw / 2 - 20, ay - ah / 2
            g.poly([(x0, y0), (x0, y0 - 26), (x0 + 30, y0 - 26), (x0 + 30, y0 + 0.1)], end="open")
            g.text(x0 + 36, y0 - 18, lab, 10.5, style="italic")
            continue
        first = via[0] if via else (bx, by)
        last = via[-1] if via else (ax, ay)
        p1 = clip(ax, ay, aw, ah, *first, shape=ash)
        p2 = clip(bx, by, bw, bh, *last, shape=bsh)
        pts = [p1] + list(via) + [p2]
        g.poly(pts, end="open")
        if lab:
            if lp:
                lx, ly = lp
            else:
                i = len(pts) // 2
                lx, ly = (pts[i - 1][0] + pts[i][0]) / 2, (pts[i - 1][1] + pts[i][1]) / 2 - 6
            for j, l in enumerate(lab.split("\n")):
                g.text(lx, ly + 13 * j, l, 10.5, "middle", style="italic", color="#1f3a5f")
    for k, n in nodes.items():
        cx, cy, w, h, _ = geo[k]
        kind = n.get("kind", "state")
        if kind == "init":
            g.add(f'<circle cx="{cx}" cy="{cy}" r="9" fill="{INK}"/>')
        elif kind == "final":
            g.add(f'<circle cx="{cx}" cy="{cy}" r="12" fill="white" stroke="{INK}" stroke-width="1.4"/>'
                  f'<circle cx="{cx}" cy="{cy}" r="7" fill="{INK}"/>')
        elif kind == "choice":
            g.add(f'<path d="M{cx},{cy-13} L{cx+13},{cy} L{cx},{cy+13} L{cx-13},{cy} z" fill="white" stroke="{INK}" stroke-width="1.3"/>')
        else:
            g.rect(cx - w / 2, cy - h / 2, w, h, fill=n.get("fill", FILL), rx=12)
            g.text(cx, cy - h / 2 + 22, n["label"], 12, "middle", "bold")
            if n.get("sub"):
                g.line(cx - w / 2, cy - h / 2 + 30, cx + w / 2, cy - h / 2 + 30, color=GREY)
                for j, sline in enumerate(n["sub"]):
                    g.text(cx - w / 2 + 8, cy - h / 2 + 46 + 14 * j, sline, 10.5, color="#374151")
    if legend:
        for i, l in enumerate(legend):
            g.text(14, H - 12 - 15 * (len(legend) - 1 - i), l, 10.5, style="italic", color="#4b5563")
    return g


# ---------------------------------------------------------------- activity (swim-lane)
def activity(title, author, lanes, nodes, edges, W, H, lane_w=None, legend=None):
    """lanes: list of names (vertical lanes). nodes: key -> dict(lane=i, y, label, kind=action|start|end|decision|bar, w)
    edges: (a, b, label, via)"""
    g = SVG(W, H, title, author)
    lane_w = lane_w or (W - 20) / len(lanes)
    top = 40
    for i, ln in enumerate(lanes):
        x = 10 + i * lane_w
        g.rect(x, top, lane_w, H - top - 10 - (16 * len(legend or [])), fill="#fbfbfd" if i % 2 else "white", stroke="#9aa4ae")
        g.rect(x, top, lane_w, 28, fill="#e8eef6", stroke="#9aa4ae")
        g.text(x + lane_w / 2, top + 19, ln, 12, "middle", "bold")
    geo = {}
    for k, n in nodes.items():
        cx = 10 + (n["lane"] + 0.5) * lane_w + n.get("dx", 0)
        cy = n["y"]
        kind = n.get("kind", "action")
        if kind == "action":
            lines = wrap(n["label"], n.get("wrap", 24))
            w = n.get("w", min(lane_w - 24, max(110, 6.6 * max(len(l) for l in lines) + 20)))
            h = 16 + 14 * len(lines)
            geo[k] = (cx, cy, w, h, "rect")
        elif kind in ("start",):
            geo[k] = (cx, cy, 18, 18, "ellipse")
        elif kind == "end":
            geo[k] = (cx, cy, 24, 24, "ellipse")
        elif kind == "decision":
            geo[k] = (cx, cy, 30, 30, "rect")
        elif kind == "bar":
            geo[k] = (cx, cy, n.get("w", 120), 6, "rect")
    for e in edges:
        a, b = e[0], e[1]
        lab = e[2] if len(e) > 2 else ""
        via = e[3] if len(e) > 3 and e[3] else []
        ax, ay, aw, ah, ash = geo[a]
        bx, by, bw, bh, bsh = geo[b]
        if not via and abs(ax - bx) > 2 and abs(ay - by) > 2:
            via = [(ax, (ay + by) / 2 if nodes[a].get("kind") != "decision" else ay), ]
            if nodes[a].get("kind") == "decision":
                via = [(bx, ay)]
            else:
                via = [(ax, (ay + ah / 2 + by - bh / 2) / 2), (bx, (ay + ah / 2 + by - bh / 2) / 2)]
        first = via[0] if via else (bx, by)
        last = via[-1] if via else (ax, ay)
        p1 = clip(ax, ay, aw, ah, *first, shape=ash)
        p2 = clip(bx, by, bw, bh, *last, shape=bsh)
        pts = [p1] + list(via) + [p2]
        g.poly(pts, end="filled")
        if lab:
            lx, ly = pts[0][0] + (pts[1][0] - pts[0][0]) / 2, pts[0][1] + (pts[1][1] - pts[0][1]) / 2
            g.text(lx + 5, ly - 4, lab, 10.5, style="italic", color="#1f3a5f")
    for k, n in nodes.items():
        cx, cy, w, h, _ = geo[k]
        kind = n.get("kind", "action")
        if kind == "action":
            g.rect(cx - w / 2, cy - h / 2, w, h, fill=n.get("fill", FILL), rx=10,
                   dash="5,3" if n.get("dashed") else None)
            for j, l in enumerate(wrap(n["label"], n.get("wrap", 24))):
                g.text(cx, cy - h / 2 + 19 + 14 * j, l, 11, "middle")
        elif kind == "start":
            g.add(f'<circle cx="{cx}" cy="{cy}" r="9" fill="{INK}"/>')
        elif kind == "end":
            g.add(f'<circle cx="{cx}" cy="{cy}" r="12" fill="white" stroke="{INK}" stroke-width="1.4"/><circle cx="{cx}" cy="{cy}" r="7" fill="{INK}"/>')
        elif kind == "decision":
            g.add(f'<path d="M{cx},{cy-15} L{cx+15},{cy} L{cx},{cy+15} L{cx-15},{cy} z" fill="white" stroke="{INK}" stroke-width="1.3"/>')
            if n.get("label"):
                g.text(cx - 18, cy - 14, n["label"], 10.5, "end", style="italic")
        elif kind == "bar":
            g.rect(cx - w / 2, cy - 3, w, 6, fill=INK)
    if legend:
        for i, l in enumerate(legend):
            g.text(14, H - 8 - 15 * (len(legend) - 1 - i), l, 10.5, style="italic", color="#4b5563")
    return g


# ---------------------------------------------------------------- use case diagram
def usecases(title, author, actors, ucs, links, boundary, W, H, legend=None):
    """actors: key -> (label, x, y). ucs: key -> (label, cx, cy, w, bold)
    links: (actor_or_uc, uc, kind, label) kind: assoc|include|extend|gen"""
    g = SVG(W, H, title, author)
    bx, by, bw, bh, blabel = boundary
    g.rect(bx, by, bw, bh, fill="#fcfcff")
    g.text(bx + 10, by + 20, blabel, 13, weight="bold")
    geo = {}
    for k, (lab, x, y) in actors.items():
        nl = len(lab.split("\n"))
        geo[k] = (x, y + 33 + 7 * nl, 56, 82 + 14 * nl, "rect")  # stick figure plus its name
    for k, u in ucs.items():
        lab, cx, cy, w = u[0], u[1], u[2], u[3]
        lines = lab.split("\n")
        geo[k] = (cx, cy, w, 22 + 14 * len(lines), "ellipse")
    for l in links:
        a, b, kind = l[0], l[1], l[2]
        ax, ay, aw, ah, ash = geo[a]
        bx_, by_, bw_, bh_, bsh = geo[b]
        p1 = clip(ax, ay, aw, ah, bx_, by_, ash)
        p2 = clip(bx_, by_, bw_, bh_, ax, ay, bsh)
        if kind == "assoc":
            g.line(*p1, *p2)
        elif kind == "gen":
            g.line(*p1, *p2, end="tri")
        else:
            g.line(*p1, *p2, dash="6,4", end="open")
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            ln = math.hypot(dx, dy) or 1
            nx, ny = -dy / ln, dx / ln
            if (ny > 0) == (kind == "extend"):
                nx, ny = -nx, -ny
            g.text((p1[0] + p2[0]) / 2 + nx * 14, (p1[1] + p2[1]) / 2 + ny * 14, f"«{kind}»", 11, "middle", style="italic")
    for k, (lab, x, y) in actors.items():
        stick(g, x, y)
        for j, l in enumerate(lab.split("\n")):
            g.text(x, y + 70 + 13 * j, l, 11.5, "middle", "bold")
    for k, u in ucs.items():
        lab, cx, cy, w = u[0], u[1], u[2], u[3]
        bold = u[4] if len(u) > 4 else False
        lines = lab.split("\n")
        h = 22 + 14 * len(lines)
        g.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{w/2}" ry="{h/2}" fill="{FILL2 if bold else "white"}" stroke="{INK}" stroke-width="{1.6 if bold else 1.1}"/>')
        for j, l in enumerate(lines):
            g.text(cx, cy - (len(lines) - 1) * 7 + 4 + 14 * j, l, 11 if j else 11.5, "middle",
                   "bold" if (bold and j == 0) else "normal")
    if legend:
        for i, l in enumerate(legend):
            g.text(14, H - 10 - 15 * (len(legend) - 1 - i), l, 10.5, style="italic", color="#4b5563")
    return g


# ---------------------------------------------------------------- communication diagram
def communication(title, author, objs, links, W, H, legend=None):
    """objs: key -> (label, cx, cy, actor?) links: (a, b, [messages], label_pos)"""
    g = SVG(W, H, title, author)
    geo = {}
    for k, o in objs.items():
        lab, cx, cy = o[0], o[1], o[2]
        w = max(120, 7 * len(lab) + 20)
        geo[k] = (cx, cy, w, 34)
    for l in links:
        a, b, msgs = l[0], l[1], l[2]
        ax, ay, aw, ah = geo[a]
        bx, by, bw, bh = geo[b]
        p1 = clip(ax, ay, aw, ah, bx, by)
        p2 = clip(bx, by, bw, bh, ax, ay)
        g.line(*p1, *p2)
        lx, ly = l[3] if len(l) > 3 else ((p1[0] + p2[0]) / 2 + 8, (p1[1] + p2[1]) / 2 - 6 - 13 * (len(msgs) - 1))
        for j, m in enumerate(msgs):
            g.text(lx, ly + 13 * j, m, 10.5, color="#1f3a5f")
    for k, o in objs.items():
        lab, cx, cy = o[0], o[1], o[2]
        if len(o) > 3 and o[3]:
            stick(g, cx, cy - 34, 0.7)
            g.text(cx, cy + 20, lab, 11.5, "middle", "bold")
            continue
        _, _, w, h = geo[k]
        g.rect(cx - w / 2, cy - h / 2, w, h, FILL2)
        g.text(cx, cy + 4, lab, 11.5, "middle", "bold")
        g.line(cx - 7 * len(lab) / 2 + 4, cy + 7, cx + 7 * len(lab) / 2 - 4, cy + 7, sw=0.8)
    if legend:
        for i, l in enumerate(legend):
            g.text(14, H - 10 - 15 * (len(legend) - 1 - i), l, 10.5, style="italic", color="#4b5563")
    return g
