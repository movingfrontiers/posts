# Figure 12: Consumption and investment in China, with consumption in the United States, 2000 to 2031
#
# IMF World Economic Outlook, April 2026 (NID_NGDP, BCA_NGDPD); projections from 2026; author's calculation. Consumption, private and
# public, is implied as GDP minus investment minus the current account balance.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 1980, 150, 200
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
NAME = "260928-fig-12-consumption"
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

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
,china_consumption,china_investment,us_consumption
2000,64.6,33.73,80.24
2001,63.09,35.62,81.54
2002,61.47,36.15,82.45
2003,57.94,39.5,82.81
2004,54.78,41.74,82.55
2005,54.27,40.04,82.37
2006,52.11,39.61,82.37
2007,50.1,40.13,82.53
2008,48.88,42.09,83.68
2009,50.26,45.04,84.85
2010,49.63,46.5,84.2
2011,51.66,46.56,83.89
2012,51.75,45.77,82.62
2013,52.75,45.74,81.63
2014,52.59,45.2,81.2
2015,54.77,42.64,80.81
2016,56.16,42.17,81.22
2017,55.82,42.67,80.71
2018,56.4,43.43,80.55
2019,56.67,42.63,80.38
2020,56.08,42.27,81.34
2021,55.35,42.71,82.21
2022,55.2,42.38,81.78
2023,57.44,41.13,81.77
2024,57.15,40.61,82.52
2025,57.48,38.8,82.27
2026,57.69,38.83,82.3
2027,57.91,38.82,82.14
2028,57.73,39.29,82.22
2029,57.5,39.59,82.46
2030,57.5,39.62,82.59
2031,57.55,39.61,82.78
"""
ROWS = list(csv.DictReader(CSV.splitlines())); X = np.array([int(r[""]) for r in ROWS]); D = {c: np.array([float(r[c]) for r in ROWS]) for c in ROWS[0] if c}

def frame(ax, lo, hi, ticks, y_note):
    style_axes(ax, yticks=True); ax.fill_between([2025.5, 2031], lo, hi, color=BAND, lw=0, zorder=0); T(ax, 2025.9, y_note, "IMF projection", LABEL, 40 * PX, "left", "top", bold=False)
    ax.set_xlim(2000, 2031); ax.set_ylim(lo, hi); ax.set_yticks(ticks); ax.set_xticks([2000, 2005, 2010, 2015, 2020, 2025, 2030])

def ends(ax, items, gap, x=2031.6):
    items = sorted(items, key=lambda t: -t[0])
    for (v, s, c), y in zip(items, spread([t[0] for t in items], gap)): T(ax, x, y, s, c, ha="left", linespacing=1.0)

def plot(fig):
    ax = fig.add_subplot(111); frame(ax, 28, 91, range(30, 91, 10), 90.5)
    ax.plot(X, D["us_consumption"], color=NAVY, lw=4, dashes=(2.2, 1.2), zorder=3)
    for c, col, tc, up in (("china_consumption", RED, RED, 1), ("china_investment", GOLD, "#8A6612", -1)):
        ax.plot(X, D[c], color=col, lw=5.5, solid_capstyle="round", zorder=4)
        for y in (2010, 2025): v = D[c][X == y][0]; ax.plot(y, v, "o", color=col, ms=15, zorder=5); T(ax, y, v + 2.2 * up, f"{v:.0f}", tc, S_HEAD, va="bottom" if up > 0 else "top")
    ends(ax, [(D["us_consumption"][-1], "US,\nconsumption", NAVY), (D["china_consumption"][-1], "China,\nconsumption", RED), (D["china_investment"][-1], "China,\ninvestment", "#8A6612")], 7)

compose(plot, "China's consumption share has risen by seven points since 2010, and still sits far below the US", "Consumption and investment, percent of GDP, 2000 to 2031",
        "Source: IMF, World Economic Outlook, April 2026; author's calculations.\n"
        "Note: Consumption, private and public, is GDP less investment and the current account balance. It also absorbs net income from abroad and is within about a point of the national accounts.\n"
        "Read more: movingfrontiers.substack.com/a-bigger-china",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
