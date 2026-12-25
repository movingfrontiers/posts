# Figure 2: Ratio of world GNI per capita to GNI per capita in the median person's country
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

W, H, M, DPI = 2160, 2290, 150, 200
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
NAME = "260821-fig-2-mean-median"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
# chart,"Ratio of world GNI per capita to GNI per capita in the median person's country, 1987 to 2050"
# source,"World Bank WDI, GNI per capita, Atlas method (NY.GNP.PCAP.CD) and population (SP.POP.TOTL); World Bank OGHIST (1 July 2026) for the operational thresholds; UN World Population Prospects 2024, medium variant; author's calculations and projections. Schellekens 2026, The Great Income Inversion, Moving Frontiers."
# note,The ratio is world GNI per capita divided by GNI per capita in the median person's country. A ratio of one would mean the median person lives in an economy at exactly the world average.
# note,"Every person carries their own country's average, so these are measures of inequality between countries, not within them. A survey-based measure would be considerably wider."
# note,Values from 2026 reflect a nowcast based on a conservative constant-pace scenario that replicates country-level median per capita income growth over the last decade. See Schellekens 2026 for methodology.
# note,The rebound after 2015 follows the dollar-terms collapse across commodity exporters and the handover of the median slot from Thailand through Venezuela to Indonesia.

year,actual_or_nowcast,world_gni_per_capita_usd,median_person_country_gni_per_capita_usd,mean_to_median_ratio,median_person_iso3,median_person_country
1987,actual,3629.9,360.0,10.083,IND,India
1988,actual,4282.3,400.0,10.7058,IND,India
1989,actual,4352.4,390.0,11.16,IND,India
1990,actual,4485.5,390.0,11.5014,IND,India
1991,actual,4556.4,360.0,12.6566,CHN,China
1992,actual,4790.6,400.0,11.9764,CHN,China
1993,actual,4850.6,420.0,11.5489,CHN,China
1994,actual,5053.9,470.0,10.753,CHN,China
1995,actual,5366.2,540.0,9.9374,CHN,China
1996,actual,5627.7,660.0,8.5268,CHN,China
1997,actual,5679.2,760.0,7.4726,CHN,China
1998,actual,5425.1,800.0,6.7814,CHN,China
1999,actual,5422.9,860.0,6.3057,CHN,China
2000,actual,5609.2,950.0,5.9045,CHN,China
2001,actual,5583.7,1020.0,5.4743,CHN,China
2002,actual,5523.1,1130.0,4.8877,CHN,China
2003,actual,5925.7,1300.0,4.5583,CHN,China
2004,actual,6755.2,1530.0,4.4152,CHN,China
2005,actual,7489.2,1790.0,4.1839,CHN,China
2006,actual,7980.7,2090.0,3.8185,CHN,China
2007,actual,8505.2,2550.0,3.3354,CHN,China
2008,actual,8943.0,3140.0,2.8481,CHN,China
2009,actual,8981.8,3740.0,2.4015,CHN,China
2010,actual,9418.5,4410.0,2.1357,CHN,China
2011,actual,9891.6,4840.0,2.0437,THA,Thailand
2012,actual,10479.6,5400.0,1.9407,THA,Thailand
2013,actual,10846.9,5580.0,1.9439,THA,Thailand
2014,actual,10951.9,5620.0,1.9487,THA,Thailand
2015,actual,10597.4,5280.0,2.0071,VEN,"Venezuela, RB"
2016,actual,10351.9,4180.0,2.4765,GEO,Georgia
2017,actual,10422.5,4110.0,2.5359,AZE,Azerbaijan
2018,actual,11126.9,4190.0,2.6556,PSE,West Bank and Gaza
2019,actual,11604.1,4220.0,2.7498,LKA,Sri Lanka
2020,actual,11153.4,3850.0,2.897,IDN,Indonesia
2021,actual,12266.0,4130.0,2.97,IDN,Indonesia
2022,actual,13063.4,4520.0,2.8901,IDN,Indonesia
2023,actual,13436.2,4810.0,2.7934,IDN,Indonesia
2024,actual,13534.8,4920.0,2.751,IDN,Indonesia
2025,actual,14346.2,5120.0,2.802,IDN,Indonesia
2026,nowcast,14801.2,5365.2,2.7588,IDN,Indonesia
2027,nowcast,15277.8,5622.1,2.7175,IDN,Indonesia
2028,nowcast,15773.6,5891.3,2.6774,IDN,Indonesia
2029,nowcast,16289.1,6173.4,2.6386,IDN,Indonesia
2030,nowcast,16825.4,6327.3,2.6592,DZA,Algeria
2031,nowcast,17383.7,6333.6,2.7447,PHL,Philippines
2032,nowcast,17965.4,6621.6,2.7131,PHL,Philippines
2033,nowcast,18572.0,6851.1,2.7108,BOL,Bolivia
2034,nowcast,19204.5,6736.9,2.8506,DZA,Algeria
2035,nowcast,19864.0,6843.4,2.9026,DZA,Algeria
2036,nowcast,20551.6,6900.7,2.9782,UZB,Uzbekistan
2037,nowcast,21269.3,6915.6,3.0756,JOR,Jordan
2038,nowcast,22018.6,7243.6,3.0397,BGD,Bangladesh
2039,nowcast,22800.4,7784.5,2.9289,BGD,Bangladesh
2040,nowcast,23616.2,8090.8,2.9189,KHM,Cambodia
2041,nowcast,24468.0,8420.8,2.9056,ZWE,Zimbabwe
2042,nowcast,25358.0,7975.5,3.1795,IND,India
2043,nowcast,26287.6,8489.1,3.0966,IND,India
2044,nowcast,27258.2,9035.9,3.0167,IND,India
2045,nowcast,28272.1,9617.9,2.9395,IND,India
2046,nowcast,29331.1,10237.4,2.8651,IND,India
2047,nowcast,30437.2,10896.8,2.7932,IND,India
2048,nowcast,31593.1,11598.6,2.7239,IND,India
2049,nowcast,32800.9,12345.7,2.6569,IND,India
2050,nowcast,34063.5,13140.9,2.5922,IND,India
"""
ROWS = list(csv.DictReader(l for l in CSV.splitlines() if l and not l.startswith("#")))
X = np.array([int(r["year"]) for r in ROWS]); V = np.array([float(r["mean_to_median_ratio"]) for r in ROWS])
at = lambda y: V[X == y][0]
assert X[V.argmax()] == 1991 and X[V.argmin()] == 2012

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    ax.fill_between([2025.5, 2050], 0, 14.6, color=BAND, lw=0, zorder=0)
    ax.text(2026.3, 14.4, "Projected", color=LABEL, fontfamily=CALIBRI, fontsize=S_VALUE, ha="left", va="top")
    ax.plot([1987, 2050], [1, 1], color=INK, lw=2.6, dashes=(1, 1.6), zorder=1)
    ax.annotate("1: the median person\nlives in an economy at\nthe world average", (1987, 1), (0, 14 * PX), textcoords="offset points", color=LABEL, fontfamily=ARIAL, fontsize=S_TICK, ha="left", va="bottom", linespacing=1.15)
    ax.plot(X[X >= 2025], V[X >= 2025], color=NAVY, lw=4.5, dashes=(2.2, 1.2), zorder=3)
    ax.plot(X[X <= 2025], V[X <= 2025], color=NAVY, lw=5.5, solid_capstyle="round", zorder=4)
    for y, s, dx, dy, ha, va, ring in ((1987, None, 0, 0, "", "", 0), (1991, f"Peak: {at(1991):.1f} in 1991", None, 0.25, "left", "center", 1),
                                       (2012, f"Trough: {at(2012):.1f} in 2012", 2.0, 2.2, "center", "bottom", 1), (2025, f"{at(2025):.1f} in 2025", 0, 0.42, "center", "bottom", 0),
                                       (2050, f"{at(2050):.1f} in 2050", 0, 0.75, "right", "bottom", 0)):
        ax.plot(y, at(y), "o", mfc="white" if ring else NAVY, mec=NAVY, mew=4 if ring else 0, ms=17 if ring else 13, zorder=6, clip_on=False)
        if y == 1991:                                         # label 7 px further right at the size shown in the post
            ax.annotate(s, (y + 1.1, at(y) + dy), (25 * PX, 0), textcoords="offset points", color=NAVY, fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE, ha=ha, va=va)
        elif y == 1987:                                       # label 10 px below the 10 on the axis at the size shown in the post
            ax.annotate(f"{at(y):.1f}\nin {y}", (y - 0.3, 10), (0, -35 * PX), textcoords="offset points", color=NAVY, fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE, ha="left", va="top", linespacing=1.0)
        else:
            T(ax, y + dx, at(y) + dy, s, NAVY, ha=ha, va=va)
    ax.plot([2012.3, 2013.6], [at(2012) + 0.35, at(2012) + 2.1], color=NAVY, lw=1.8, zorder=3)
    ax.set_xlim(1986.4, 2050.6); ax.set_ylim(0, 14.6); ax.set_yticks(range(0, 13, 2)); ax.set_xticks([1990, 2000, 2010, 2020, 2030, 2040, 2050])

compose(plot, "Between-country inequality has fallen dramatically, but the mean still exceeds the median by a factor of three",
        "World GNI per capita as a multiple of that in the median person's country",
        "Source: World Bank OGHIST and WDI, July 2026 release; UN World Population Prospects 2024, from 2026.\n"
        "Note: Everyone counts at their country's average income. The rebound after 2015 follows the fall in dollar incomes of commodity exporters. "
        "Projections extend each economy's median growth over the decade to 2025.\n"
        "Read more: movingfrontiers.substack.com/the-world-turns-rich-this-year",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
