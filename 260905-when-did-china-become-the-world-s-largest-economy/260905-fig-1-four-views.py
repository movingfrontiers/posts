# Figure 1: China's GDP and GDP per capita relative to the United States, 1980 to 2031
#
# IMF, World Economic Outlook, April 2026. Estimates to 2025, IMF projections from 2026.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2120, 150, 200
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
NAME = "260905-fig-1-four-views"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
year,ratio_gdp_ppp,ratio_gdp_mer,ratio_gdp_pc_ppp,ratio_gdp_pc_mer,status
1980,0.0952,0.1062,0.0219,0.0245,estimate
1981,0.0975,0.0902,0.0224,0.0207,estimate
1982,0.1083,0.0853,0.0247,0.0195,estimate
1983,0.1147,0.0842,0.0261,0.0191,estimate
1984,0.1232,0.078,0.0279,0.0177,estimate
1985,0.1343,0.0716,0.0302,0.0161,estimate
1986,0.1413,0.0658,0.0316,0.0147,estimate
1987,0.1526,0.0676,0.0339,0.015,estimate
1988,0.1629,0.0782,0.0359,0.0172,estimate
1989,0.1637,0.0814,0.0359,0.0179,estimate
1990,0.1669,0.0666,0.0365,0.0146,estimate
1991,0.1842,0.0675,0.0403,0.0148,estimate
1992,0.2033,0.076,0.0445,0.0167,estimate
1993,0.2254,0.0907,0.0495,0.0199,estimate
1994,0.2451,0.0777,0.0538,0.0171,estimate
1995,0.265,0.0966,0.0583,0.0212,estimate
1996,0.2808,0.1076,0.0618,0.0237,estimate
1997,0.2939,0.1128,0.0649,0.0249,estimate
1998,0.3036,0.1143,0.0672,0.0253,estimate
1999,0.3122,0.1143,0.0693,0.0254,estimate
2000,0.3257,0.119,0.0725,0.0265,estimate
2001,0.3494,0.1277,0.0781,0.0285,estimate
2002,0.3752,0.136,0.0841,0.0305,estimate
2003,0.402,0.1467,0.0904,0.033,estimate
2004,0.4262,0.162,0.0962,0.0366,estimate
2005,0.459,0.1784,0.1039,0.0404,estimate
2006,0.5031,0.2026,0.1144,0.0461,estimate
2007,0.563,0.2497,0.1286,0.057,estimate
2008,0.6166,0.3152,0.1415,0.0723,estimate
2009,0.6927,0.3575,0.1595,0.0824,estimate
2010,0.7459,0.4079,0.1723,0.0942,estimate
2011,0.8038,0.489,0.1859,0.1131,estimate
2012,0.8475,0.5342,0.1959,0.1235,estimate
2013,0.8944,0.5798,0.2069,0.1341,estimate
2014,0.9378,0.6078,0.2171,0.1407,estimate
2015,0.9749,0.618,0.2262,0.1434,estimate
2016,1.0223,0.609,0.2373,0.1414,estimate
2017,1.0665,0.6382,0.2478,0.1483,estimate
2018,1.1039,0.683,0.2569,0.1589,estimate
2019,1.1513,0.6775,0.2682,0.1579,estimate
2020,1.2145,0.7069,0.285,0.1659,estimate
2021,1.24,0.7664,0.2918,0.1804,estimate
2022,1.2471,0.7038,0.2953,0.1666,estimate
2023,1.2767,0.6604,0.3052,0.1579,estimate
2024,1.3042,0.6466,0.3149,0.1561,estimate
2025,1.3405,0.6379,0.3262,0.1552,estimate
2026,1.3678,0.6439,0.3346,0.1575,projection
2027,1.3937,0.649,0.3426,0.1595,projection
2028,1.4197,0.6633,0.3508,0.1639,projection
2029,1.4445,0.6783,0.3589,0.1685,projection
2030,1.4672,0.6913,0.3667,0.1728,projection
2031,1.4893,0.7045,0.3745,0.1771,projection
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
X = np.array([int(r["year"]) for r in ROWS]); LAST = 2025; K = list(X).index(LAST)
SER = [("GDP, PPP", NAVY, "ratio_gdp_ppp"), ("GDP, market rates", RED, "ratio_gdp_mer"), ("GDP per capita,\nPPP", SKY, "ratio_gdp_pc_ppp"),
       ("GDP per capita,\nmarket rates", GOLD, "ratio_gdp_pc_mer")]
VAL = {0: ("right", "bottom", -1.0, 0.03), 1: ("center", "top", 0.0, -0.04), 2: ("center", "bottom", 0.0, 0.03), 3: ("center", "top", 0.0, -0.03)}

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    ax.plot([X[0], X[-1]], [1, 1], color=INK, lw=2.6, dashes=(1, 1.6), zorder=1)
    ax.text(X[0], 1.025, "Parity with the United States", color=GREY_TXT, fontsize=S_TICK, ha="left", va="bottom")
    for i, (name, col, c) in enumerate(SER):
        y = np.array([float(r[c]) for r in ROWS]); ha, va, dx, dy = VAL[i]
        ax.plot(X[:K + 1], y[:K + 1], color=col, lw=5.5, solid_capstyle="round", zorder=3); ax.plot(X[K:], y[K:], color=col, lw=5.5, dashes=(1.2, 1.2), zorder=3)
        ax.plot(X[K], y[K], "o", color=col, ms=13, zorder=4)
        T(ax, X[K] + dx, y[K] + dy, f"{y[K]:.2f}" + (f" in {LAST}" if i == 0 else ""), col, ha=ha, va=va)
        T(ax, X[-1] + 1.2, y[-1] - (0.02 if i == 3 else 0), name, col, ha="left", linespacing=1.0)
    y = np.array([float(r["ratio_gdp_ppp"]) for r in ROWS]); j = int(np.argmax(y >= 1)); assert X[j] == 2016
    ax.plot(X[j], y[j], "o", color=NAVY, ms=13, zorder=4, mfc="white", mew=3.5); ax.plot([X[j] - 0.9, 2005.5], [y[j] + 0.022, 1.245], color=NAVY, lw=2, zorder=2)
    T(ax, 2005, 1.25, f"China passes\nthe US in {X[j]}", NAVY, ha="right", linespacing=1.05)
    ax.set_xlim(1978.8, 2047.5); ax.set_ylim(0, 1.55); ax.set_xticks(range(1980, 2031, 10)); ax.set_yticks([0, 0.5, 1, 1.5]); ax.set_yticklabels(["0", "0.5", "1.0", "1.5"])

compose(plot, "Four perspectives on China and the United States", "China as a multiple of the United States, 1980 to 2031",
        "Source: IMF, World Economic Outlook, April 2026.\n"
        "Note: PPP is purchasing power parity; dotted lines are IMF projections. The Maddison Project dates the crossing to 2014, because it measures "
        "GDP in constant 2011 international dollars.\n"
        "Read more: movingfrontiers.substack.com/when-did-china-become-the-worlds",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
