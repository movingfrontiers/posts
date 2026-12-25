# Figure 9: World population by age group, 1950 to 2100
#
# United Nations, World Population Prospects 2024. Values from 2025 are the medium-variant projection.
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
NAME = "260902-fig-9-peak-youth"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
year,panel,series,billions
1950,aged,Aged 60 plus,0.2
1960,aged,Aged 60 plus,0.23
1970,aged,Aged 60 plus,0.29
1980,aged,Aged 60 plus,0.38
1990,aged,Aged 60 plus,0.48
2000,aged,Aged 60 plus,0.61
2010,aged,Aged 60 plus,0.77
2020,aged,Aged 60 plus,1.05
2030,aged,Aged 60 plus,1.4
2040,aged,Aged 60 plus,1.78
2050,aged,Aged 60 plus,2.1
2060,aged,Aged 60 plus,2.38
2070,aged,Aged 60 plus,2.59
2080,aged,Aged 60 plus,2.79
2090,aged,Aged 60 plus,2.9
2100,aged,Aged 60 plus,3.0
1950,aged,Aged 70 plus,0.08
1960,aged,Aged 70 plus,0.1
1970,aged,Aged 70 plus,0.13
1980,aged,Aged 70 plus,0.16
1990,aged,Aged 70 plus,0.21
2000,aged,Aged 70 plus,0.27
2010,aged,Aged 70 plus,0.35
2020,aged,Aged 70 plus,0.47
2030,aged,Aged 70 plus,0.67
2040,aged,Aged 70 plus,0.93
2050,aged,Aged 70 plus,1.18
2060,aged,Aged 70 plus,1.39
2070,aged,Aged 70 plus,1.55
2080,aged,Aged 70 plus,1.69
2090,aged,Aged 70 plus,1.82
2100,aged,Aged 70 plus,1.89
1950,aged,Aged 80 plus,0.02
1960,aged,Aged 80 plus,0.03
1970,aged,Aged 80 plus,0.04
1980,aged,Aged 80 plus,0.05
1990,aged,Aged 80 plus,0.07
2000,aged,Aged 80 plus,0.09
2010,aged,Aged 80 plus,0.13
2020,aged,Aged 80 plus,0.16
2030,aged,Aged 80 plus,0.23
2040,aged,Aged 80 plus,0.34
2050,aged,Aged 80 plus,0.46
2060,aged,Aged 80 plus,0.58
2070,aged,Aged 80 plus,0.7
2080,aged,Aged 80 plus,0.77
2090,aged,Aged 80 plus,0.88
2100,aged,Aged 80 plus,0.94
1950,under,Under 15,0.86
1960,under,Under 15,1.15
1970,under,Under 15,1.38
1980,under,Under 15,1.56
1990,under,Under 15,1.8
2000,under,Under 15,1.86
2010,under,Under 15,1.95
2017,under,Under 15,2.01
2020,under,Under 15,2.04
2030,under,Under 15,1.93
2040,under,Under 15,1.96
2050,under,Under 15,1.93
2060,under,Under 15,1.87
2070,under,Under 15,1.8
2080,under,Under 15,1.74
2090,under,Under 15,1.7
2100,under,Under 15,1.68
1950,under,Under 25,1.32
1960,under,Under 25,1.71
1970,under,Under 25,2.08
1980,under,Under 25,2.45
1990,under,Under 25,2.78
2000,under,Under 25,2.98
2010,under,Under 25,3.18
2017,under,Under 25,3.25
2020,under,Under 25,3.28
2030,under,Under 25,3.31
2040,under,Under 25,3.25
2050,under,Under 25,3.26
2060,under,Under 25,3.2
2070,under,Under 25,3.12
2080,under,Under 25,3.03
2090,under,Under 25,2.95
2100,under,Under 25,2.87
1950,under,Under 5,0.35
1960,under,Under 5,0.48
1970,under,Under 5,0.55
1980,under,Under 5,0.58
1990,under,Under 5,0.65
2000,under,Under 5,0.63
2010,under,Under 5,0.67
2017,under,Under 5,0.7
2020,under,Under 5,0.68
2030,under,Under 5,0.67
2040,under,Under 5,0.67
2050,under,Under 5,0.66
2060,under,Under 5,0.64
2070,under,Under 5,0.62
2080,under,Under 5,0.59
2090,under,Under 5,0.57
2100,under,Under 5,0.55
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
S = {}
for r in ROWS: S.setdefault((r["panel"], r["series"]), []).append((int(r["year"]), float(r["billions"])))
PANELS = [("under", "Younger age groups", [("Under 25", "25-", NAVY), ("Under 15", "15-", SKY), ("Under 5", "5-", "#8FA9CF")]),
          ("aged", "Older age groups", [("Aged 60 plus", "60+", RED), ("Aged 70 plus", "70+", "#E08878"), ("Aged 80 plus", "80+", "#C9962B")])]

def plot(fig):
    axes = fig.subplots(1, 2, gridspec_kw=dict(left=0, right=1, bottom=0, top=1, wspace=0.17))
    for k, (ax, (p, head, ser)) in enumerate(zip(axes, PANELS)):
        style_axes(ax, yticks=True); ax.fill_between([2025, 2100], 0, 3.6, color=BAND, lw=0, zorder=0)
        T(ax, 2097, 0.07, "UN projection", LABEL, 40 * PX, "right", "bottom", bold=False)
        for key_, lab, c in ser:
            x, y = zip(*sorted(S[p, key_])); ax.plot(x, y, color=c, lw=5.5, solid_capstyle="round", zorder=3)
            T(ax, 2103, y[-1], lab, c, ha="left")
            if p == "under":
                i = int(np.argmax(y)); ax.plot(x[i], y[i], "o", color=c, ms=13, zorder=4); T(ax, x[i], y[i] + 0.08, f"Peak {x[i]}", c, 42 * PX, va="bottom")
        ax.set_xlim(1948, 2100); ax.set_ylim(0, 3.6); ax.set_yticks(range(4)); ax.set_yticklabels(range(4) if k == 0 else []); ax.set_xticks([1950, 2000, 2050, 2100])
        ax.text(0, 1.03, head, transform=ax.transAxes, color=INK, fontfamily=ARIAL, fontweight="bold", fontsize=46 * PX, ha="left", va="bottom")

compose(plot, "The world has reached Peak Youth, with elderly cohorts expanding rapidly", "World population by age group, billions",
        "Source: United Nations, World Population Prospects 2024, medium variant from 2025.\n"
        "Read more: movingfrontiers.substack.com/reframing-development",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
