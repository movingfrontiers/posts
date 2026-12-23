# 261202-fig-18-income-shares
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
NAME = "261202-fig-18-income-shares"
W, H = 2160, 1620                      # landscape canvas: wider than tall
# Malaysia, share of household income held by the top and the bottom 20 percent of the population, percent,
# household survey years: World Bank, World Development Indicators (Poverty and Inequality Platform).
# Gini index: 48.5 in 1984 and 40.7 in 2021.
YEARS = [1984, 1987, 1989, 1992, 1995, 1997, 2003, 2006, 2008, 2011, 2013, 2015, 2018, 2021]
TOP = [53.8, 52.7, 52.0, 53.1, 53.8, 54.3, 51.7, 50.3, 50.8, 49.2, 47.7, 47.3, 47.3, 46.9]
BOT = [4.6, 4.9, 5.1, 4.7, 4.5, 4.4, 4.6, 5.0, 4.8, 5.2, 5.8, 5.8, 5.7, 5.9]
RATIO = [t / b for t, b in zip(TOP, BOT)]

assert len(YEARS) == len(TOP) == len(BOT) == 14
assert (round(RATIO[0]), round(RATIO[-1])) == (12, 8), "the top fifth earned 12 times the bottom fifth in 1984 and 8 times in 2021"

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    for vals, col, name, dy in ((TOP, NAVY, "Top 20 percent", 3.2), (BOT, GOLD, "Bottom 20 percent", 3.2)):
        ax.plot(YEARS, vals, color=col, lw=6.5, marker="o", ms=11, solid_capstyle="round", zorder=3)
        ax.text(1984 if col == NAVY else 1985.2, vals[0] + dy, name, color=col, fontfamily=CALIBRI, fontweight="bold",
                fontsize=S_HEAD, ha="left", va="bottom")
        for i, ha, dx in ((0, "right", -0.7), (-1, "left", 0.7)):
            ax.text(YEARS[i] + dx, vals[i], f"{vals[i]:.0f}%", color=col, fontfamily=CALIBRI, fontweight="bold",
                    fontsize=S_VALUE, ha=ha, va="center")
    for i, x in ((0, 1984), (-1, 2021)):                 # the gap between the two, as a multiple
        ax.plot([x, x], [BOT[i] + 2.4, TOP[i] - 2.4], color=INK, lw=2.6, dashes=(1, 1.6), zorder=2)
        ax.text(x + (0.7 if i == 0 else -0.7), (TOP[i] + BOT[i]) / 2, f"{RATIO[i]:.0f} times", color=INK,
                fontfamily=CALIBRI, fontweight="bold", fontsize=S_HEAD, ha="left" if i == 0 else "right", va="center")
    ax.set_xlim(1980.2, 2024.8); ax.set_ylim(0, 64)
    ax.set_xticks([1984, 1990, 2000, 2010, 2021]); ax.set_yticks([0, 20, 40, 60]); ax.spines["bottom"].set_bounds(1984, 2021)

compose(plot, "The gap has narrowed, not closed",
        "Share of household income in Malaysia, percent",
        "Source: World Bank, World Development Indicators.\n"
        "Note: Household survey years.\n"
        "Read more: movingfrontiers.substack.com/seeing-malaysia-differently",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"),
          ["survey year", "income share of top 20% (%)", "income share of bottom 20% (%)", "top 20% as a multiple of bottom 20%"],
          [[y, t, b, round(r, 1)] for y, t, b, r in zip(YEARS, TOP, BOT, RATIO)])
