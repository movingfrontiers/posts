# 261202-fig-15-export-ratio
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
NAME = "261202-fig-15-export-ratio"
W, H = 2160, 1620                      # landscape canvas: wider than tall
import matplotlib.patheffects as pe
# Malaysia, exports of goods and services, percent of GDP, 1990 to 2025: World Bank, World Development Indicators.
YEARS = list(range(1990, 2026))
EXP = [74.5, 77.8, 76.0, 78.9, 89.2, 94.1, 91.6, 93.3, 115.7, 121.3, 119.8, 110.4, 108.3, 106.9, 115.4, 112.9, 112.2,
       106.2, 99.5, 91.4, 86.9, 85.3, 79.3, 75.6, 73.8, 69.4, 66.8, 70.0, 68.6, 65.3, 61.6, 70.6, 76.8, 68.7, 71.3, 71.0]
PEAK = int(np.argmax(EXP))

assert len(EXP) == len(YEARS) and YEARS[PEAK] == 1999 and EXP[PEAK] == 121.3
assert round(100 * (1 - EXP[-1] / EXP[PEAK])) == 41, "export intensity is about two-fifths below its peak"
assert EXP[-1] < EXP[0], "and below where it stood in 1990"

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    ax.plot([1989.4, 2025.6], [100, 100], color=INK, lw=2.6, dashes=(1, 1.6), zorder=1)
    ax.plot(YEARS, EXP, color=NAVY, lw=6.5, solid_capstyle="round", solid_joinstyle="round", zorder=3)
    for i, lab, dx, dy, ha in ((PEAK, f"{EXP[PEAK]:.0f}% in {YEARS[PEAK]}", 1.0, 3.0, "left"),
                               (len(EXP) - 1, f"{EXP[-1]:.0f}% in {YEARS[-1]}", 0.0, 6.0, "right"),
                               (0, f"{EXP[0]:.0f}% in {YEARS[0]}", 0.0, -6.5, "left")):
        ax.plot(YEARS[i], EXP[i], "o", ms=16, color=NAVY, zorder=4)
        ax.text(YEARS[i] + dx, EXP[i] + dy, lab, color=NAVY, fontfamily=CALIBRI, fontweight="bold", fontsize=S_HEAD,
                ha=ha, va="bottom" if dy > 0 else "top")
    ax.text(2025.6, 102.5, "Exports equal to GDP", color=LABEL, fontfamily=CALIBRI, fontsize=42 * PX, ha="right", va="bottom")
    ax.set_xlim(1989.4, 2025.6); ax.set_ylim(0, 132)
    ax.set_xticks(range(1990, 2026, 5)); ax.set_yticks([0, 25, 50, 75, 100, 125])

compose(plot, "Less export-intensive than in 2000",
        "Malaysia's exports of goods and services, percent of GDP",
        "Source: World Bank, World Development Indicators.\n"
        "Read more: movingfrontiers.substack.com/seeing-malaysia-differently",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["year", "exports of goods and services (% of GDP)"],
          [[y, v] for y, v in zip(YEARS, EXP)])
