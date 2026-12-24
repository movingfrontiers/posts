# Figure 7: Real and nominal growth of China's GDP per capita
#
# World Bank World Development Indicators, 13 July 2026 (NY.GDP.MKTP.KD.ZG, SP.POP.GROW, NY.GDP.PCAP.CN). Real growth per capita is real GDP
# growth less population growth; the nominal series is in current yuan.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 1860, 150, 200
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
NAME = "260928-fig-7-per-capita"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
year,real_pc_growth,nom_gdp_pc_growth
1990,2.42,
1991,7.9,15.13
1992,12.91,22.16
1993,12.63,29.75
1994,11.82,34.87
1995,9.82,24.8
1996,8.83,15.91
1997,8.19,9.96
1998,6.9,6.01
1999,6.82,5.5
2000,7.73,10.01
2001,7.54,9.9
2002,8.51,9.22
2003,9.43,12.32
2004,9.49,17.13
2005,10.8,14.96
2006,12.05,16.54
2007,13.56,22.55
2008,9.11,17.68
2009,8.86,8.77
2010,10.06,17.69
2011,8.87,17.59
2012,7.13,9.7
2013,7.06,9.52
2014,6.79,7.95
2015,6.36,6.51
2016,6.17,7.73
2017,6.25,10.65
2018,6.26,9.94
2019,5.69,7.08
2020,2.1,2.64
2021,8.47,13.33
2022,3.15,5.14
2023,5.53,4.99
2024,5.09,4.28
2025,5.14,4.17
"""
ROWS = [r for r in csv.DictReader(CSV.splitlines()) if int(r["year"]) >= 1995]; X = np.array([int(r["year"]) for r in ROWS])
R, N = np.array([float(r["real_pc_growth"]) for r in ROWS]), np.array([float(r["nom_gdp_pc_growth"]) for r in ROWS])

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    ax.fill_between(X, R, N, where=N >= R, interpolate=True, color=GOLD, alpha=0.35, lw=0, zorder=1); ax.fill_between(X, R, N, where=N < R, interpolate=True, color=RED, alpha=0.25, lw=0, zorder=1)
    for v, c in ((R, NAVY), (N, RED)): ax.plot(X, v, color=c, lw=5.5, solid_capstyle="round", zorder=3); ax.plot(X[-1], v[-1], "o", color=c, ms=13, zorder=4, clip_on=False)
    T(ax, 2025.7, R[-1] + 1.0, f"Real: {R[-1]:.1f}", NAVY, ha="left"); T(ax, 2025.7, N[-1] - 1.0, f"Nominal: {N[-1]:.1f}", RED, ha="left")
    T(ax, 2011.5, 20.5, "The gap is the\nGDP deflator", "#8A6612", ha="left", linespacing=1.05)
    ax.set_xlim(1995, 2025.2); ax.set_ylim(0, 25.4); ax.set_yticks(range(0, 26, 5)); ax.set_xticks(range(1995, 2026, 5))

compose(plot, "Nominal GDP per capita growth has run below real growth since 2023", "Growth of China's GDP per capita, percent a year, 1995 to 2025",
        "Source: World Bank, World Development Indicators, July 2026 release.\n"
        "Note: Nominal growth is in current yuan. Real growth per capita is real GDP growth less population growth at mid-year.\n"
        "Read more: movingfrontiers.substack.com/a-bigger-china",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
