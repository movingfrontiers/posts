# Figure 6: The world reached Peak Middle Income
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

W, H, M, DPI = 2160, 1791, 150, 200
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
NAME = "260810-fig-6-peak-middle"
def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
# chart,"The world has reached Peak Middle Income (middle-income population, levels and shares)"
# source,World Bank OGHIST (1 July 2026) Country Analytical History with WDI GNI per capita (Atlas method) and population (SP.POP.TOTL) to 2025; UN World Population Prospects 2024 medium variant from 2026; author's calculations.
# method,"Classifications actual through 2025, projected from 2026. GNI per capita grows at each economy's median annual rate over the decade to 2025, floored at the 1.244 percent threshold drift so no economy is downgraded, capped at the 90th percentile of decade medians within its own 2025 income group; 15 economies without a usable growth record held at their 2025 class. All three thresholds rise 1.244 percent a year, the median annual increase in the published thresholds over the same decade."
# note,Middle income is the lower-middle and upper-middle groups combined.
# note,"Levels peak 2025; shares peak 2016. The 2025 levels figure is a nowcast, since population for 2025 is a projection."
# note,"Shares are of total world population, so they include the small share in economies the World Bank does not classify."
# levels are millions of people or a count of economies; shares are percent

year,middle_income_population_millions,world_population_millions,middle_income_share_of_world_percent,labelled_on_levels_panel,labelled_on_shares_panel,peak_levels_panel,peak_shares_panel
1987,1035.2595,5026.7704,20.5949,yes,yes,,
1988,1067.7698,5116.8988,20.8675,,,,
1989,1097.5137,5207.3784,21.0761,,,,
1990,1410.6649,5298.962,26.6215,,,,
1991,1403.8427,5388.2033,26.054,,,,
1992,1418.7917,5476.8229,25.9054,,,,
1993,1600.1563,5564.4591,28.7567,,,,
1994,1577.1306,5650.5344,27.9112,,,,
1995,1605.9527,5736.2051,27.9968,,,,
1996,1618.6478,5822.3279,27.8007,,,,
1997,2879.0806,5908.1803,48.7304,,,,
1998,1489.2354,5993.7308,24.8466,,,,
1999,2687.5661,6078.0698,44.2174,,,,
2000,2718.7111,6161.5285,44.124,,,,
2001,2691.1377,6244.7397,43.0945,,,,
2002,2762.6603,6327.1713,43.6634,,,,
2003,3023.8421,6409.3524,47.1786,,,,
2004,3050.6476,6492.3546,46.9883,,,,
2005,3108.3866,6575.41,47.2729,,,,
2006,3121.4949,6659.536,46.8726,,,,
2007,4355.8393,6744.0495,64.5879,,,,
2008,4775.2051,6830.0809,69.9143,,,,
2009,4943.5477,6916.1682,71.4781,,,,
2010,5055.0871,7000.8601,72.2067,,,,
2011,5123.1897,7086.7041,72.293,,,,
2012,5020.2818,7176.4822,69.9546,,,,
2013,5098.8554,7265.4047,70.1799,,,,
2014,5328.8822,7353.5322,72.467,,,,
2015,5611.9303,7441.0848,75.4182,,,,
2016,5678.1342,7528.2216,75.4246,,yes,,yes
2017,5626.4645,7613.7887,73.8984,,,,
2018,5760.6948,7696.1597,74.8515,,,,
2019,5850.5119,7777.1625,75.2268,,,,
2020,5921.1455,7853.8631,75.3915,,,,
2021,5926.1297,7919.568,74.829,,,,
2022,6002.2663,7988.5502,75.1359,,,,
2023,5896.2036,8062.9234,73.1274,,,,
2024,5939.0066,8140.8975,72.9527,,,,
2025,6024.1948,8215.4249,73.3279,yes,yes,yes,
2026,4541.7748,8284.3544,54.8235,,,,
2027,4633.3205,8352.6358,55.4714,,,,
2028,4683.1447,8420.0275,55.6191,,,,
2029,4763.018,8486.5629,56.1242,,,,
2030,4815.0276,8552.273,56.3011,,,,
2031,4866.944,8617.1396,56.4798,,,,
2032,4911.4172,8681.124,56.5758,,,,
2033,4939.2446,8744.2189,56.4858,,,,
2034,4986.2088,8806.4322,56.6201,,,,
2035,5035.9564,8867.7366,56.7896,,,,
2036,5085.0895,8928.0942,56.956,,,,
2037,5133.5156,8987.4432,57.1188,,,,
2038,5142.8893,9045.7486,56.8542,,,,
2039,5177.4265,9102.9913,56.8761,,,,
2040,5219.4838,9159.1425,56.9866,,,,
2041,5441.7872,9214.1255,59.0592,,,,
2042,5490.6915,9267.8484,59.2445,,,,
2043,5538.1994,9320.296,59.4209,,,,
2044,5525.0659,9371.4077,58.9566,,,,
2045,5352.5591,9421.0758,56.8147,,,,
2046,5229.2768,9469.2309,55.2239,,,,
2047,5274.0687,9515.7955,55.4244,,,,
2048,5317.6763,9560.6971,55.6202,,,,
2049,5360.6516,9603.8999,55.8174,,,,
2050,5402.8864,9645.3728,56.0153,yes,yes,,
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
    panel(a, "Billions of people", {"m": ("middle_income_population_millions", 0.001, ORANGE, DARK)}, lambda v: f"{v:.2f}", 7.6,
          [("m", 1987, 1, -26), ("m", 2025, -14, 26), ("m", 2050, -1, -36)], [("m", 2025)])
    panel(b, "Percent of world population", {"m": ("middle_income_share_of_world_percent", 1, ORANGE, DARK)}, lambda v: f"{v:.0f}%", 95,
          [("m", 1987, 1, -26), ("m", 2016, -14, 26), ("m", 2025, 20, 6), ("m", 2050, -1, -28)], [("m", 2016)])

compose(plot, "The world reached Peak Middle Income", "Population of lower-middle- and upper-middle-income countries combined",
        "Source: World Bank OGHIST and WDI, July 2026 release; UN World Population Prospects 2024, from 2026.\n"
        "Note: Projections extend each economy's median growth in GNI per capita over the decade to 2025, with thresholds rising 1.244 percent a "
        "year. The line steps when large economies are reclassified.\n"
        "movingfrontiers.substack.com/retire-the-middle-income-trap",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
