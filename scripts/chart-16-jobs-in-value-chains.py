# chart-16-jobs-in-value-chains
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
NAME = "chart-16-jobs-in-value-chains"
# Change in the number of jobs in manufacturing global value chains, 2000 to 2014, in log points, split into
# the contributions of technology (labor-saving change), demand and competitiveness (the share of the chain
# captured). Pahl, Timmer, Gouma and Woltjer (2019), "Jobs in Global Value Chains: New Evidence for Four African
# Countries in International Perspective", World Bank Policy Research Working Paper 8953. The values are read
# from the published chart and are approximate; the total includes the decomposition's approximation error.
#        economy, technology, demand, competitiveness, total
DATA = [("Ethiopia", -0.84, 0.95, 0.45, 0.53), ("Kenya", -0.59, 0.98, -0.02, 0.38), ("Senegal", -1.01, 0.69, -0.21, -0.58),
        ("South Africa", -0.50, 0.50, -0.16, -0.18), ("Bangladesh", -0.48, 0.69, 0.47, 0.66), ("China", -1.45, 1.21, 0.53, 0.29),
        ("India", -0.69, 0.82, 0.18, 0.28), ("Indonesia", -0.61, 1.01, 0.11, 0.50), ("Malaysia", -0.43, 0.57, 0.02, 0.17),
        ("Viet Nam", -1.09, 0.91, 0.96, 0.63), ("Brazil", -0.76, 0.81, 0.05, 0.10)]
ROWS = sorted(DATA, key=lambda r: -r[4])
MYS = next(r for r in DATA if r[0] == "Malaysia")
PARTS = [("Technology", RED), ("Demand", NAVY), ("Competitiveness", GOLD)]

assert all(r[1] < 0 < r[2] for r in DATA), "technology cut jobs and demand added them, in every economy"
assert sum(r[4] > 0 for r in DATA) == 9, "jobs grew in 9 of the 11 economies"
assert sum(r[2] > -r[1] for r in DATA) == 7, "demand alone outweighed technology in 7 of the 11, Malaysia among them"
assert abs(MYS[3]) < 0.05 and min(abs(r[1]) for r in DATA) == abs(MYS[1]), "Malaysia: least technology drag, no competitiveness gain"

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    y = np.arange(len(ROWS))[::-1]
    for yi, (name, tech, dem, comp, tot) in zip(y, ROWS):
        neg = pos = 0.0
        for v, col in ((tech, RED), (dem, NAVY), (comp, GOLD)):
            if v < 0: ax.barh(yi, v, 0.66, left=neg, color=col, lw=0, zorder=3); neg += v
            else: ax.barh(yi, v, 0.66, left=pos, color=col, lw=0, zorder=3); pos += v
        ax.plot(tot, yi, "D", ms=15, mfc="white", mec=INK, mew=2.6, zorder=5)
        mys = name == "Malaysia"
        ax.text(2.62, yi, f"{tot:+.2f}".replace("-", "−"), color=RED if mys else LABEL, fontfamily=CALIBRI,
                fontweight="bold", fontsize=(50 if mys else 44) * PX, ha="center", va="center_baseline")
    ax.plot([0, 0], [-0.6, len(ROWS) - 0.45], color=INK, lw=1.6, zorder=4)
    ax.text(2.62, len(ROWS) - 0.42, "Total", color=LABEL, fontfamily=CALIBRI, fontweight="bold", fontsize=42 * PX,
            ha="center", va="bottom")
    ax.set_xlim(-1.75, 2.85); ax.set_ylim(-0.6, len(ROWS) + 0.95)
    x = -1.7; ytop = len(ROWS) + 0.15
    for name, col in PARTS:
        ax.barh(ytop, 0.085, 0.5, left=x, color=col, lw=0, clip_on=False)
        t = ax.text(x + 0.12, ytop, name, color=LABEL, fontfamily=CALIBRI, fontsize=42 * PX, ha="left", va="center_baseline")
        fig.canvas.draw(); x = t.get_window_extent().transformed(ax.transData.inverted()).x1 + 0.13
    ax.plot(x + 0.07, ytop, "D", ms=13, mfc="white", mec=INK, mew=2.4, clip_on=False)
    ax.text(x + 0.17, ytop, "Total", color=LABEL, fontfamily=CALIBRI, fontsize=42 * PX, ha="left", va="center_baseline")
    ax.set_yticks(y); ax.set_yticklabels([r[0] for r in ROWS], fontsize=S_LABEL)
    for t in ax.get_yticklabels():
        if t.get_text() == "Malaysia": t.set_color(RED); t.set_fontweight("bold")
    ticks = [-1.5, -1.0, -0.5, 0, 0.5, 1.0, 1.5, 2.0]
    ax.set_xticks(ticks); ax.set_xticklabels([f"{t:g}".replace("-", "−") for t in ticks]); ax.spines["bottom"].set_bounds(-1.75, 2.3)

compose(plot, "Demand outran technology",
        "Change in manufacturing value-chain jobs, 2000 to 2014, log points, by driver",
        "Source: Pahl, Timmer, Gouma and Woltjer (2019).\n"
        "Note: Values are read from the published chart and are approximate. The total includes an approximation error.\n"
        "Read more: movingfrontiers.substack.com/seeing-malaysia-differently",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["economy", "technology", "demand", "competitiveness", "total"],
          [list(r) for r in ROWS])
