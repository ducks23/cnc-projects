"""
Knock-down 10-door drying rack for a 48 x 30 CNC.
Two comb side panels + 3 stretchers with wedged through-tenons.
Outputs one DXF per sheet (inches) for VCarve, plus a preview PNG.

Layers:
  CUT_OUTSIDE  - profile outside the line
  CUT_INSIDE   - profile inside the line (mortises, wedge holes)
  SHEET        - 48 x 30 reference outline (don't toolpath)
"""
import math
import ezdxf
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely import affinity

# ---------------- parameters (inches) ----------------
T = 0.77    # MEASURED plywood thickness
CLR = 0.02    # joint clearance
TOOL_R = 0.125   # 1/4" end mill radius (for dogbones)
SHEET_X, SHEET_Y = 48.0, 30.0
MARGIN = 0.75
GAP = 0.5     # min space between parts

SPINE = 3.5     # spine width at back of comb
ARM = 20.0    # arm reach in front of spine
RAIL_H = 4.0     # floor rail height (also the 1st door level)
PITCH = 4.5     # vertical spacing between door levels
LEVELS = 10      # doors
ARM_ROOT = 1.5     # arm depth at spine
ARM_TIP = 1.0     # arm depth at tip
PEAK_H = 0.375   # contact points the door sits on
PEAK_W = 0.75
PEAK_U = [SPINE + 3.0, SPINE + ARM - 1.0]  # peak positions (from back)

INNER = 12.0    # clear space between the two side panels
STR_H = 4.0     # stretcher height
TEN_H = 2.5     # tenon height
PROTRUDE = 1.5     # tenon sticks out past panel face
WEDGE_L, WEDGE_W0, WEDGE_W1 = 4.5, 0.5, 0.95
WEDGE_HOLE = 0.75  # hole width along tenon
DRAW_IN = 0.06    # hole starts this far inside panel so wedge pulls tight

D = SPINE + ARM
TOP = RAIL_H + (LEVELS - 1) * PITCH


def dogbone(corner, into_waste):
    """circle that lets a TOOL_R cutter reach a square inside corner"""
    dx, dy = into_waste
    n = math.hypot(dx, dy)
    c = (corner[0] + TOOL_R * dx / n, corner[1] + TOOL_R * dy / n)
    return Point(c).buffer(TOOL_R + 0.005, quad_segs=24)


def slot(cx, cy, w, h):
    """rectangular through-slot with dogbones, centered"""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    s = [box(x0, y0, x1, y1)]
    for (x, y, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)]:
        s.append(dogbone((x, y), (sx, sy)))
    return unary_union(s)


def top_edge_with_peaks(v, u_from, u_to):
    """points along a horizontal top edge going from u_from to u_to (decreasing u)"""
    pts = [(u_from, v)]
    for pu in sorted(PEAK_U, reverse=True):
        if u_to < pu < u_from:
            pts += [(pu + PEAK_W / 2, v), (pu, v + PEAK_H), (pu - PEAK_W / 2, v)]
    pts.append((u_to, v))
    return pts


def comb():
    """side panel in local coords: u = depth from back, v = height from floor"""
    pts = [(0, 0), (D, 0)]
    pts += top_edge_with_peaks(RAIL_H, D, SPINE)          # rail = level 1
    for k in range(1, LEVELS):
        v = RAIL_H + k * PITCH
        pts += [(SPINE, v - ARM_ROOT), (D, v - ARM_TIP)]
        last = k == LEVELS - 1
        pts += top_edge_with_peaks(v, D, 0 if last else SPINE)
    pts.append((0, 0))
    poly = Polygon(pts).buffer(0)
    mw, mh = T + CLR, TEN_H + CLR
    holes = [
        slot(SPINE / 2 - 0.25, STR_H / 2, mw, mh),          # back-bottom
        slot(D - 1.5, STR_H / 2, mw, mh),                    # front-bottom
        slot(SPINE / 2 - 0.25, TOP - 2.5, mw, mh),           # back-top
    ]
    return poly.difference(unary_union(holes))


LONG_LEN = 36.0   # overall length of the long stretcher set (sheet 3)


def stretcher(inner=None):
    if inner is None:
        inner = INNER
    INNER_ = inner
    lt = T + PROTRUDE
    L = INNER_ + 2 * lt
    return _stretcher(lt, L, INNER_)


def _stretcher(lt, L, INNER):
    y0, y1 = (STR_H - TEN_H) / 2, (STR_H + TEN_H) / 2
    p = unary_union([box(lt, 0, lt + INNER, STR_H), box(0, y0, L, y1)])
    cuts = []
    for xs, out in [(lt, -1), (lt + INNER, 1)]:          # shoulder dogbones
        cuts += [dogbone((xs, y1), (out, 1)), dogbone((xs, y0), (out, -1))]
    hh = T + 0.03
    for side in (-1, 1):                                   # wedge holes
        face = lt + INNER + T if side == 1 else lt - T
        hx0 = face - DRAW_IN if side == 1 else face + DRAW_IN - WEDGE_HOLE
        cuts.append(slot(hx0 + WEDGE_HOLE / 2, STR_H / 2, WEDGE_HOLE, hh))
    return p.difference(unary_union(cuts)), L


def wedge():
    return Polygon([(0, 0), (WEDGE_L, 0), (WEDGE_L, WEDGE_W1), (0, WEDGE_W0)])


def place_comb():
    # sheet X = height (v), sheet Y = depth (u)
    c = comb()
    c = affinity.affine_transform(c, [0, 1, 1, 0, MARGIN, MARGIN])
    return c


def build_sheets():
    c = place_comb()
    cy1 = c.bounds[3]
    s, L = stretcher()
    sy = cy1 + GAP
    sheets = []
    # sheet 1: comb + 2 stretchers + 2 spare wedges
    p1 = [c, affinity.translate(s, MARGIN, sy), affinity.translate(s, MARGIN + L + GAP, sy)]
    wx = MARGIN + 2 * (L + GAP)
    for r in range(2):
        p1.append(affinity.translate(wedge(), wx, sy + r * (WEDGE_W1 + GAP)))
    sheets.append(p1)
    # sheet 2: comb + 1 stretcher + 6 wedges
    p2 = [c, affinity.translate(s, MARGIN, sy)]
    for col in range(2):
        for r in range(3):
            p2.append(affinity.translate(wedge(), MARGIN + L + GAP + col * (WEDGE_L + GAP),
                                         sy + r * (WEDGE_W1 + GAP)))
    sheets.append(p2)
    # sheet 3: 3 long stretchers + 6 wedges
    long_inner = LONG_LEN - 2 * (T + PROTRUDE)
    ls, LL = stretcher(long_inner)
    p3 = [affinity.translate(ls, MARGIN, MARGIN + r * (STR_H + GAP)) for r in range(3)]
    for col in range(2):
        for r in range(3):
            p3.append(affinity.translate(wedge(), MARGIN + LL + GAP + col * (WEDGE_L + GAP),
                                         MARGIN + r * (WEDGE_W1 + GAP)))
    sheets.append(p3)
    return sheets


def check(parts, name):
    env = box(0, 0, SHEET_X, SHEET_Y)
    for p in parts:
        assert env.contains(p), f"{name}: part outside sheet {p.bounds}"
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            d = parts[i].distance(parts[j])
            assert d >= GAP - 1e-6, f"{name}: parts {i},{j} only {d:.3f} apart"
    b = unary_union(parts).bounds
    print(f"{name}: {len(parts)} parts, extents X {b[0]:.2f}-{b[2]:.2f}  Y {b[1]:.2f}-{b[3]:.2f}")


def write_dxf(parts, path):
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.IN
    doc.header["$INSUNITS"] = 1
    doc.header["$MEASUREMENT"] = 0
    for n, col in [("CUT_OUTSIDE", 5), ("CUT_INSIDE", 1), ("SHEET", 8)]:
        doc.layers.add(n, color=col)
    msp = doc.modelspace()
    msp.add_lwpolyline([(0, 0), (SHEET_X, 0), (SHEET_X, SHEET_Y), (0, SHEET_Y)],
                       close=True, dxfattribs={"layer": "SHEET"})
    for p in parts:
        msp.add_lwpolyline(list(p.exterior.coords)[:-1], close=True,
                           dxfattribs={"layer": "CUT_OUTSIDE"})
        for h in p.interiors:
            msp.add_lwpolyline(list(h.coords)[:-1], close=True,
                               dxfattribs={"layer": "CUT_INSIDE"})
    doc.saveas(path)


def preview(sheets, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(len(sheets), 1, figsize=(12, 7.75 * len(sheets)))
    for ax, parts, n in zip(axs, sheets, [f"Sheet {i}" for i in range(1, len(sheets) + 1)]):
        ax.add_patch(plt.Rectangle((0, 0), SHEET_X, SHEET_Y, fill=False, ec="0.6", ls="--"))
        for p in parts:
            x, y = p.exterior.xy
            ax.fill(x, y, fc="#e8d5b0", ec="#1f4e9c", lw=1)
            for h in p.interiors:
                x, y = h.xy
                ax.fill(x, y, fc="white", ec="#c0392b", lw=1)
        ax.set_aspect("equal")
        ax.set_xlim(-1, SHEET_X + 1)
        ax.set_ylim(-1, SHEET_Y + 1)
        ax.set_title(f"{n} - 48 x 30 (blue = outside profile, red = inside profile)")
        ax.grid(alpha=0.2)
    plt.tight_layout()
    plt.savefig(path, dpi=110)


if __name__ == "__main__":
    sheets = build_sheets()
    for i, parts in enumerate(sheets, 1):
        check(parts, f"Sheet {i}")
        write_dxf(parts, f"door_rack_sheet{i}.dxf")
    preview(sheets, "door_rack_preview.png")
    s, L = stretcher()
    print(f"stretcher length {L:.2f}, panel {D} deep x {TOP + PEAK_H:.3f} tall")
    ls, LL = stretcher(LONG_LEN - 2 * (T + PROTRUDE))
    print(f"long stretcher {LL:.2f}, clear between panels {LONG_LEN - 2*(T+PROTRUDE):.2f}")
