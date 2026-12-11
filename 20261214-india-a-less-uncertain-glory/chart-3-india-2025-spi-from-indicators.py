# Chart 3: From 57 indicators to one index, India's 2025 Social Progress Index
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
NAME = "chart-3-india-2025-spi-from-indicators"
# How the Social Progress Index is built, from its 57 indicators up, with India's scores for 2025.
# Social Progress Imperative, 2026 Global Social Progress Index. Indicators are combined into twelve components with
# weights from principal component analysis; a dimension is the simple average of its four components; the index
# is the simple average of the three dimensions. The indicator counts follow the 2026 framework.
COMP = [("Nutrition and medical care", 70.08), ("Water and sanitation", 66.47), ("Housing", 76.37), ("Safety", 76.34), ("Basic education", 68.00), ("Information and communications", 63.36), ("Health", 48.95), ("Environmental quality", 38.56), ("Rights and voice", 52.39), ("Freedom and choice", 63.90), ("Inclusive society", 43.56), ("Advanced education", 37.48)]
N_IND = [6, 4, 4, 5, 5, 4, 5, 4, 5, 5, 5, 5]          # indicators per component, 57 in all
DIMS = [("Basic needs", GOLD), ("Foundations of wellbeing", NAVY), ("Opportunity", SKY)]
D = [float(np.mean([c[1] for c in COMP[i * 4:i * 4 + 4]])) for i in range(3)]
SPI = float(np.mean(D))
assert sum(N_IND) == 57
STEPS = ["Indicators to components: weights set by principal component analysis",
         "Components to dimensions: simple average",
         "Dimensions to index: simple average"]

def badge(ax, x, y, n):
    ax.plot(x, y, "o", ms=S_TICK * 1.3, color=INK, zorder=6, clip_on=False)
    ax.text(x, y - 0.12, str(n), fontsize=S_TICK * 0.8, fontweight="bold", color="white", ha="center", va="center", zorder=7)

def plot(fig):
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(-17.5, 96); ax.axis("off")
    for x, t in ((0, "57 indicators"), (21, "12 components"), (64.5, "3 dimensions"), (88.8, "The SPI")):
        ax.text(x, 95.6, t, fontsize=S_LABEL, fontweight="bold", color=INK, ha="left", va="top")
    for x, n in ((18.3, 1), (62.2, 2), (86.3, 3)):
        badge(ax, x, 94.0, n)
    L = dict(color=INK, lw=2.6, solid_capstyle="butt", zorder=1)
    h, gap, top = 6.1, 0.9, 89.0
    sq, sg = 1.9, 0.52
    for g in range(3):
        g_top = top - g * (4 * h + 3 * gap + 3.4)
        g_bot = g_top - (4 * h + 3 * gap)
        nm, col = DIMS[g]
        for k in range(4):
            name, val = COMP[g * 4 + k]
            y1 = g_top - k * (h + gap); y0 = y1 - h; ym = (y0 + y1) / 2
            n = N_IND[g * 4 + k]
            for j in range(n):                                   # one small square per indicator
                ax.add_patch(plt.Rectangle((j * (sq + sg), ym - 1.75), sq, 3.5, fc=col, ec="none", alpha=0.75, zorder=2))
            ax.plot([n * (sq + sg) + 0.2, 21], [ym, ym], **L)
            ax.add_patch(plt.Rectangle((21, y0), 39, h, fc=BAND, ec="none", zorder=2))
            ax.text(22.0, ym, name, fontsize=S_TICK, color=INK, ha="left", va="center", zorder=3)
            ax.text(59.0, ym - 0.15, f"{val:.1f}", fontsize=S_VALUE, color=NAVY, fontfamily=CALIBRI,
                    fontweight="bold", ha="right", va="center", zorder=3)
        mid = (g_top + g_bot) / 2
        ax.plot([60, 62.2, 62.2, 60], [g_top - h / 2, g_top - h / 2, g_bot + h / 2, g_bot + h / 2], **L)
        ax.plot([62.2, 64.5], [mid, mid], **L)
        ax.add_patch(plt.Rectangle((64.5, mid - 9.5), 20, 19, fc=col, ec="none", zorder=2))
        ax.text(65.7, mid + 7.2, nm.replace(" of ", " of\n"), fontsize=S_LABEL, fontweight="bold", color="white",
                ha="left", va="top", linespacing=1.15, zorder=3)
        ax.text(65.7, mid - 7.2, f"{D[g]:.1f}", fontsize=S_HEAD * 1.25, color="white", fontfamily=CALIBRI,
                fontweight="bold", ha="left", va="bottom", zorder=3)
        ax.plot([84.5, 86.3], [mid, mid], **L)
        if g == 0: y_hi = mid
        if g == 2: y_lo = mid
        if g == 1: y_mid = mid
    ax.plot([86.3, 86.3], [y_lo, y_hi], **L); ax.plot([86.3, 88.8], [y_mid, y_mid], **L)
    ax.add_patch(plt.Rectangle((88.8, y_mid - 17), 11.2, 34, fc=INK, ec="none", zorder=2))
    ax.text(89.8, y_mid + 14.4, "SPI", fontsize=S_LABEL, fontweight="bold", color="white", ha="left", va="top", zorder=3)
    ax.text(89.8, y_mid - 14.4, f"{SPI:.1f}", fontsize=S_HEAD * 1.25, color="white", fontfamily=CALIBRI,
            fontweight="bold", ha="left", va="bottom", zorder=3)
    for i, t in enumerate(STEPS):
        y = -4.2 - i * 5.9
        badge(ax, 1.6, y, i + 1)
        ax.text(4.4, y, t, fontsize=S_TICK, color=INK, ha="left", va="center")

compose(plot, "From 57 indicators to one index: India\u2019s 2025 Social Progress Index",
        "",
        "Source: Social Progress Imperative, 2026 Global Social Progress Index.\nNote: Each small square is one indicator. Scores run from 0 to 100.\nRead more: movingfrontiers.substack.com/india-a-less-uncertain-glory",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["level", "item", "indicators", "India 2025"],
          [["component", n, N_IND[i], v] for i, (n, v) in enumerate(COMP)]
          + [["dimension", DIMS[i][0], sum(N_IND[i * 4:i * 4 + 4]), round(D[i], 2)] for i in range(3)]
          + [["index", "Social Progress Index", 57, round(SPI, 2)]])
