# Figure 8: The middle of the classification is emptying out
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

W, H, M, DPI = 2160, 1870, 150, 200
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
NAME = "260810-fig-8-middle-empty"
def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
# chart,"The middle of the classification is emptying out (middle-income economies, counts and shares)"
# source,World Bank OGHIST (1 July 2026) Country Analytical History with WDI GNI per capita (Atlas method); author's calculations.
# method,"Classifications actual through 2025, projected from 2026. GNI per capita grows at each economy's median annual rate over the decade to 2025, floored at the 1.244 percent threshold drift so no economy is downgraded, capped at the 90th percentile of decade medians within its own 2025 income group; 15 economies without a usable growth record held at their 2025 class. All three thresholds rise 1.244 percent a year, the median annual increase in the published thresholds over the same decade."
# note,"Counts of economies, not people. Middle income is the lower-middle and upper-middle groups combined."
# note,"Counts peak 1992; shares peak 1992. Both peaks reflect the post-Soviet entrants, which arrived mostly as lower-middle income."
# note,"Shares are of all economies classified that year, a denominator that rises from 166 in 1987 to 218 from 2025 on."
# levels are millions of people or a count of economies; shares are percent

year,middle_income_economies,all_classified_economies,middle_income_share_of_classified_percent,labelled_on_counts_panel,labelled_on_shares_panel,peak_counts_panel,peak_shares_panel
1987,76,166,45.7831,yes,yes,,
1988,78,167,46.7066,,,,
1989,77,170,45.2941,,,,
1990,89,180,49.4444,,,,
1991,104,197,52.7919,,,,
1992,110,204,53.9216,yes,yes,yes,yes
1993,106,205,51.7073,,,,
1994,97,206,47.0874,,,,
1995,94,206,45.6311,,,,
1996,94,207,45.4106,,,,
1997,95,207,45.8937,,,,
1998,93,207,44.9275,,,,
1999,93,207,44.9275,,,,
2000,92,208,44.2308,,,,
2001,90,209,43.0622,,,,
2002,88,209,42.1053,,,,
2003,93,209,44.4976,,,,
2004,94,209,44.9761,,,,
2005,98,209,46.89,,,,
2006,96,210,45.7143,,,,
2007,95,210,45.2381,,,,
2008,101,211,47.8673,,,,
2009,104,214,48.5981,,,,
2010,110,216,50.9259,,,,
2011,108,215,50.2326,,,,
2012,103,215,47.907,,,,
2013,105,215,48.8372,,,,
2014,104,215,48.3721,,,,
2015,108,218,49.5413,,,,
2016,109,218,50.0,,,,
2017,103,218,47.2477,,,,
2018,107,218,49.0826,,,,
2019,106,218,48.6239,,,,
2020,110,217,50.6912,,,,
2021,108,217,49.7696,,,,
2022,108,217,49.7696,,,,
2023,105,217,48.3871,,,,
2024,104,216,48.1481,,,,
2025,106,218,48.6239,yes,yes,,
2026,101,218,46.3303,,,,
2027,100,218,45.8716,,,,
2028,99,218,45.4128,,,,
2029,99,218,45.4128,,,,
2030,98,218,44.9541,,,,
2031,98,218,44.9541,,,,
2032,96,218,44.0367,,,,
2033,92,218,42.2018,,,,
2034,89,218,40.8257,,,,
2035,89,218,40.8257,,,,
2036,89,218,40.8257,,,,
2037,89,218,40.8257,,,,
2038,88,218,40.367,,,,
2039,87,218,39.9083,,,,
2040,86,218,39.4495,,,,
2041,87,218,39.9083,,,,
2042,87,218,39.9083,,,,
2043,86,218,39.4495,,,,
2044,83,218,38.0734,,,,
2045,82,218,37.6147,,,,
2046,80,218,36.6972,,,,
2047,80,218,36.6972,,,,
2048,79,218,36.2385,,,,
2049,78,218,35.7798,,,,
2050,78,218,35.7798,yes,yes,,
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
    N = [("m", 1987, 1, -26), ("m", 1992, 30, 22), ("m", 2025, 0, 26), ("m", 2050, -1, -26)]
    panel(a, "Number of economies", {"m": ("middle_income_economies", 1, ORANGE, DARK)}, lambda v: f"{v:.0f}", 145, N, [("m", 1992)])
    panel(b, "Percent of classified economies", {"m": ("middle_income_share_of_classified_percent", 1, ORANGE, DARK)}, lambda v: f"{v:.0f}%", 71,
          N, [("m", 1992)])

compose(plot, "The middle of the classification is emptying out", "Lower-middle- and upper-middle-income economies combined",
        "Source: World Bank OGHIST and WDI, July 2026 release.\n"
        "Note: Projections extend each economy's median growth in GNI per capita over the decade to 2025, with thresholds rising 1.244 percent a "
        "year. The number of classified economies rises from 166 in 1987 to 218 in 2025.\n"
        "movingfrontiers.substack.com/retire-the-middle-income-trap",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
