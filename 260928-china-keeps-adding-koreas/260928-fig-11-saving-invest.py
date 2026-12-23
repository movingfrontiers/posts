# Figure 11: Gross national saving and total investment, China and the United States, 2000 to 2031
#
# IMF World Economic Outlook, April 2026 (NGSD_NGDP, NID_NGDP); projections from 2026. The gap between saving and investment equals the
# current account balance, up to the statistical discrepancy.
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
NAME = "260928-fig-11-saving-invest"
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
,china_saving,china_investment,china_ca,us_saving,us_investment,us_ca
2000,35.4,33.73,1.67,20.74,23.68,-3.92
2001,36.91,35.62,1.29,19.58,22.18,-3.72
2002,38.53,36.15,2.38,18.3,21.72,-4.17
2003,42.06,39.5,2.56,17.35,21.75,-4.56
2004,45.23,41.74,3.48,17.66,22.65,-5.2
2005,45.73,40.04,5.69,18.05,23.38,-5.75
2006,47.9,39.61,8.28,19.13,23.54,-5.91
2007,49.91,40.13,9.77,17.35,22.56,-5.09
2008,51.12,42.09,9.03,14.98,21.04,-4.72
2009,49.74,45.04,4.7,13.8,17.77,-2.62
2010,50.38,46.5,3.87,15.29,18.67,-2.87
2011,48.34,46.56,1.78,16.24,19.03,-2.92
2012,48.25,45.77,2.48,18.29,19.95,-2.57
2013,47.25,45.74,1.51,18.48,20.38,-2.01
2014,47.4,45.2,2.21,19.57,20.9,-2.1
2015,45.23,42.64,2.59,19.61,21.42,-2.23
2016,43.84,42.17,1.67,18.47,20.89,-2.11
2017,44.18,42.67,1.51,18.88,21.16,-1.87
2018,43.6,43.43,0.17,19.13,21.57,-2.12
2019,43.34,42.63,0.7,19.33,21.67,-2.05
2020,43.92,42.27,1.65,18.23,21.44,-2.78
2021,44.65,42.71,1.94,17.58,21.41,-3.62
2022,44.79,42.38,2.42,18.19,22.03,-3.81
2023,42.56,41.13,1.43,17.03,21.57,-3.34
2024,42.84,40.61,2.24,16.49,21.53,-4.05
2025,42.52,38.8,3.72,16.8,21.36,-3.63
2026,42.31,38.83,3.48,17.7,21.4,-3.7
2027,42.09,38.82,3.27,17.86,21.49,-3.63
2028,42.27,39.29,2.98,17.79,21.35,-3.57
2029,42.51,39.59,2.91,17.55,21.16,-3.62
2030,42.5,39.62,2.88,17.41,20.96,-3.55
2031,42.46,39.61,2.84,17.23,20.78,-3.56
"""
ROWS = list(csv.DictReader(CSV.splitlines())); X = np.array([int(r[""]) for r in ROWS]); D = {c: np.array([float(r[c]) for r in ROWS]) for c in ROWS[0] if c}

def frame(ax, lo, hi, ticks, y_note):
    style_axes(ax, yticks=True); ax.fill_between([2025.5, 2031], lo, hi, color=BAND, lw=0, zorder=0); T(ax, 2025.9, y_note, "IMF projection", LABEL, 40 * PX, "left", "top", bold=False)
    ax.set_xlim(2000, 2031); ax.set_ylim(lo, hi); ax.set_yticks(ticks); ax.set_xticks([2000, 2005, 2010, 2015, 2020, 2025, 2030])

def ends(ax, items, gap, x=2031.6):
    items = sorted(items, key=lambda t: -t[0])
    for (v, s, c), y in zip(items, spread([t[0] for t in items], gap)): T(ax, x, y, s, c, ha="left", linespacing=1.0)

def plot(fig):
    ax = fig.add_subplot(111); frame(ax, 10, 55, [10, 20, 30, 40, 50], 54.6)
    for c, col in (("china", RED), ("us", NAVY)):
        s, i = D[c + "_saving"], D[c + "_investment"]; ax.fill_between(X, s, i, where=(s >= i) if c == "china" else (i >= s), interpolate=True, color=col, alpha=0.16, lw=0, zorder=1)
        ax.plot(X, s, color=col, lw=5.5, solid_capstyle="round", zorder=4); ax.plot(X, i, color=col, lw=4, dashes=(2.2, 1.2), zorder=3)
    ends(ax, [(D["china_saving"][-1], "China,\nsaving", RED), (D["china_investment"][-1], "China,\ninvestment", RED), (D["us_investment"][-1], "US,\ninvestment", NAVY), (D["us_saving"][-1], "US,\nsaving", NAVY)], 5.8)
    T(ax, 2012.2, 50.6, "China's surplus", RED, ha="left"); T(ax, 2014.6, 14.4, "US deficit", NAVY)

compose(plot, "China saves more than it invests, the United States invests more than it saves", "Gross national saving and total investment, percent of GDP, 2000 to 2031",
        "Source: IMF, World Economic Outlook, April 2026.\n"
        "Note: The gap between saving and investment equals the current account balance, up to the statistical discrepancy.\n"
        "Read more: movingfrontiers.substack.com/a-bigger-china",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
