# Chart 10: India's HDI, 1990 to 2025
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
NAME = "chart-10-india-hdi-crosses-high"
# Human Development Index, 1990-2025. UNDP, Human Development Report 2026 (released 1 December 2026),
# composite indices time series.
X = list(range(1990, 2026))
IND = [0.436, 0.440, 0.446, 0.452, 0.459, 0.466, 0.473, 0.479, 0.488, 0.498, 0.505, 0.508, 0.515, 0.528, 0.537, 0.546, 0.556, 0.565, 0.573, 0.578, 0.589, 0.601, 0.609, 0.615, 0.625, 0.632, 0.643, 0.649, 0.648, 0.651, 0.652, 0.646, 0.676, 0.692, 0.699, 0.700]
WORLD = [0.607, 0.609, 0.613, 0.616, 0.619, 0.624, 0.630, 0.635, 0.640, 0.645, 0.651, 0.656, 0.661, 0.668, 0.673, 0.680, 0.686, 0.692, 0.696, 0.699, 0.705, 0.711, 0.716, 0.720, 0.725, 0.729, 0.733, 0.737, 0.740, 0.744, 0.741, 0.742, 0.754, 0.760, 0.763, 0.764]

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    for y in (0.550, 0.700):
        ax.plot([1988.6, 2025.9], [y, y], color=INK, lw=2.2, dashes=(1, 1.6), zorder=1)
    ax.text(1988.8, 0.706, "High human development starts at 0.700", color=GREY_TXT, fontsize=S_LABEL,
            ha="left", va="bottom")
    ax.text(1988.8, 0.556, "Medium starts at 0.550", color=GREY_TXT, fontsize=S_LABEL, ha="left", va="bottom")
    ax.plot(X, WORLD, color=SKY, lw=5, solid_capstyle="round", zorder=2)
    ax.plot(X, IND, color=NAVY, lw=7, solid_capstyle="round", zorder=3)
    for x in (1990, 2025):
        ax.plot(x, IND[x - 1990], "o", color=NAVY, ms=15, zorder=4)
    ax.plot(2025, WORLD[-1], "o", color=SKY, ms=13, zorder=4)
    ax.text(1990, IND[0] - 0.012, f"{IND[0]:.3f}", color=NAVY, fontfamily=CALIBRI, fontweight="bold",
            fontsize=S_VALUE, ha="center", va="top")
    ax.text(2026.3, IND[-1], f"India\n{IND[-1]:.3f}", color=NAVY, fontfamily=CALIBRI, fontweight="bold",
            fontsize=S_VALUE, ha="left", va="center", linespacing=1.05)
    ax.text(2026.3, WORLD[-1], f"World\n{WORLD[-1]:.3f}", color=SKY, fontfamily=CALIBRI, fontweight="bold",
            fontsize=S_VALUE, ha="left", va="center", linespacing=1.05)
    ax.set_xlim(1988.6, 2031.5); ax.set_ylim(0.40, 0.80)
    ax.set_xticks(range(1990, 2026, 5)); ax.set_yticks([0.4, 0.5, 0.6, 0.7, 0.8])
    ax.set_yticklabels(["0.4", "0.5", "0.6", "0.7", "0.8"])

compose(plot, "India enters high human development",
        "Human Development Index, 1990 to 2025",
        "Source: UNDP, Human Development Report 2026.\nRead more: movingfrontiers.substack.com/india-a-less-uncertain-glory",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["year", "HDI India", "HDI World"],
          [[x, i, w] for x, i, w in zip(X, IND, WORLD)])
