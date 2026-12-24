# Figure 13: Capital per worker in China and the United States, 1980 to 2023
#
# Penn World Table 11.0, Feenstra, Inklaar and Timmer (2015), via FRED (rkna, emp). Capital stock at constant national prices, in 2021 US
# dollars at purchasing power parity, per person engaged.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2060, 150, 200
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
NAME = "260928-fig-13-capital"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
year,china,us,china_pct_of_us
1980,5.51,285.17,1.93
1981,5.68,289.98,1.96
1982,5.82,298.54,1.95
1983,6.13,301.84,2.03
1984,6.49,299.28,2.17
1985,6.95,303.25,2.29
1986,7.44,306.44,2.43
1987,7.98,308.17,2.59
1988,8.51,310.7,2.74
1989,8.74,313.64,2.79
1990,8.92,318.29,2.8
1991,9.25,327.94,2.82
1992,9.95,333.5,2.98
1993,11.03,336.88,3.27
1994,12.22,338.06,3.62
1995,13.5,342.24,3.94
1996,14.87,347.45,4.28
1997,16.27,350.77,4.64
1998,17.92,357.62,5.01
1999,19.62,364.89,5.38
2000,21.4,373.21,5.73
2001,23.43,384.65,6.09
2002,25.81,395.82,6.52
2003,28.82,404.39,7.13
2004,32.21,410.78,7.84
2005,36.0,416.15,8.65
2006,40.29,420.1,9.59
2007,45.07,426.47,10.57
2008,50.4,435.01,11.59
2009,57.32,454.58,12.61
2010,64.98,460.32,14.12
2011,73.38,460.3,15.94
2012,82.5,458.11,18.01
2013,92.22,459.53,20.07
2014,102.54,458.98,22.34
2015,113.34,459.43,24.67
2016,125.17,459.43,27.25
2017,137.71,459.4,29.98
2018,151.29,460.57,32.85
2019,165.81,460.98,35.97
2020,180.67,495.58,36.46
2021,196.07,485.88,40.35
2022,214.42,480.08,44.66
2023,227.77,482.41,47.21
"""
ROWS = list(csv.DictReader(CSV.splitlines())); X, C, U, P = (np.array([float(r[c]) for r in ROWS]) for c in ("year", "china", "us", "china_pct_of_us"))

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True); ax.fill_between(X, C, U, color=NAVY, alpha=0.08, lw=0, zorder=1)
    for v, c, n in ((U, NAVY, "United\nStates"), (C, RED, "China")): ax.plot(X, v, color=c, lw=5.5, solid_capstyle="round", zorder=3); T(ax, 2024.1, v[-1], f"{v[-1]:.0f}\n{n}", c, S_HEAD, "left", linespacing=1.0)
    ax.plot(2023, U[-1], "o", color=NAVY, ms=14, zorder=4, clip_on=False)
    for y in (2000, 2010, 2023): i = int(y - X[0]); ax.plot(y, C[i], "o", color=RED, ms=14, zorder=4, clip_on=False); T(ax, y - 0.6, C[i] + 14, f"{P[i]:.0f}% of the US", RED, ha="right" if y > 2000 else "center", va="bottom")
    ax.set_xlim(1980, 2023.2); ax.set_ylim(0, 520); ax.set_yticks(range(0, 501, 100)); ax.set_xticks([1980, 1990, 2000, 2010, 2020])

compose(plot, "A Chinese worker has less than half the capital of an American worker, up from 6 percent in 2000", "Capital stock per worker, thousands of 2021 PPP dollars, 1980 to 2023",
        "Source: Penn World Table 11.0.\n"
        "Note: Capital goods are cheaper in China at purchasing power parity than at the market exchange rate, so at market rates China's capital per worker would be lower relative to the US.\n"
        "Read more: movingfrontiers.substack.com/a-bigger-china",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
