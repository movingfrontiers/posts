# Chart 17: HDI of India and its South Asian neighbours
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
NAME = "chart-17-india-and-neighbours-hdi"
# Human Development Index, India and its seven South Asian neighbours, 2011-2025.
# UNDP, Human Development Report 2026.
X = list(range(2011, 2026))
HDI = {
    "India": [0.601, 0.609, 0.615, 0.625, 0.632, 0.643, 0.649, 0.648, 0.651, 0.652, 0.646, 0.676, 0.692, 0.699, 0.700],
    "Afghanistan": [0.475, 0.485, 0.493, 0.498, 0.497, 0.496, 0.497, 0.499, 0.507, 0.501, 0.486, 0.496, 0.501, 0.501, 0.502],
    "Bangladesh": [0.567, 0.578, 0.584, 0.595, 0.616, 0.627, 0.629, 0.641, 0.651, 0.656, 0.654, 0.674, 0.675, 0.678, 0.681],
    "Bhutan": [0.604, 0.611, 0.618, 0.628, 0.639, 0.649, 0.657, 0.668, 0.681, 0.690, 0.694, 0.693, 0.695, 0.705, 0.710],
    "Maldives": [0.716, 0.723, 0.729, 0.737, 0.740, 0.743, 0.749, 0.753, 0.758, 0.736, 0.745, 0.767, 0.771, 0.777, 0.780],
    "Nepal": [0.556, 0.561, 0.565, 0.569, 0.572, 0.579, 0.589, 0.599, 0.606, 0.601, 0.599, 0.611, 0.625, 0.629, 0.633],
    "Pakistan": [0.500, 0.504, 0.507, 0.516, 0.522, 0.530, 0.531, 0.532, 0.539, 0.538, 0.544, 0.547, 0.552, 0.559, 0.560],
    "Sri Lanka": [0.754, 0.762, 0.766, 0.770, 0.772, 0.775, 0.779, 0.783, 0.780, 0.782, 0.775, 0.772, 0.771, 0.776, 0.779]
}
GREEN, SLATE = "#00897B", "#7A7F8A"
COL = {"India": NAVY, "Bangladesh": RED, "Bhutan": GREEN, "Sri Lanka": GOLD, "Maldives": SKY,
       "Nepal": SLATE, "Pakistan": SLATE, "Afghanistan": SLATE}
Z = {"India": 4, "Bangladesh": 7, "Bhutan": 6, "Sri Lanka": 5, "Maldives": 5.2}
ORDER = sorted(HDI, key=lambda c: -HDI[c][-1])

def spread(vals, gap):
    # move label positions apart until neighbours are at least `gap` apart, keeping their order
    p = list(vals)
    for _ in range(400):
        moved = False
        for i in range(len(p) - 1):
            d = gap - (p[i] - p[i + 1])
            if d > 1e-9:
                p[i] += d / 2; p[i + 1] -= d / 2; moved = True
        if not moved:
            break
    return p

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    # India is drawn first as the widest line; its neighbours are thinner and sit on top, so both stay visible
    # in the years when two countries are almost level
    for c in ORDER[::-1]:
        lw = 9 if c == "India" else 4
        ax.plot(X, HDI[c], color=COL[c], lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=Z.get(c, 3))
        for x in (X[0], X[-1]):
            ax.plot(x, HDI[c][X.index(x)], "o", color=COL[c], ms=19 if c == "India" else 12, mec="white", mew=2,
                    zorder=Z.get(c, 3) + 0.5)
    for c, p in zip(ORDER, spread([HDI[c][-1] for c in ORDER], 0.019)):
        ax.text(2025.45, p, f"{c} {HDI[c][-1]:.3f}", color=COL[c], fontfamily=CALIBRI, fontweight="bold",
                fontsize=S_VALUE, ha="left", va="center")
    for c, p in zip(sorted(HDI, key=lambda c: -HDI[c][0]), spread(sorted((HDI[c][0] for c in HDI), reverse=True), 0.019)):
        ax.text(2010.55, p, f"{HDI[c][0]:.3f}", color=COL[c], fontfamily=CALIBRI, fontweight="bold",
                fontsize=S_VALUE, ha="right", va="center")
    ax.set_xlim(2009.2, 2030.6); ax.set_ylim(0.455, 0.795)
    ax.set_xticks(range(2011, 2026, 2)); ax.set_yticks([0.5, 0.6, 0.7])
    ax.set_yticklabels(["0.5", "0.6", "0.7"])

compose(plot, "India ranks fourth of eight in South Asia, as it did in 2011",
        "Human Development Index in South Asia, 2011 to 2025",
        "Source: UNDP, Human Development Report 2026.\nRead more: movingfrontiers.substack.com/india-a-less-uncertain-glory",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["year"] + list(HDI),
          [[x] + [HDI[c][i] for c in HDI] for i, x in enumerate(X)])
