# 261202-fig-4-standards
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
GREEN, ORANGE = "#00897B", "#F9A825"          # upper-middle and lower-middle income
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
NAME = "261202-fig-4-standards"
W, H = 2160, 2592                      # portrait canvas, a fifth taller than square, for taller bars
# Share of each population living at the standard typical of low, lower-middle, upper-middle and
# high-income countries, 2025, percent. People are sorted by daily welfare against the typicality lines of
# $3.80, $9.21 and $26.86 (2021 PPP). World Bank PIP 1000-bin lined-up distributions (March 2026 vintage)
# and OGHIST classification (July 2026). Survey: i = income, c = consumption. Group rows are
# population-weighted averages over all economies in the group. Frozen 12 September 2026.
#           economy, survey, population (m), median welfare ($/day), low, lower-middle, upper-middle, high
ECON = [("Malaysia", "i", 36.0, 34.46, 0.04, 2.32, 34.53, 63.11),
        ("Türkiye", "i", 85.7, 29.72, 0.27, 4.53, 39.36, 55.83),
        ("Argentina", "i", 45.9, 19.79, 1.77, 15.44, 48.23, 34.56),
        ("Brazil", "i", 212.8, 17.26, 4.91, 18.44, 47.45, 29.21),
        ("Thailand", "c", 71.6, 15.93, 0.10, 15.59, 64.33, 19.98),
        ("China", "c", 1405.8, 15.47, 0.04, 19.57, 61.13, 19.26),
        ("Mexico", "i", 131.9, 14.32, 3.11, 22.75, 54.77, 19.37),
        ("Colombia", "i", 53.4, 11.47, 12.19, 28.70, 40.06, 19.05),
        ("Peru", "i", 34.6, 10.87, 8.20, 32.60, 49.36, 9.84),
        ("South Africa", "c", 64.7, 6.52, 26.29, 37.28, 25.68, 10.75)]
# the four country income groups (rows), as distinct from the four living standards (colors)
AVG = [("Low-income countries", 64.8, 29.0, 5.8, 0.4), ("Lower-middle-income countries", 21.9, 58.4, 18.3, 1.5),
       ("Upper-middle-income countries", 3.8, 26.1, 52.2, 17.9), ("High-income countries", 0.7, 1.2, 14.3, 83.8)]
STD = [("Low", RED, "white"), ("Lower-middle", ORANGE, "white"), ("Upper-middle", GREEN, "white"), ("High", NAVY, "white")]
KEY_LEAD = "Living standard:"
MIN_LABEL = 6

assert [e[0] for e in ECON] == [e[0] for e in sorted(ECON, key=lambda e: -e[3])], "rows are sorted by median welfare"
assert round(ECON[0][7]) == 63 and round(AVG[2][4]) == 18 and round(AVG[3][4]) == 84, "figures quoted in the post"
assert all(abs(sum(e[4:]) - 100) < 0.2 for e in ECON) and all(abs(sum(a[1:]) - 100) < 0.2 for a in AVG)

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    rows = [(e[0], e[4:]) for e in ECON] + [None] + [(a[0], a[1:]) for a in AVG]
    ys, labs = [], []
    y = 0.0
    for r in rows:
        if r is None: y -= 0.55; continue
        name, v = r; left = 0.0
        for (std, col, ink), val in zip(STD, v):
            ax.barh(y, val, 0.72, left=left, color=col, lw=0, zorder=3)
            if val >= MIN_LABEL:
                ax.text(left + val / 2, y, f"{val:.0f}", color=ink, fontfamily=CALIBRI, fontweight="bold",
                        fontsize=54 * PX, ha="center", va="center_baseline", zorder=4)
            left += val
        ys.append(y); labs.append(name); y -= 1.0
    ax.set_yticks(ys); ax.set_yticklabels(labs, fontsize=S_LABEL)
    for t in ax.get_yticklabels():
        if t.get_text() == "Malaysia": t.set_color(RED); t.set_fontweight("bold")
    # key above the bars
    ytop = 1.22                                   # the key, with clear space before the first bar
    ax.set_xlim(0, 100); ax.set_ylim(ys[-1] - 0.6, 1.62); fig.canvas.draw()
    inv = ax.transData.inverted()
    def key(k):
        """Draw the key from the left edge of the bars, with gaps scaled by k; return its artists and right edge."""
        arts = [ax.text(0, ytop, KEY_LEAD, color=LABEL, fontfamily=CALIBRI, fontweight="bold", fontsize=44 * PX,
                        ha="left", va="center_baseline")]
        x = arts[0].get_window_extent(fig.canvas.get_renderer()).transformed(inv).x1 + 3.2 * k
        for std, col, ink in STD:
            arts += list(ax.barh(ytop, 2.4, 0.42, left=x, color=col, lw=0, clip_on=False))
            t = ax.text(x + 2.4 + 1.0 * k, ytop, std, color=LABEL, fontfamily=CALIBRI, fontsize=44 * PX, ha="left",
                        va="center_baseline"); arts.append(t)
            end = t.get_window_extent(fig.canvas.get_renderer()).transformed(inv).x1; x = end + 4.0 * k
        return arts, end
    for k in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4):   # tighten the gaps, never the font, until the key fits the bars
        arts, end = key(k)
        if end <= 100: break
        for a in arts: a.remove()
    assert end <= 100, "the key must fit inside the plot width"
    ax.set_xticks(range(0, 101, 20))

compose(plot, "A high-income majority in Malaysia",
        "Share of population by living standard, 2025, percent",
        "Source: World Bank Poverty and Inequality Platform and income classifications.\n"
        "Note: Colors show living standards, not country groups: people are sorted by daily welfare against lines of "
        "$3.80, $9.21 and $26.86 (2021 PPP), which separate the standards typical of low, lower-middle, upper-middle "
        "and high-income countries. The bottom four rows are population-weighted averages for those country groups.\n"
        "movingfrontiers.substack.com/seeing-malaysia-differently",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"),
          ["row", "survey", "population (million)", "median welfare ($ a day)", "low standard (%)",
           "lower-middle standard (%)", "upper-middle standard (%)", "high-income standard (%)"],
          [list(e) for e in ECON] + [[a[0], "", "", ""] + list(a[1:]) for a in AVG])
