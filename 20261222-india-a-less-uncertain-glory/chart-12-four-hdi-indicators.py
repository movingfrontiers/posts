# Chart 12: The four indicators behind India's HDI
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
NAME = "chart-12-four-hdi-indicators"
# The four indicators behind India's HDI, 1990-2025. UNDP, Human Development Report 2026.
X = list(range(1990, 2026))
LE = [58.62, 59.03, 59.45, 59.82, 60.24, 60.63, 61.03, 61.44, 61.85, 62.28, 62.75, 63.16, 63.65, 64.09, 64.48, 64.94, 65.37, 65.80, 66.25, 66.70, 67.16, 67.62, 68.08, 68.50, 68.93, 69.33, 69.71, 70.07, 70.42, 70.75, 70.16, 67.28, 71.70, 72.00, 72.23, 72.48]
EYS = [7.432, 7.551, 7.671, 7.794, 7.919, 8.045, 8.048, 8.074, 8.285, 8.496, 8.707, 8.604, 8.803, 9.421, 9.689, 9.956, 10.224, 10.492, 10.796, 10.729, 11.066, 11.487, 11.750, 11.803, 12.159, 12.263, 12.685, 12.538, 11.851, 11.795, 12.174, 12.439, 13.028, 13.030, 13.368, 13.021]
MYS = [2.772, 2.875, 2.978, 3.081, 3.185, 3.288, 3.456, 3.625, 3.793, 3.962, 4.131, 4.207, 4.284, 4.361, 4.438, 4.515, 4.621, 4.728, 4.835, 4.942, 5.048, 5.284, 5.385, 5.486, 5.587, 5.687, 5.788, 5.997, 6.207, 6.281, 6.445, 6.485, 6.526, 7.327, 7.327, 7.327]
GNI = [2181, 2156, 2227, 2288, 2392, 2522, 2661, 2720, 2833, 3025, 3075, 3167, 3233, 3426, 3635, 3859, 4103, 4367, 4430, 4709, 5011, 5209, 5402, 5667, 6015, 6419, 6867, 7254, 7639, 7862, 7299, 7955, 8484, 9183, 9686, 10332]
PANELS = [("Life expectancy at birth, years", LE, "{:.1f}"),
          ("Expected years of schooling", EYS, "{:.1f}"),
          ("Mean years of schooling", MYS, "{:.1f}"),
          ("GNI per capita, 2021 PPP dollars", GNI, "{:,.0f}")]

def plot(fig):
    gs = fig.add_gridspec(2, 2, hspace=0.42, wspace=0.16, left=0, right=1, top=1, bottom=0)
    for k, (head, y, fmt) in enumerate(PANELS):
        ax = fig.add_subplot(gs[k // 2, k % 2]); style_axes(ax)
        lo, hi = min(y), max(y); pad = (hi - lo)
        ax.plot(X, y, color=NAVY, lw=6, solid_capstyle="round", zorder=3)
        for x in (1990, 2025):
            ax.plot(x, y[x - 1990], "o", color=NAVY, ms=14, zorder=4)
        ax.text(1990, y[0] + 0.10 * pad, fmt.format(y[0]), color=NAVY, fontfamily=CALIBRI, fontweight="bold",
                fontsize=S_VALUE, ha="left", va="bottom")
        ax.text(2025, y[-1] + 0.10 * pad, fmt.format(y[-1]), color=NAVY, fontfamily=CALIBRI, fontweight="bold",
                fontsize=S_VALUE, ha="right", va="bottom")
        ax.set_xlim(1988.5, 2026.5); ax.set_ylim(lo - 0.10 * pad, hi + 0.38 * pad)
        ax.set_xticks([1990, 2000, 2010, 2020])
        ax.text(0, 1.0, head, transform=ax.transAxes, color=INK, fontsize=S_LABEL, fontweight="bold",
                ha="left", va="bottom")

compose(plot, "Every HDI indicator has risen since 1990",
        "India's four HDI indicators, 1990 to 2025",
        "Source: UNDP, Human Development Report 2026; UNESCO Institute for Statistics.\nNote: Mean years of schooling steps up in 2023 because the source survey changes, from the Periodic Labour Force Survey to the Comprehensive Annual Modular Survey. Life expectancy dips in 2021 with the pandemic.\nRead more: movingfrontiers.substack.com/india-a-less-uncertain-glory",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"),
          ["year", "life expectancy at birth (years)", "expected years of schooling", "mean years of schooling",
           "GNI per capita (2021 PPP $)"], [list(r) for r in zip(X, LE, EYS, MYS, GNI)])
