# 261202-extra-peak-youth
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2160, 150, 200
PX = 72 / DPI
GAP_TITLE_UNIT, GAP_UNIT_EXPL, GAP_HEAD_PLOT, GAP_PLOT_CAP, GAP_CAP_MARK = 34, 22, 70, 70, 90
NAVY, RED, SKY, GOLD = "#0B2265", "#D0412F", "#5B8FCC", "#C9962B"
INK, GREY_TXT, LABEL, BAND = "#111111", "#555555", "#333333", "#E6EAF2"
T_TITLE, T_UNIT, T_SOFT = (17, 17, 17), (34, 34, 34), (95, 95, 95)
FD = "/usr/share/fonts/truetype/"
F_REG, F_BOLD = FD + "liberation/LiberationSans-Regular.ttf", FD + "liberation/LiberationSans-Bold.ttf"
F_CAL, F_CALB = FD + "crosextra/Carlito-Regular.ttf", FD + "crosextra/Carlito-Bold.ttf"
for f in (F_REG, F_BOLD, F_CAL, F_CALB):
    fm.fontManager.addfont(f)
ARIAL, CALIBRI = "Liberation Sans", "Carlito"
S_TICK, S_LABEL, S_VALUE, S_HEAD = 42 * PX, 46 * PX, 47 * PX, 54 * PX
plt.rcParams.update({"font.family": ARIAL, "font.size": S_TICK, "axes.unicode_minus": False})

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
    for _ in range(6):
        fig = plt.figure(figsize=(fw_in, fh_in), dpi=DPI)
        plot_fn(fig)
        fig.savefig(tmp, dpi=DPI, facecolor="white", bbox_inches="tight", pad_inches=0.05); plt.close(fig)
        im = Image.open(tmp).convert("RGB"); b = _ink(im)
        iw, ih = b[2] - b[0], b[3] - b[1]
        if abs(iw - cw) <= 2 and 0 <= th - ih <= 8:
            break
        fw_in += (cw - iw) / DPI; fh_in += (th - 3 - ih) / DPI
    b = (b[0], b[1], min(b[2], b[0] + cw), b[3])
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
NAME = "261202-extra-peak-youth"
import matplotlib.patheffects as pe
# World population by age group, billions. United Nations, World Population Prospects 2024;
# values from 2025 are the medium-variant projection.
YEARS_Y = [1950, 1960, 1970, 1980, 1990, 2000, 2010, 2017, 2020, 2030, 2040, 2050, 2060, 2070, 2080, 2090, 2100]
YOUNG = {"Under 25": [1.32, 1.71, 2.08, 2.45, 2.78, 2.98, 3.18, 3.25, 3.28, 3.31, 3.25, 3.26, 3.20, 3.12, 3.03, 2.95, 2.87],
         "Under 15": [0.86, 1.15, 1.38, 1.56, 1.80, 1.86, 1.95, 2.01, 2.04, 1.93, 1.96, 1.93, 1.87, 1.80, 1.74, 1.70, 1.68],
         "Under 5": [0.35, 0.48, 0.55, 0.58, 0.65, 0.63, 0.67, 0.70, 0.68, 0.67, 0.67, 0.66, 0.64, 0.62, 0.59, 0.57, 0.55]}
YEARS_O = [1950, 1960, 1970, 1980, 1990, 2000, 2010, 2020, 2030, 2040, 2050, 2060, 2070, 2080, 2090, 2100]
OLD = {"60 and over": [0.20, 0.23, 0.29, 0.38, 0.48, 0.61, 0.77, 1.05, 1.40, 1.78, 2.10, 2.38, 2.59, 2.79, 2.90, 3.00],
       "70 and over": [0.08, 0.10, 0.13, 0.16, 0.21, 0.27, 0.35, 0.47, 0.67, 0.93, 1.18, 1.39, 1.55, 1.69, 1.82, 1.89],
       "80 and over": [0.02, 0.03, 0.04, 0.05, 0.07, 0.09, 0.13, 0.16, 0.23, 0.34, 0.46, 0.58, 0.70, 0.77, 0.88, 0.94]}
PROJ_FROM = 2025
NAVY_2, NAVY_3, RED_2, RED_3 = "#5B8FCC", "#A9C4E6", "#E08878", "#F0BDB3"       # lighter steps of navy and red
STYLE = {"Under 25": (NAVY, 6.0), "Under 15": (NAVY_2, 4.2), "Under 5": (NAVY_3, 4.2),
         "60 and over": (RED, 6.0), "70 and over": (RED_2, 4.2), "80 and over": (RED_3, 4.2)}
INK_OF = {"Under 5": "#6F97CC", "80 and over": "#D98C7D"}                       # darker ink for the palest labels
DY = {"Under 25": -0.13, "60 and over": 0.13}                                   # the two lines end close together

assert max(YOUNG["Under 25"]) == YOUNG["Under 25"][YEARS_Y.index(2030)], "the under-25 population tops out in 2030"
assert OLD["60 and over"][-1] > YOUNG["Under 25"][-1], "by 2100 there are more people over 60 than under 25"
assert round(OLD["60 and over"][-1] / OLD["60 and over"][YEARS_O.index(2020)], 1) == 2.9, "about triple by 2100"

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    halo = [pe.withStroke(linewidth=5, foreground="white")]
    ax.axvspan(PROJ_FROM, 2100, color=BAND, lw=0, zorder=0)
    ax.text(2098, 3.56, "UN projection", color=GREY_TXT, fontfamily=CALIBRI, fontsize=40 * PX,
            ha="right", va="center")
    for years, block in ((YEARS_Y, YOUNG), (YEARS_O, OLD)):
        for name, v in block.items():
            col, lw = STYLE[name]
            ax.plot(years, v, color=col, lw=lw, solid_capstyle="round", zorder=3)
            ax.text(2102, v[-1] + DY.get(name, 0), name, color=INK_OF.get(name, col), fontfamily=CALIBRI,
                    fontweight="bold", fontsize=S_VALUE, ha="left", va="center")
    for name in YOUNG:                                   # the year each youth cohort tops out
        v = YOUNG[name]; i = int(np.argmax(v)); col, _ = STYLE[name]
        ax.plot(YEARS_Y[i], v[i], "o", ms=14, color=col, zorder=5)
        ax.text(YEARS_Y[i] - 2, v[i] + 0.07, f"Peak {YEARS_Y[i]}", color=INK_OF.get(name, col), fontfamily=CALIBRI,
                fontweight="bold", fontsize=42 * PX, ha="right", va="bottom", zorder=6, path_effects=halo)
    ax.set_xlim(1948, 2131); ax.set_ylim(0, 3.7)
    ax.set_xticks(range(1950, 2101, 25)); ax.set_yticks([0, 1, 2, 3]); ax.spines["bottom"].set_bounds(1948, 2100)

compose(plot, "The world has reached Peak Youth",
        "World population by age group, billions",
        "Source: United Nations, World Population Prospects 2024.\n"
        "Read more: movingfrontiers.substack.com/seeing-malaysia-differently",
        os.path.join(HERE, NAME + ".png"))
rows = [[y, n, v, "projection" if y >= PROJ_FROM else "estimate"] for n, vals in YOUNG.items() for y, v in zip(YEARS_Y, vals)]
rows += [[y, n, v, "projection" if y >= PROJ_FROM else "estimate"] for n, vals in OLD.items() for y, v in zip(YEARS_O, vals)]
write_csv(os.path.join(HERE, NAME + ".csv"), ["year", "age group", "population (billion)", "status"], rows)
