# 261202-fig-9-sdg-scorecard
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
NAME = "261202-fig-9-sdg-scorecard"
W, H = 2160, 1620                      # landscape canvas: wider than tall
# Sustainable Development Goal targets by status, percent.
# World: United Nations, The Sustainable Development Goals Report 2025, assessment of targets with data
# (the five shares sum to 101 because of rounding). Malaysia: Voluntary National Review 2025, figure 1.4
# (Pusat SDG Negara): 43 percent of targets on track. The two assessments use different methods.
ORANGE, AMBER, PALE = "#EE8A45", "#F6CB6E", "#D5D9E2"
WORLD = [("On track", 18, NAVY, "white"), ("Moderate progress", 17, SKY, INK), ("Marginal progress", 31, AMBER, INK),
         ("Stagnation", 17, ORANGE, INK), ("Regression", 18, RED, "white")]
MALAYSIA = [("On track", 43, NAVY, "white"), ("Not yet on track", 57, PALE, INK)]

assert sum(v for _, v, _, _ in WORLD) == 101 and sum(v for _, v, _, _ in MALAYSIA) == 100
assert MALAYSIA[0][1] > 2 * WORLD[0][1], "the post says more than double the global share"

def plot(fig):
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 1); ax.axis("off")
    xw = 100 * WORLD[0][1] / 101                          # the world's on-track share, carried down for comparison
    def bar(y, h, segs, names):
        tot = sum(v for _, v, _, _ in segs); left = 0.0
        for name, v, col, ink in segs:
            wdt = 100 * v / tot
            ax.barh(y, wdt, h, left=left, color=col, lw=0, zorder=3)
            if left: ax.plot([left, left], [y - h / 2, y + h / 2], color="white", lw=2.5, zorder=4)
            mid = left + wdt / 2 if not (names and left == 0) else (xw + wdt) / 2     # clear of the dotted line
            ax.text(mid, y, f"{name}\n{v}%" if names else f"{v}%", color=ink, fontfamily=CALIBRI,
                    fontweight="bold", fontsize=S_HEAD, ha="center", va="center", linespacing=1.1, zorder=5)
            left += wdt
    ax.text(0, 0.985, "World", color=INK, fontfamily=ARIAL, fontweight="bold", fontsize=54 * PX, ha="left", va="top")
    x = 0.0                                              # key for the five world categories
    for name, v, col, ink in WORLD:
        ax.barh(0.865, 1.6, 0.03, left=x, color=col, lw=0)
        t = ax.text(x + 2.2, 0.865, name, color=LABEL, fontfamily=CALIBRI, fontsize=38 * PX, ha="left",
                    va="center_baseline")
        fig.canvas.draw(); x = t.get_window_extent().transformed(ax.transData.inverted()).x1 + 1.9
    bar(0.70, 0.22, WORLD, False)
    ax.text(0, 0.455, "Malaysia", color=RED, fontfamily=ARIAL, fontweight="bold", fontsize=54 * PX, ha="left", va="top")
    bar(0.24, 0.22, MALAYSIA, True)
    ax.plot([xw, xw], [0.59, 0.035], color=INK, lw=2.6, dashes=(1, 1.6), zorder=6)
    ax.plot([xw, xw], [0.13, 0.35], color="white", lw=2.6, dashes=(1, 1.6), zorder=7)     # white where it crosses navy
    ax.text(xw + 1.2, 0.055, f"World: {WORLD[0][1]}% on track", color=INK, fontfamily=CALIBRI, fontweight="bold",
            fontsize=42 * PX, ha="left", va="center")

compose(plot, "The progress score card",
        "Sustainable Development Goal targets by status, 2025, percent",
        "Source: United Nations, The Sustainable Development Goals Report 2025; Malaysia, Voluntary National "
        "Review 2025.\n"
        "Note: The two assessments use different methods and are not strictly comparable. The world shares sum "
        "to 101 because of rounding.\n"
        "Read more: movingfrontiers.substack.com/seeing-malaysia-differently",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["assessment", "status", "share of targets (%)"],
          [["World", n, v] for n, v, _, _ in WORLD] + [["Malaysia", n, v] for n, v, _, _ in MALAYSIA])
