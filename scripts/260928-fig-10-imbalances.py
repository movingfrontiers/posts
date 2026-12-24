# Figure 10: Current account balances, percent of world GDP, 2000 to 2031
#
# IMF World Economic Outlook, April 2026 (BCA, NGDPD); projections from 2026. Other East Asia is Japan, Korea, Taiwan, Singapore and Hong
# Kong; the rest of the world is every other economy and includes the global statistical discrepancy.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2270, 150, 200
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
NAME = "260928-fig-10-imbalances"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def spread(vals, gap):
    """Move label positions apart until neighbours are at least `gap` apart, keeping their order (high to low)."""
    p = list(vals)
    for _ in range(600):
        moved = False
        for i in range(len(p) - 1):
            d = gap - (p[i] - p[i + 1])
            if d > 1e-9:
                p[i] += d / 2; p[i + 1] -= d / 2; moved = True
        if not moved:
            break
    return p

def key(ax, items, y=1.04, size=42, step=44, x0=0.0, up=None):
    """One row of colour keys above the plot, laid out in pixels (up: pixels above the axes). Items are (label, colour, mark); mark is s, o, l, t, d or D."""
    fig = ax.figure; fig.canvas.draw(); box = ax.get_window_extent(); r = fig.canvas.get_renderer()
    y = y if up is None else 1 + up / box.height
    x = x0 * box.width; tr = ax.transAxes; X = lambda p: p / box.width
    for lab, col, mark in items:
        if mark == "s":
            ax.add_patch(plt.Rectangle((X(x), y - 13 / box.height), X(26), 26 / box.height, transform=tr, facecolor=col,
                                       edgecolor="none", clip_on=False)); x += 37
        elif mark in "ltd":
            ax.plot([X(x), X(x + 62)], [y, y], transform=tr, color=col, lw=2 if mark == "t" else 5, clip_on=False, solid_capstyle="butt",
                    dashes=(1.6, 1.0) if mark == "d" else (None, None)); x += 76
        else:
            ax.plot(X(x + 13), y, mark, transform=tr, mfc=col, mec=INK if mark == "D" else "none", ms=9, clip_on=False); x += 37
        t = ax.text(X(x), y, lab, transform=tr, color=LABEL, fontfamily=CALIBRI, fontsize=size * PX, ha="left", va="center_baseline")
        x = t.get_window_extent(r).x1 - box.x0 + step

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
,china,other_east_asia,germany_netherlands,rest_of_world,us
2000,0.059,0.487,-0.066,0.361,-1.17
2001,0.051,0.378,0.019,0.286,-1.156
2002,0.101,0.468,0.148,0.304,-1.297
2003,0.109,0.558,0.172,0.406,-1.323
2004,0.155,0.603,0.403,0.47,-1.431
2005,0.275,0.516,0.374,0.643,-1.556
2006,0.444,0.506,0.454,0.718,-1.565
2007,0.599,0.562,0.471,0.238,-1.25
2008,0.65,0.357,0.388,0.083,-1.076
2009,0.397,0.443,0.376,-0.129,-0.619
2010,0.354,0.531,0.378,-0.001,-0.644
2011,0.183,0.349,0.409,0.22,-0.611
2012,0.283,0.273,0.424,0.164,-0.55
2013,0.189,0.288,0.416,0.258,-0.434
2014,0.293,0.3,0.453,0.128,-0.46
2015,0.386,0.503,0.415,-0.322,-0.538
2016,0.248,0.567,0.482,-0.214,-0.513
2017,0.23,0.538,0.453,-0.086,-0.448
2018,0.028,0.458,0.486,0.092,-0.504
2019,0.116,0.431,0.424,0.066,-0.5
2020,0.289,0.476,0.35,0.015,-0.689
2021,0.359,0.534,0.416,0.425,-0.872
2022,0.432,0.339,0.225,0.443,-0.967
2023,0.246,0.383,0.335,0.285,-0.865
2024,0.38,0.497,0.343,0.374,-1.062
2025,0.617,0.551,0.288,0.151,-0.944
2026,0.574,0.489,0.269,0.093,-0.95
2027,0.543,0.488,0.263,0.065,-0.931
2028,0.502,0.481,0.259,0.072,-0.906
2029,0.497,0.476,0.256,0.073,-0.91
2030,0.495,0.47,0.251,0.07,-0.884
2031,0.494,0.461,0.246,0.045,-0.877
"""
ROWS = list(csv.DictReader(CSV.splitlines())); X = np.array([int(r[""]) for r in ROWS]); D = {c: np.array([float(r[c]) for r in ROWS]) for c in ROWS[0] if c}

def frame(ax, lo, hi, ticks, y_note):
    style_axes(ax, yticks=True); ax.fill_between([2025.5, 2031], lo, hi, color=BAND, lw=0, zorder=0); T(ax, 2025.9, y_note, "IMF projection", LABEL, 40 * PX, "left", "top", bold=False)
    ax.set_xlim(2000, 2031); ax.set_ylim(lo, hi); ax.set_yticks(ticks); ax.set_xticks([2000, 2005, 2010, 2015, 2020, 2025, 2030])

def ends(ax, items, gap, x=2031.6):
    items = sorted(items, key=lambda t: -t[0])
    for (v, s, c), y in zip(items, spread([t[0] for t in items], gap)): T(ax, x, y, s, c, ha="left", linespacing=1.0)
SER = [("china", "China", RED), ("other_east_asia", "Other East Asia", GOLD), ("germany_netherlands", "Germany and Netherlands", SKY), ("rest_of_world", "Rest of the world", "#C4C8CF"), ("us", "United States", NAVY)]

def plot(fig):
    ax = fig.add_subplot(111); frame(ax, -1.7, 2.3, [-1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2], 2.27); up, dn = np.zeros(len(X)), np.zeros(len(X))
    for c, _, col in SER:
        v = D[c]; b = np.where(v >= 0, up, dn); ax.bar(X, v, 0.76, bottom=b, color=col, lw=0, zorder=3); up, dn = np.where(v >= 0, up + v, up), np.where(v < 0, dn + v, dn)
    zero_line(ax); ax.set_xlim(1999.4, 2031.6); key(ax, [(lab, col, "s") for _, lab, col in SER], up=56)

compose(plot, "China's surplus is one side of a global imbalance centred on the United States", "Current account balances, percent of world GDP, 2000 to 2031",
        "Source: IMF, World Economic Outlook, April 2026.\n"
        "Note: Other East Asia is Japan, Korea, Taiwan, Singapore and Hong Kong. The rest of the world includes the statistical discrepancy.\n"
        "Read more: movingfrontiers.substack.com/a-bigger-china",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
