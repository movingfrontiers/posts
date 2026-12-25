# Figure 9: How many economies sit in each income group
#
# Frozen vintage, nothing is read from disk or the network. Sources and method are in the comment lines of the data below.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 1781, 150, 200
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
NAME = "260810-fig-9-econ-by-group"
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
# chart,"How many economies sit in each income group (economies by group, counts and shares)"
# source,World Bank OGHIST (1 July 2026) Country Analytical History with WDI GNI per capita (Atlas method); author's calculations.
# method,"Classifications actual through 2025, projected from 2026. GNI per capita grows at each economy's median annual rate over the decade to 2025, floored at the 1.244 percent threshold drift so no economy is downgraded, capped at the 90th percentile of decade medians within its own 2025 income group; 15 economies without a usable growth record held at their 2025 class. All three thresholds rise 1.244 percent a year, the median annual increase in the published thresholds over the same decade."
# note,"Counts of economies, not people. Middle income is the lower-middle and upper-middle groups combined."
# note,The three counts sum to all classified economies in every year.
# note,"Values for 1987, 2025 and 2050 are labelled on the chart."
# levels are millions of people or a count of economies; shares are percent

year,low_income_economies,middle_income_economies,high_income_economies,all_classified_economies,low_income_share_of_classified_percent,middle_income_share_of_classified_percent,high_income_share_of_classified_percent,labelled_year
1987,49,76,41,166,29.5181,45.7831,24.6988,yes
1988,48,78,41,167,28.7425,46.7066,24.5509,
1989,49,77,44,170,28.8235,45.2941,25.8824,
1990,51,89,40,180,28.3333,49.4444,22.2222,
1991,54,104,39,197,27.4112,52.7919,19.797,
1992,55,110,39,204,26.9608,53.9216,19.1176,
1993,59,106,40,205,28.7805,51.7073,19.5122,
1994,64,97,45,206,31.068,47.0874,21.8447,
1995,63,94,49,206,30.5825,45.6311,23.7864,
1996,63,94,50,207,30.4348,45.4106,24.1546,
1997,61,95,51,207,29.4686,45.8937,24.6377,
1998,63,93,51,207,30.4348,44.9275,24.6377,
1999,64,93,50,207,30.9179,44.9275,24.1546,
2000,63,92,53,208,30.2885,44.2308,25.4808,
2001,66,90,53,209,31.5789,43.0622,25.3589,
2002,64,88,57,209,30.622,42.1053,27.2727,
2003,61,93,55,209,29.1866,44.4976,26.3158,
2004,59,94,56,209,28.2297,44.9761,26.7943,
2005,54,98,57,209,25.8373,46.89,27.2727,
2006,53,96,61,210,25.2381,45.7143,29.0476,
2007,49,95,66,210,23.3333,45.2381,31.4286,
2008,43,101,67,211,20.3791,47.8673,31.7536,
2009,40,104,70,214,18.6916,48.5981,32.7103,
2010,35,110,71,216,16.2037,50.9259,32.8704,
2011,36,108,71,215,16.7442,50.2326,33.0233,
2012,36,103,76,215,16.7442,47.907,35.3488,
2013,34,105,76,215,15.814,48.8372,35.3488,
2014,31,104,80,215,14.4186,48.3721,37.2093,
2015,31,108,79,218,14.2202,49.5413,36.2385,
2016,31,109,78,218,14.2202,50.0,35.7798,
2017,34,103,81,218,15.5963,47.2477,37.156,
2018,31,107,80,218,14.2202,49.0826,36.6972,
2019,29,106,83,218,13.3028,48.6239,38.0734,
2020,27,110,80,217,12.4424,50.6912,36.8664,
2021,28,108,81,217,12.9032,49.7696,37.3272,
2022,26,108,83,217,11.9816,49.7696,38.2488,
2023,26,105,86,217,11.9816,48.3871,39.6313,
2024,25,104,87,216,11.5741,48.1481,40.2778,
2025,25,106,87,218,11.4679,48.6239,39.9083,yes
2026,24,101,93,218,11.0092,46.3303,42.6606,
2027,21,100,97,218,9.633,45.8716,44.4954,
2028,21,99,98,218,9.633,45.4128,44.9541,
2029,20,99,99,218,9.1743,45.4128,45.4128,
2030,20,98,100,218,9.1743,44.9541,45.8716,
2031,19,98,101,218,8.7156,44.9541,46.3303,
2032,19,96,103,218,8.7156,44.0367,47.2477,
2033,19,92,107,218,8.7156,42.2018,49.0826,
2034,19,89,110,218,8.7156,40.8257,50.4587,
2035,19,89,110,218,8.7156,40.8257,50.4587,
2036,19,89,110,218,8.7156,40.8257,50.4587,
2037,19,89,110,218,8.7156,40.8257,50.4587,
2038,19,88,111,218,8.7156,40.367,50.9174,
2039,18,87,113,218,8.2569,39.9083,51.8349,
2040,18,86,114,218,8.2569,39.4495,52.2936,
2041,17,87,114,218,7.7982,39.9083,52.2936,
2042,17,87,114,218,7.7982,39.9083,52.2936,
2043,17,86,115,218,7.7982,39.4495,52.7523,
2044,16,83,119,218,7.3394,38.0734,54.5872,
2045,16,82,120,218,7.3394,37.6147,55.0459,
2046,16,80,122,218,7.3394,36.6972,55.9633,
2047,16,80,122,218,7.3394,36.6972,55.9633,
2048,16,79,123,218,7.3394,36.2385,56.422,
2049,16,78,124,218,7.3394,35.7798,56.8807,
2050,16,78,124,218,7.3394,35.7798,56.8807,yes
"""
ROWS = list(csv.DictReader(l for l in CSV.splitlines() if l and not l.startswith("#")))
X = np.array([int(r["year"]) for r in ROWS])

def panel(ax, title, series, fmt, ylim, notes, peaks=()):
    """Actual values to 2025 solid, projections dashed. A note is (series, year, dx, dy) with the label's offset in pixels."""
    style_axes(ax)
    ax.fill_between([2025.5, 2050], 0, ylim, color=BAND, lw=0, zorder=0)
    ax.text(2026.7, ylim * 0.985, "Projected", color=LABEL, fontfamily=CALIBRI, fontsize=40 * PX, ha="left", va="top")
    for name, (col, scale, c, tc) in series.items():
        v = np.array([float(r[col]) * scale for r in ROWS]); a, p = X <= 2025, X >= 2025
        ax.plot(X[p], v[p], color=c, lw=4.5, dashes=(2.2, 1.2), zorder=3)
        ax.plot(X[a], v[a], color=c, lw=5.5, solid_capstyle="round", zorder=4)
        for n, year, dx, dy in notes:
            if n != name: continue
            y = v[X == year][0]; ring = (name, year) in peaks
            ax.plot(year, y, "o", mfc="white" if ring else c, mec=c, mew=4 if ring else 0, ms=17 if ring else 12, zorder=6, clip_on=False)
            ax.annotate((f"Peak {year}\n" if ring else "") + fmt(y), (year, y), xytext=(dx * PX, dy * PX), textcoords="offset points",
                        ha="right" if dx < 0 else "left" if dx > 0 else "center", va="bottom" if dy > 20 else "top" if dy < -20 else "center",
                        color=tc, fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE, linespacing=1.0, zorder=7)
    ax.set_xlim(1986, 2051); ax.set_ylim(0, ylim); ax.set_xticks([1990, 2010, 2030, 2050])
    ax.text(0, 1.04, title, transform=ax.transAxes, color=INK, fontfamily=ARIAL, fontweight="bold", fontsize=46 * PX, ha="left", va="bottom")
DARK = "#B8860B"                             # a darker shade, for type on white
def plot(fig):
    a, b = fig.subplots(1, 2, gridspec_kw=dict(left=0, right=1, bottom=0, top=1, wspace=0.11))
    S = lambda c: {"l": ("low_" + c, 1, RED, RED), "m": ("middle_" + c, 1, ORANGE, DARK), "h": ("high_" + c, 1, NAVY, NAVY)}
    N = [("l", 1987, 1, 24), ("h", 1987, 1, -60), ("l", 2025, 40, 22), ("m", 2025, -14, 24), ("h", 2025, 16, -24),
         ("l", 2050, -1, 24), ("m", 2050, -1, -26), ("h", 2050, -1, 24)]
    panel(a, "Number of economies", S("income_economies"), lambda v: f"{v:.0f}", 145, N + [("m", 1987, 44, -8)])
    panel(b, "Percent of classified economies", S("income_share_of_classified_percent"), lambda v: f"{v:.0f}%", 71, N + [("m", 1987, 1, -24)])
    key(a, [("Low income", RED, "l"), ("Middle income", ORANGE, "l"), ("High income", NAVY, "l")], up=130)

compose(plot, "How many economies per income group", "Economies in each broad income group",
        "Source: World Bank OGHIST and WDI, July 2026 release.\n"
        "Note: Projections extend each economy's median growth in GNI per capita over the decade to 2025, with thresholds rising 1.244 percent a "
        "year. The number of classified economies rises from 166 in 1987 to 218 in 2025.\n"
        "movingfrontiers.substack.com/retire-the-middle-income-trap",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
