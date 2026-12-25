# Figure 8b: Living standards in the ten most populous upper-middle-income countries, 2025
#
# World Bank PIP 1000-bin lined-up distributions (March 2026 vintage, 2021 PPP) and World Bank income classifications (OGHIST, July 2026).
# Standards are separated by the typicality lines of $3.80, $9.21 and $26.86 per person per day, where the welfare curve of one income
# group's population stops being the highest and the next takes over.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2447, 150, 200
PX = 72 / DPI
GAP_TITLE_UNIT, GAP_UNIT_EXPL, GAP_HEAD_PLOT, GAP_PLOT_CAP, GAP_CAP_MARK = 34, 22, 70, 70, 90
NAVY, RED, SKY, GOLD = "#0B2265", "#D0412F", "#5B8FCC", "#C9962B"
GREEN, ORANGE = "#00897B", "#F9A825"          # upper-middle and lower-middle income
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
NAME = "260914-fig-8b-upper-middle"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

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
code,economy,group,wtype,pop_m,at_L,at_LM,at_UM,at_H,median
TUR,Türkiye,UM,i,85.7,0.0027,0.0453,0.3936,0.5583,29.72
BRA,Brazil,UM,i,212.8,0.0491,0.1844,0.4745,0.2921,17.26
THA,Thailand,UM,c,71.6,0.001,0.1559,0.6433,0.1998,15.93
CHN,China,UM,c,1405.8,0.0004,0.1957,0.6113,0.1926,15.47
VNM,Viet Nam,UM,c,101.6,0.024,0.1881,0.6265,0.1615,14.91
MEX,Mexico,UM,i,131.9,0.0311,0.2275,0.5477,0.1937,14.32
IRN,Iran,UM,c,92.4,0.0542,0.37,0.5096,0.0663,10.27
IDN,Indonesia,UM,c,285.7,0.1155,0.5998,0.2604,0.0243,6.66
ZAF,South Africa,UM,c,64.7,0.2629,0.3728,0.2568,0.1075,6.52
PHL,Philippines,UM,c,116.8,0.1964,0.5626,0.2241,0.0169,6.04
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
STD = [("at_L", "Low", RED), ("at_LM", "Lower-middle", ORANGE), ("at_UM", "Upper-middle", GREEN), ("at_H", "High", NAVY)]

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True); n = len(ROWS); ax.set_xlim(0, 104.5); ax.set_ylim(-0.55, n - 0.45)
    for y, r in zip(range(n - 1, -1, -1), ROWS):
        left = 0.0
        for c, _, col in STD:
            v = 100 * float(r[c]); ax.barh(y, v, 0.74, left=left, color=col, lw=0, zorder=3)
            if v >= 6: T(ax, left + v / 2, y, f"{v:.0f}", "white", 50 * PX, va="center_baseline", zorder=4)
            left += v
        T(ax, 103, y, r["wtype"], LABEL, 44 * PX, va="center_baseline", bold=False)
    T(ax, 103, n - 0.42, "Survey", LABEL, 40 * PX, va="bottom", bold=False)
    ax.set_yticks(range(n - 1, -1, -1)); ax.set_yticklabels([f"{r['economy']}\n{float(r['pop_m']):,.0f} million" for r in ROWS], fontsize=S_TICK, linespacing=1.08)
    ax.set_xticks(range(0, 101, 20)); ax.spines["bottom"].set_bounds(0, 100); key(ax, [(l, c, "s") for _, l, c in STD], y=1.035)

compose(plot, "Living standards among ten most populous upper-middle-income countries", "Percent of the population living at each standard, 2025",
        "Source: World Bank Poverty and Inequality Platform and income classifications.\n"
        "Note: Sorted by median welfare. The survey measures income (i) or consumption (c); n marks no survey (imputed). Standards are separated by the typicality lines of $3.80, $9.21 and $26.86 a day (2021 PPP).\n"
        "movingfrontiers.substack.com/world-bank-income-classification-living-standards",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
