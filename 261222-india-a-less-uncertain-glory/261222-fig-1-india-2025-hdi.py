# Chart 1: India's 2025 Human Development Index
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
    if unit:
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
NAME = "261222-fig-1-india-2025-hdi"
# How the HDI is built, worked through with India's values for 2025.
# UNDP, Human Development Report 2026: indicators from the composite indices time series, goalposts from the
# technical notes (life expectancy 20 to 85 years; expected years of schooling 0 to 18; mean years of schooling
# 0 to 15; GNI per capita 100 to 75,000 in 2021 PPP dollars, in logarithms).
LE, EYS, MYS, GNI = 72.48, 13.021, 7.327, 10332
I_LE, I_EYS, I_MYS = (LE - 20) / (85 - 20), EYS / 18, MYS / 15
I_H, I_E = I_LE, (I_EYS + I_MYS) / 2
I_I = (np.log(GNI) - np.log(100)) / (np.log(75000) - np.log(100))
HDI = (I_H * I_E * I_I) ** (1 / 3)
IND = [(70, 89, "Life expectancy at birth", f"{LE:.1f} years", "Floor 20, cap 85 years"),
       (47, 66, "Expected years of schooling", f"{EYS:.1f} years", "Floor 0, cap 18 years"),
       (24, 43, "Mean years of schooling", f"{MYS:.1f} years", "Floor 0, cap 15 years"),
       (1, 20, "GNI per capita", f"{GNI:,.0f} dollars", "Floor 100, cap 75,000 dollars")]
DIM = [(70, 89, "Health", I_H, GOLD), (35.5, 54.5, "Education", I_E, NAVY), (1, 20, "Income", I_I, SKY)]

def plot(fig):
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 96); ax.axis("off")
    for x, t in ((0, "Four indicators"), (54, "Three indices"), (84, "The HDI")):
        ax.text(x, 95.6, t, fontsize=S_LABEL, fontweight="bold", color=INK, ha="left", va="top")
    for y0, y1, name, val, goal in IND:
        ax.add_patch(plt.Rectangle((0, y0), 38, y1 - y0, fc=BAND, ec="none", zorder=2))
        ax.text(1.6, y1 - 2.6, name, fontsize=S_LABEL, color=INK, ha="left", va="top", zorder=3)
        ax.text(1.6, y0 + 2.6, val, fontsize=S_HEAD * 1.25, color=NAVY, fontfamily=CALIBRI, fontweight="bold",
                ha="left", va="bottom", zorder=3)
    for y0, y1, name, val, col in DIM:
        ax.add_patch(plt.Rectangle((54, y0), 22, y1 - y0, fc=col, ec="none", zorder=2))
        ax.text(55.6, y1 - 2.6, name, fontsize=S_LABEL, fontweight="bold", color="white", ha="left", va="top", zorder=3)
        ax.text(55.6, y0 + 2.6, f"{val:.3f}", fontsize=S_HEAD * 1.25, color="white", fontfamily=CALIBRI,
                fontweight="bold", ha="left", va="bottom", zorder=3)
    ax.add_patch(plt.Rectangle((84, 28), 16, 34, fc=INK, ec="none", zorder=2))
    ax.text(85.6, 59.4, "HDI", fontsize=S_LABEL, fontweight="bold", color="white", ha="left", va="top", zorder=3)
    ax.text(85.6, 30.6, f"{HDI:.3f}", fontsize=S_HEAD * 1.25, color="white", fontfamily=CALIBRI, fontweight="bold",
            ha="left", va="bottom", zorder=3)
    L = dict(color=INK, lw=2.6, solid_capstyle="butt", zorder=1)
    ax.plot([38, 54], [79.5, 79.5], **L)                      # life expectancy -> health
    ax.plot([38, 48, 48, 38], [56.5, 56.5, 33.5, 33.5], **L)  # two schooling indicators ...
    ax.plot([48, 54], [45, 45], **L)                          # ... -> education
    ax.plot([38, 54], [10.5, 10.5], **L)                      # income -> income index
    ax.plot([76, 80, 80, 76], [79.5, 79.5, 10.5, 10.5], **L)  # three indices ...
    ax.plot([76, 84], [45, 45], **L)                          # ... -> HDI
    V = dict(fontsize=S_VALUE, color=NAVY, fontfamily=CALIBRI, fontweight="bold", ha="left", va="bottom")
    ax.text(39, 57.2, f"{I_EYS:.3f}", **V); ax.text(39, 34.2, f"{I_MYS:.3f}", **V)
    T = dict(fontsize=S_TICK, color=GREY_TXT, ha="center")
    ax.text(43, 45, "average", va="center", **T)
    ax.text(46, 11.6, "in logarithms", va="bottom", **T)
    ax.text(92, 26, "geometric mean\nof the three", va="top", linespacing=1.3, **T)

compose(plot, "India’s 2025 Human Development Index",
        "",
        "Source: UNDP, Human Development Report 2026.\nNote: GNI per capita is in 2021 PPP dollars.\nRead more: movingfrontiers.substack.com/india-a-less-uncertain-glory",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["item", "India 2025", "floor", "cap", "index"],
          [["Life expectancy at birth (years)", LE, 20, 85, round(I_LE, 4)],
           ["Expected years of schooling", EYS, 0, 18, round(I_EYS, 4)],
           ["Mean years of schooling", MYS, 0, 15, round(I_MYS, 4)],
           ["GNI per capita (2021 PPP $, in logs)", GNI, 100, 75000, round(I_I, 4)],
           ["Health index", "", "", "", round(I_H, 4)], ["Education index", "", "", "", round(I_E, 4)],
           ["Income index", "", "", "", round(I_I, 4)], ["HDI (geometric mean)", "", "", "", round(HDI, 4)]])
