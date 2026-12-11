# Chart 12: HDI of India and large Asian economies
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
NAME = "chart-12-india-and-asian-peers"
# Human Development Index, India and five large Asian economies, 1990-2025. UNDP, Human Development Report 2026.
import matplotlib.patheffects as pe
X = list(range(1990, 2026))
HDI = {
    "India": [0.436, 0.440, 0.446, 0.452, 0.459, 0.466, 0.473, 0.479, 0.488, 0.498, 0.505, 0.508, 0.515, 0.528, 0.537, 0.546, 0.556, 0.565, 0.573, 0.578, 0.589, 0.601, 0.609, 0.615, 0.625, 0.632, 0.643, 0.649, 0.648, 0.651, 0.652, 0.646, 0.676, 0.692, 0.699, 0.700],
    "China": [0.492, 0.501, 0.512, 0.523, 0.533, 0.544, 0.556, 0.567, 0.578, 0.588, 0.599, 0.609, 0.620, 0.631, 0.643, 0.654, 0.666, 0.679, 0.689, 0.700, 0.709, 0.717, 0.724, 0.732, 0.741, 0.749, 0.757, 0.764, 0.773, 0.781, 0.786, 0.794, 0.800, 0.806, 0.809, 0.813],
    "Viet Nam": [0.496, 0.506, 0.518, 0.529, 0.541, 0.554, 0.565, 0.577, 0.588, 0.596, 0.603, 0.612, 0.618, 0.625, 0.630, 0.643, 0.651, 0.657, 0.664, 0.671, 0.680, 0.686, 0.694, 0.699, 0.706, 0.710, 0.717, 0.720, 0.727, 0.735, 0.745, 0.743, 0.753, 0.761, 0.765, 0.769],
    "Indonesia": [0.530, 0.536, 0.544, 0.553, 0.563, 0.573, 0.583, 0.593, 0.589, 0.593, 0.598, 0.606, 0.615, 0.623, 0.622, 0.636, 0.643, 0.648, 0.651, 0.661, 0.668, 0.676, 0.683, 0.687, 0.691, 0.699, 0.703, 0.710, 0.712, 0.731, 0.727, 0.725, 0.746, 0.750, 0.753, 0.756],
    "Bangladesh": [0.394, 0.392, 0.408, 0.416, 0.423, 0.431, 0.439, 0.447, 0.456, 0.464, 0.473, 0.482, 0.491, 0.499, 0.507, 0.516, 0.523, 0.529, 0.533, 0.546, 0.556, 0.567, 0.578, 0.584, 0.595, 0.616, 0.627, 0.629, 0.641, 0.651, 0.656, 0.654, 0.674, 0.675, 0.678, 0.681],
    "Pakistan": [0.396, 0.400, 0.406, 0.408, 0.412, 0.416, 0.420, 0.423, 0.428, 0.433, 0.437, 0.444, 0.450, 0.458, 0.471, 0.480, 0.487, 0.493, 0.492, 0.494, 0.496, 0.500, 0.504, 0.507, 0.516, 0.522, 0.530, 0.531, 0.532, 0.539, 0.538, 0.544, 0.547, 0.552, 0.559, 0.560]
}
GREEN, SLATE = "#00897B", "#7A7F8A"
COL = {"India": NAVY, "China": RED, "Viet Nam": GREEN, "Indonesia": GOLD, "Bangladesh": SKY, "Pakistan": SLATE}
ORDER = sorted(HDI, key=lambda c: -HDI[c][-1])

def spread(vals, gap):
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
    for c in ORDER[::-1]:
        ax.plot(X, HDI[c], color=COL[c], lw=9 if c == "India" else 4, solid_capstyle="round", zorder=4 if c == "India" else 5)
        ax.plot(2025, HDI[c][-1], "o", color=COL[c], ms=19 if c == "India" else 12, mec="white", mew=2, zorder=6)
        ax.plot(1990, HDI[c][0], "o", color=COL[c], ms=19 if c == "India" else 12, mec="white", mew=2, zorder=6)
    for c, p in zip(ORDER, spread([HDI[c][-1] for c in ORDER], 0.03)):
        ax.text(2026, p, f"{c} {HDI[c][-1]:.3f}", color=COL[c], fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE, ha="left", va="center",
                zorder=7, path_effects=[pe.withStroke(linewidth=8, foreground="white")])
    s0 = sorted(HDI, key=lambda c: -HDI[c][0])
    for c, p in zip(s0, spread([HDI[c][0] for c in s0], 0.03)):
        ax.text(1989, p, f"{HDI[c][0]:.3f}", color=COL[c], fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE, ha="right", va="center")
    ax.axhline(0.700, color=INK, lw=2.2, dashes=(1, 1.6), zorder=1)
    ax.set_xlim(1985.5, 2038.5); ax.set_ylim(0.35, 0.84)
    ax.set_xticks(range(1990, 2026, 5)); ax.set_yticks([0.4, 0.5, 0.6, 0.7, 0.8])

compose(plot, "India reached 0.700 sixteen years after China and nine after Indonesia",
        "Human Development Index, India and five large Asian economies, 1990 to 2025",
        "Source: UNDP, Human Development Report 2026.\nNote: The dotted line marks 0.700, the threshold for high human development.\nRead more: movingfrontiers.substack.com/india-a-less-uncertain-glory",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["year"] + list(HDI), [[x] + [HDI[c][i] for c in HDI] for i, x in enumerate(X)])
