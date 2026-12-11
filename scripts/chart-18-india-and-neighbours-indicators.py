# Chart 18: The four HDI indicators in South Asia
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
NAME = "chart-18-india-and-neighbours-indicators"
# The four HDI indicators for India and its seven South Asian neighbours, 2011 and 2025.
# UNDP, Human Development Report 2026. Columns: country, then 2011 and 2025 values of life expectancy at birth
# (years), expected years of schooling, mean years of schooling and GNI per capita (2021 PPP dollars).
W, H = 2160, 2700
DATA = [
    ("India", 67.62, 72.48, 11.49, 13.02, 5.28, 7.33, 5209, 10332),
    ("Afghanistan", 61.25, 66.54, 9.56, 10.92, 1.94, 2.55, 2969, 2032),
    ("Bangladesh", 68.50, 75.19, 9.26, 11.12, 5.20, 7.09, 4270, 9071),
    ("Bhutan", 69.28, 73.53, 12.24, 13.62, 2.29, 5.84, 10239, 15047),
    ("Maldives", 77.14, 81.51, 12.08, 12.93, 5.15, 7.68, 23546, 21844),
    ("Nepal", 67.12, 70.90, 12.35, 13.57, 3.52, 4.86, 3027, 5305),
    ("Pakistan", 64.66, 67.94, 5.96, 8.17, 4.79, 4.93, 4084, 5648),
    ("Sri Lanka", 74.74, 77.85, 13.20, 12.66, 10.55, 10.86, 10990, 13908)
]
PANELS = [("Life expectancy at birth, years", 1, "{:.1f}", [60, 70, 80], None),
          ("Expected years of schooling", 3, "{:.1f}", [6, 10, 14], None),
          ("Mean years of schooling", 5, "{:.1f}", [2, 6, 10], None),
          ("GNI per capita, 2021 PPP dollars", 7, "{:,.0f}", [0, 10000, 20000], ["0", "10,000", "20,000"])]

def plot(fig):
    gs = fig.add_gridspec(2, 2, hspace=0.30, wspace=0.12, left=0, right=1, top=1, bottom=0)
    for k, (head, j, fmt, ticks, tlabs) in enumerate(PANELS):
        ax = fig.add_subplot(gs[k // 2, k % 2]); style_axes(ax)
        rows = sorted(DATA, key=lambda r: r[j + 1])
        lo = min(min(r[j], r[j + 1]) for r in rows); hi = max(max(r[j], r[j + 1]) for r in rows)
        lo = min(lo, ticks[0]); span = hi - lo
        x0, x1 = lo - 0.80 * span, hi + 0.50 * span
        for y, r in enumerate(rows):
            me = r[0] == "India"; c = NAVY if me else SKY
            if me:
                ax.axhspan(y - 0.5, y + 0.5, color=BAND, lw=0, zorder=0)
            ax.plot([r[j], r[j + 1]], [y, y], color=c, lw=4, solid_capstyle="round", zorder=2)
            ax.plot(r[j], y, "o", ms=14, mfc="white", mec=c, mew=3.2, zorder=3)
            ax.plot(r[j + 1], y, "o", ms=16, color=c, zorder=4)
            ax.text(x0, y, r[0], color=NAVY if me else LABEL, fontsize=S_TICK, fontweight="bold" if me else "normal",
                    ha="left", va="center")
            ax.text(x1, y, fmt.format(r[j + 1]), color=NAVY if me else LABEL, fontfamily=CALIBRI, fontweight="bold",
                    fontsize=S_VALUE, ha="right", va="center")
        ax.set_xlim(x0, x1); ax.set_ylim(-0.6, len(rows) - 0.4)
        ax.set_xticks(ticks)
        if tlabs:
            ax.set_xticklabels(tlabs)
        ax.text(0, 1.015, head, transform=ax.transAxes, color=INK, fontsize=S_LABEL, fontweight="bold",
                ha="left", va="bottom")

compose(plot, "India sits mid-table in South Asia on every HDI indicator",
        "The four HDI indicators in South Asia, 2011 (open dot) and 2025 (solid dot)",
        "Source: UNDP, Human Development Report 2026.\nRead more: movingfrontiers.substack.com/india-a-less-uncertain-glory",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"),
          ["country", "life expectancy 2011", "life expectancy 2025", "expected years of schooling 2011",
           "expected years of schooling 2025", "mean years of schooling 2011", "mean years of schooling 2025",
           "GNI per capita 2011", "GNI per capita 2025"], [list(r) for r in DATA])
