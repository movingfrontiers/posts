# Figure 7: People living on less than $3.00 a day by region, 1990 to 2026
#
# World Bank Poverty and Inequality Platform, September 2026 release ($3.00 line, 2021 PPP), millions of people. 2025 and 2026 are nowcasts. The
# rest of the world is the residual after the four regions.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2300, 150, 200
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
NAME = "261231-fig-7-by-region"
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
year,world,sub_saharan_africa,south_asia,east_asia_pacific,mena_afg_pak,rest
1990,2300.64,320.62,503.40,1218.39,131.18,127.05
1991,2323.44,336.15,513.74,1217.19,126.03,130.33
1992,2328.28,351.33,517.33,1204.14,114.44,141.03
1993,2340.34,365.06,519.47,1189.78,118.17,147.86
1994,2301.76,375.25,522.53,1134.64,110.12,159.21
1995,2260.42,384.35,529.30,1081.89,111.24,153.63
1996,2216.92,391.16,536.23,1022.37,103.93,163.23
1997,2226.83,399.16,546.10,1019.47,104.68,157.41
1998,2272.78,409.60,555.73,1038.22,109.23,160.01
1999,2268.80,418.62,561.85,997.69,113.11,177.53
2000,2230.90,425.25,570.41,955.14,117.93,162.17
2001,2201.68,428.47,580.00,911.50,124.53,157.18
2002,2134.90,437.30,589.72,835.15,125.20,147.53
2003,2061.05,441.91,594.61,762.16,117.84,144.52
2004,1964.86,431.63,596.51,697.10,108.21,131.42
2005,1862.92,431.55,583.85,616.60,104.79,126.13
2006,1797.69,434.88,556.72,596.29,100.56,109.25
2007,1705.36,437.38,528.59,541.91,97.69,99.80
2008,1648.77,439.12,517.99,510.62,87.82,93.22
2009,1594.98,447.31,493.32,469.61,93.29,91.44
2010,1469.14,441.99,439.27,417.49,83.53,86.87
2011,1353.78,445.15,403.48,340.58,82.91,81.65
2012,1279.30,445.68,374.34,297.89,80.25,81.13
2013,1126.50,448.11,342.17,203.76,77.63,54.82
2014,1066.89,452.14,304.43,177.30,78.23,54.79
2015,998.79,465.13,263.32,139.38,78.67,52.29
2016,946.66,475.20,223.47,116.22,80.20,51.57
2017,898.00,482.06,187.86,96.55,79.49,52.03
2018,855.84,489.90,158.02,77.15,80.75,50.02
2019,837.17,499.85,139.89,60.96,86.43,50.03
2020,896.25,537.62,152.22,64.53,95.33,46.55
2021,896.44,553.41,128.66,62.25,103.13,48.98
2022,868.82,560.72,101.01,57.38,105.28,44.42
2023,844.68,573.67,67.68,52.11,110.72,40.51
2024,824.30,580.63,42.91,47.16,116.43,37.17
2025,816.94,583.76,35.13,41.50,120.64,35.92
2026,810.95,586.22,28.81,38.90,121.59,35.42
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
X = np.array([int(r["year"]) for r in ROWS])
SER = [("sub_saharan_africa", "Sub-Saharan\nAfrica", RED, RED), ("south_asia", "South Asia", NAVY, NAVY), ("east_asia_pacific", "East Asia\nand Pacific", SKY, "#3E6FA8"), ("mena_afg_pak", "Middle East and\nNorth Africa", GOLD, "#8A6612"), ("rest", "Rest of\nthe world", "#B4BAC4", "#666666")]

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True); up = np.zeros(len(X)); end = []
    for c, lab, col, tc in SER:
        v = np.array([float(r[c]) for r in ROWS]); ax.fill_between(X, up, up + v, color=col, lw=0, zorder=2); end.append((up[-1] + v[-1] / 2, lab, tc, v[-1])); up = up + v
    ax.fill_between([2024.5, 2026], 0, 2500, color="white", alpha=0.45, lw=0, zorder=3); T(ax, 2025.9, 1010, "Nowcast", LABEL, 40 * PX, "right", bold=False, rotation=90, va="bottom")
    end = end[::-1]
    for (m, lab, tc, v), y in zip(end, spread([e[0] for e in end], 215)): T(ax, 2026.8, y, f"{lab} {v:,.0f}" if "\n" not in lab else f"{lab}: {v:,.0f}".replace(":", ""), tc, ha="left", linespacing=1.0)
    T(ax, 1990.2, up[0] + 70, f"{up[0]:,.0f}", INK, S_HEAD, "left", "bottom"); T(ax, 2026, up[-1] + 30, f"{up[-1]:,.0f}", INK, S_HEAD, "right", "bottom", zorder=5)
    ax.set_xlim(1990, 2026.1); ax.set_ylim(0, 2500); ax.set_yticks(range(0, 2501, 500)); ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}")); ax.set_xticks([1990, 2000, 2010, 2020])

compose(plot, "After a rapid fall, extreme poverty reduction has stalled", "Millions of people living on less than $3.00 a day, 1990 to 2026",
        "Source: World Bank, Poverty and Inequality Platform, September 2026 release.\n"
        "Note: 2021 PPP dollars. 2025 and 2026 are World Bank nowcasts. The Middle East and North Africa includes Afghanistan and Pakistan.\n"
        "Read more: movingfrontiers.substack.com",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
