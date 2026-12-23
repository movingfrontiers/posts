# Figure 11: China's annual increase in GDP against the whole economies of Korea, Brazil, Japan and Germany
#
# World Bank, World Development Indicators, GDP in current US dollars (NY.GDP.MKTP.CD). Three-year centred averages.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 1800, 150, 200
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
NAME = "260902-fig-11-china-adds"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
year,china_added_bn,korea_gdp_bn,brazil_gdp_bn,japan_gdp_bn,germany_gdp_bn,korea_pct,korea_pct_3yr,brazil_pct,brazil_pct_3yr,japan_pct,japan_pct_3yr,germany_pct,germany_pct_3yr
1990,13.2,292.1,385.0,3253.0,1778.2,4.52,5.64,3.43,5.08,0.41,0.52,0.74,0.98
1991,23.0,340.9,342.5,3724.9,1875.8,6.75,7.75,6.72,7.85,0.62,0.7,1.23,1.34
1992,44.0,366.9,328.2,4064.5,2141.4,11.99,7.73,13.41,8.35,1.08,0.7,2.05,1.38
1993,18.1,405.7,368.3,4632.5,2079.0,4.46,13.86,4.91,13.75,0.39,1.28,0.87,2.78
1994,120.4,479.2,525.4,5104.1,2215.3,25.13,19.6,22.92,16.7,2.36,1.93,5.43,4.3
1995,171.3,586.3,769.3,5639.6,2593.1,29.22,25.0,22.27,20.17,3.04,2.66,6.61,5.75
1996,130.3,631.2,850.4,5021.4,2506.6,20.64,22.23,15.32,16.27,2.59,2.6,5.2,5.43
1997,99.2,589.2,883.2,4579.8,2218.8,16.84,18.32,11.23,11.53,2.17,2.14,4.47,4.25
1998,69.4,397.3,863.7,4150.4,2247.8,17.47,15.75,8.04,10.13,1.67,1.75,3.09,3.52
1999,66.7,515.7,599.6,4689.0,2213.9,12.93,16.82,11.12,12.48,1.42,1.82,3.01,4.07
2000,119.9,597.5,655.4,5042.4,1967.0,20.07,18.71,18.29,17.62,2.38,2.25,6.1,5.26
2001,131.3,567.6,560.0,4438.8,1966.4,23.13,21.31,23.45,22.73,2.96,2.84,6.68,6.4
2002,134.8,650.0,509.8,4245.9,2102.4,20.74,23.5,26.44,28.22,3.17,3.46,6.41,6.92
2003,194.1,728.5,558.2,4573.4,2534.7,26.64,27.95,34.77,35.36,4.24,4.5,7.66,8.2
2004,300.3,823.3,669.3,4941.5,2852.3,36.48,32.48,44.87,39.01,6.08,5.72,10.53,9.9
2005,333.4,971.7,891.6,4875.6,2893.4,34.31,38.02,37.39,41.68,6.84,7.71,11.52,12.54
2006,473.9,1095.2,1107.6,4648.1,3046.3,43.27,48.05,42.79,46.11,10.2,11.54,15.56,16.8
2007,812.6,1220.9,1397.1,4624.7,3484.1,66.56,69.08,58.16,54.55,17.57,16.13,23.32,22.27
2008,1063.3,1091.6,1695.9,5160.2,3808.2,97.41,72.36,62.7,50.73,20.61,15.99,27.92,22.08
2009,522.2,983.1,1667.0,5336.8,3478.5,53.12,78.21,31.33,46.48,9.78,15.88,15.01,23.95
2010,1003.0,1192.8,2208.8,5811.6,3467.1,84.09,83.46,45.41,44.43,17.26,16.87,28.93,27.54
2011,1479.2,1307.1,2616.2,6279.4,3823.6,113.17,90.76,56.54,47.53,23.56,18.88,38.69,31.83
2012,1001.9,1335.3,2465.2,6333.8,3596.5,75.03,87.58,40.64,46.81,15.82,19.89,27.86,31.55
2013,1069.5,1434.7,2472.8,5272.3,3807.0,74.55,69.81,43.25,40.6,20.29,18.26,28.09,26.48
2014,931.4,1556.3,2456.0,4985.8,3964.9,59.85,57.93,37.92,38.27,18.68,17.45,23.49,23.09
2015,606.3,1539.2,1802.2,4534.4,3425.1,39.39,36.78,33.64,27.11,13.37,11.83,17.7,15.38
2016,175.2,1579.2,1795.7,5110.4,3536.8,11.09,37.91,9.76,31.94,3.43,12.76,4.95,17.12
2017,1081.5,1710.2,2063.5,5038.2,3765.4,63.24,54.2,52.41,48.72,21.47,18.71,28.72,24.46
2018,1610.2,1824.3,1916.9,5154.3,4055.4,88.26,58.35,84.0,52.81,31.24,20.19,39.71,26.28
2019,412.4,1751.0,1873.3,5245.8,3959.9,23.55,45.61,22.01,45.19,7.86,15.84,10.41,20.4
2020,436.2,1744.1,1476.1,5189.2,3941.4,25.01,71.2,29.55,81.14,8.41,25.87,11.07,31.69
2021,3205.3,1942.3,1670.6,5225.9,4355.3,165.03,65.48,191.87,75.77,61.33,24.11,73.6,29.14
2022,115.1,1799.4,1951.9,4448.0,4201.0,6.4,56.3,5.9,65.22,2.59,20.95,2.74,25.11
2023,-46.4,1844.8,2191.1,4384.9,4562.2,-2.52,9.46,-2.12,8.26,-1.06,4.16,-1.02,3.84
2024,459.3,1875.4,2185.8,4190.0,4685.6,24.49,21.0,21.01,17.53,10.96,9.08,9.8,8.0
2025,768.4,1872.4,2279.9,4435.2,5050.9,41.04,32.76,33.7,27.36,17.33,14.14,15.21,12.5
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
X = [int(r["year"]) for r in ROWS]
SER = [("korea", "Korea", NAVY, 1.5), ("brazil", "Brazil", RED, -1.5), ("japan", "Japan", SKY, 3.0), ("germany", "Germany", GOLD, -2.5)]
V = {k: [float(r[k + "_pct_3yr"]) for r in ROWS] for k, *_ in SER}
assert round(V["korea"][-1]) == 33, "about a third of a Korea a year: one Korea every three years"

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    for k, lab, c, dy in SER:
        ax.plot(X, V[k], color=c, lw=5.5, solid_capstyle="round", solid_joinstyle="round", zorder=3); ax.plot(X[-1], V[k][-1], "o", color=c, ms=13, zorder=4)
        T(ax, X[-1] + 0.6, V[k][-1] + dy, f"{lab} {V[k][-1]:.0f}%", c, ha="left")
    ax.set_xlim(1989.6, 2025.4); ax.set_ylim(0, 100); ax.set_xticks([1990, 1995, 2000, 2005, 2010, 2015, 2020, 2025]); ax.set_yticks(range(0, 101, 25))

compose(plot, "China's slower growth still adds a current Korea to the global economy every three years",
        "China's yearly increase in GDP, percent of the size of each economy",
        "Source: World Bank, World Development Indicators.\n"
        "Note: Current US dollars, three-year centred averages, so the lines reflect output, inflation and the exchange rate together. Each economy is "
        "measured in the same year as China's increase.\n"
        "Read more: movingfrontiers.substack.com/reframing-development",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
