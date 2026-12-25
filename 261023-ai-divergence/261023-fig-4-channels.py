# Figure 4: AI brings dividends and disruptions, unevenly across countries
#
# UNDP, The Next Great Divergence. A schematic, without data.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 1900, 150, 200
PX = 72 / DPI
GAP_TITLE_UNIT, GAP_UNIT_EXPL, GAP_HEAD_PLOT, GAP_PLOT_CAP, GAP_CAP_MARK = 34, 22, 70, 70, 90
NAVY, RED, SKY, GOLD = "#0B2265", "#D0412F", "#5B8FCC", "#C9962B"
INK, GREY_TXT, LABEL, BAND = "#111111", "#555555", "#333333", "#E6EAF2"
T_TITLE, T_UNIT, T_SOFT = (17, 17, 17), (34, 34, 34), (95, 95, 95)
def _font(*names):
    # first font file found on this machine; matplotlib's own DejaVu Sans is the last resort, so the script always runs
    have = {os.path.basename(p).lower(): p for p in fm.findSystemFonts()}
    for n in names:
        if n.lower() in have:
            return have[n.lower()]
    return os.path.join(matplotlib.get_data_path(), "fonts", "ttf", names[-1])
F_REG = _font("LiberationSans-Regular.ttf", "Arial.ttf", "DejaVuSans.ttf")
F_BOLD = _font("LiberationSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf")
F_CAL = _font("Carlito-Regular.ttf", "Calibri.ttf", "DejaVuSans.ttf")
F_CALB = _font("Carlito-Bold.ttf", "Calibri Bold.ttf", "calibrib.ttf", "DejaVuSans-Bold.ttf")
for f in (F_REG, F_BOLD, F_CAL, F_CALB):
    fm.fontManager.addfont(f)
ARIAL, CALIBRI = (fm.FontProperties(fname=f).get_name() for f in (F_REG, F_CAL))
S_TICK, S_LABEL, S_VALUE, S_HEAD = 42 * PX, 46 * PX, 47 * PX, 54 * PX
plt.rcParams.update({"font.family": ARIAL, "font.size": S_TICK, "axes.unicode_minus": False,
                     "text.parse_math": False})

def style_axes(ax, yticks=False):
    ax.grid(False)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(INK); ax.spines["bottom"].set_linewidth(1.6)
    ax.tick_params(axis="x", direction="out", length=12, width=1.6, pad=10, colors=INK, labelsize=S_TICK)
    ax.tick_params(axis="y", length=0, pad=10, colors=LABEL, labelsize=S_TICK)
    if not yticks:
        ax.set_yticks([])

def zero_line(ax, x0=None, x1=None):
    lo, hi = ax.get_xlim()
    ax.plot([lo if x0 is None else x0, hi if x1 is None else x1], [0, 0], color=INK, lw=2.6,
            dashes=(1, 1.6), zorder=1)
    ax.set_xlim(lo, hi)

def _wrap(d, text, font, width):
    out = []
    for para in text.split("\n"):
        line = ""
        for w in para.split(" "):
            t = (line + " " + w).strip()
            if d.textlength(t, font=font) <= width or not line:
                line = t
            else:
                out.append(line); line = w
        out.append(line)
    return "\n".join(out)

def _block(d, text, font, ls, y, fill, x=M, draw=True):
    sp = (ls - 1) * font.size
    b = d.multiline_textbbox((0, 0), text, font=font, spacing=sp)
    if draw:
        d.multiline_text((x - b[0], y - b[1]), text, font=font, spacing=sp, fill=fill)
    return int(round(y + (b[3] - b[1])))

def _ink(im):
    return ImageChops.difference(im.convert("RGB"), Image.new("RGB", im.size, "white")).getbbox()

def compose(plot_fn, title, unit, caption, out, expl=None):
    canvas = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(canvas)
    ft, fu, fe = ImageFont.truetype(F_BOLD, 92), ImageFont.truetype(F_REG, 54), ImageFont.truetype(F_REG, 42)
    fc, fw = ImageFont.truetype(F_REG, 37), ImageFont.truetype(F_BOLD, 48)
    cw = W - 2 * M
    y = _block(d, _wrap(d, title, ft, cw), ft, 1.18, M, T_TITLE)
    y = _block(d, _wrap(d, unit, fu, cw), fu, 1.3, y + GAP_TITLE_UNIT, T_UNIT)
    if expl:
        y = _block(d, _wrap(d, expl, fe, cw), fe, 1.42, y + GAP_UNIT_EXPL, T_SOFT)
    mark = "Moving Frontiers"
    mb = d.textbbox((0, 0), mark, font=fw)
    cap = _wrap(d, caption, fc, cw - GAP_CAP_MARK - (mb[2] - mb[0]))
    ch = _block(d, cap, fc, 1.42, 0, T_SOFT, draw=False)
    cap_top = int(H - M - ch)
    _block(d, cap, fc, 1.42, cap_top, T_SOFT)
    d.text((int(W - M - mb[2]), int(H - M - mb[3])), mark, font=fw, fill=NAVY)
    top, th = y + GAP_HEAD_PLOT, cap_top - GAP_PLOT_CAP - (y + GAP_HEAD_PLOT)
    fw_in, fh_in = cw / DPI, th / DPI
    tmp = out + ".tmp.png"
    for _ in range(12):
        fig = plt.figure(figsize=(fw_in, fh_in), dpi=DPI)
        plot_fn(fig)
        fig.savefig(tmp, dpi=DPI, facecolor="white", bbox_inches="tight", pad_inches=0.05); plt.close(fig)
        im = Image.open(tmp).convert("RGB"); b = _ink(im)
        iw, ih = b[2] - b[0], b[3] - b[1]
        if 0 <= cw - iw <= 2 and 0 <= th - ih <= 8:
            break
        fw_in += (cw - 1 - iw) / DPI; fh_in += (th - 3 - ih) / DPI
    assert iw <= cw, "the plot must fit the text width"
    canvas.paste(im.crop(b), (M, top)); os.remove(tmp)
    canvas.save(out, dpi=(DPI, DPI))
    verify(out, top, ih, cap_top)

def verify(out, top, ih, cap_top):
    b = _ink(Image.open(out))
    assert b[0] == M and b[1] == M and b[3] == H - M and b[2] <= W - M, ("margins", b)
    assert 0 <= cap_top - (top + ih) - GAP_PLOT_CAP <= 8, ("plot to caption gap", cap_top - top - ih)

def write_csv(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)

HERE = os.path.dirname(os.path.abspath(__file__))
# ---- end house style -------------------------------------------------------
NAME = "261023-fig-4-channels"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

from matplotlib.patches import Rectangle, PathPatch
from matplotlib.path import Path
AREAS = ["People", "Economy", "Governance"]
OFF, LW, RAD = 13, 14, 60                              # half the distance between the two lines, line width and corner radius, in pixels

def route(ax, pts, c):
    """A line through the points with rounded corners."""
    V, C = [pts[0]], [Path.MOVETO]
    for a, p, b in zip(pts, pts[1:], pts[2:]):
        a, p, b = map(np.array, (a, p, b)); u, v = (a - p) / np.hypot(*(a - p)), (b - p) / np.hypot(*(b - p))
        V += [p + u * RAD, p, p + v * RAD]; C += [Path.LINETO, Path.CURVE3, Path.CURVE3]
    V.append(pts[-1]); C.append(Path.LINETO)
    ax.add_patch(PathPatch(Path(V, C), facecolor="none", edgecolor=c, lw=LW * PX, capstyle="butt", zorder=2))

def plot(fig):
    w, h = fig.get_size_inches() * DPI; ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, w); ax.set_ylim(h, 0); ax.axis("off")
    bw, gap = (w - 2 * 60) / 3, 60; cx = [bw / 2 + i * (bw + gap) for i in range(3)]; mid = w / 2
    key_h = 90; H2 = h - key_h; a1 = 120; b0, b1 = H2 * 0.40, H2 * 0.40 + 150; c0, c1 = H2 - 160, H2
    def box(x0, x1, y0, y1, s, fc, tc, size=S_HEAD):
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor=fc, edgecolor="none", zorder=3)); T(ax, (x0 + x1) / 2, (y0 + y1) / 2, s, tc, size, va="center_baseline", zorder=4)
    box(mid - 160, mid + 160, 0, a1, "AI", NAVY, "white", 64 * PX)
    for i, s in enumerate(AREAS): box(cx[i] - bw / 2, cx[i] + bw / 2, b0, b1, s, BAND, NAVY)
    box(mid - 560, mid + 560, c0, c1, "Uneven impacts across countries", BAND, INK)
    y1, y2 = (a1 + b0) / 2, (b1 + c0) / 2
    for s, c in ((-1, NAVY), (1, RED)):
        for d in (-1, 1):                              # d: left or right branch; navy runs on the outside
            k = -d * s * OFF; x = cx[1 + d]; top = mid + d * 62; foot = mid + d * 330
            route(ax, [(top + k, a1 - 2), (top + k, y1 + s * OFF), (x + k, y1 + s * OFF), (x + k, b0 + 2)], c)
            route(ax, [(x + k, b1 - 2), (x + k, y2 - s * OFF), (foot + k, y2 - s * OFF), (foot + k, c0 + 2)], c)
        ax.plot([mid + s * OFF] * 2, [a1 - 2, b0 + 2], color=c, lw=LW * PX, solid_capstyle="butt", zorder=2); ax.plot([mid + s * OFF] * 2, [b1 - 2, c0 + 2], color=c, lw=LW * PX, solid_capstyle="butt", zorder=2)
    x = mid - 330
    for s, c in (("Dividends", NAVY), ("Disruptions", RED)):
        ax.plot([x, x + 76], [h - 22] * 2, color=c, lw=LW * PX, solid_capstyle="butt"); T(ax, x + 96, h - 22, s, LABEL, 46 * PX, "left", "center_baseline", bold=False); x += 380

compose(plot, "AI brings dividends and disruptions, unevenly across countries", "How AI reaches people, the economy and governance",
        "Source: UNDP, The Next Great Divergence.\n"
        "movingfrontiers.substack.com/ai-divergence",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["from", "to", "line"], [[a, b, l] for x in AREAS for a, b in (("AI", x), (x, "Uneven impacts across countries")) for l in ("dividends", "disruptions")])
