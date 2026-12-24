# Figure 14: Contribution of growing and shrinking years to growth, 1950 to 2011
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 1900, 150, 200
PX = 72 / DPI
GAP_TITLE_UNIT, GAP_UNIT_EXPL, GAP_HEAD_PLOT, GAP_PLOT_CAP, GAP_CAP_MARK = 34, 22, 70, 70, 90
NAVY, RED, SKY, GOLD = "#0B2265", "#D0412F", "#5B8FCC", "#C9962B"
INK, GREY_TXT, LABEL, BAND = "#111111", "#555555", "#333333", "#E6EAF2"
T_TITLE, T_UNIT, T_SOFT = (17, 17, 17), (34, 34, 34), (95, 95, 95)
def _font(*names):
    # first font file found on this machine; matplotlib's own DejaVu Sans is the last resort, so the script always runs
    have = {os.path.basename(p).lower(): p for p in fm.findSystemFonts()}
    for n in names:
        if n.lower() in have:
            return have[n.lower()]
    return os.path.join(matplotlib.get_data_path(), "fonts", "ttf", names[-1])
F_REG = _font("LiberationSans-Regular.ttf", "Arial.ttf", "DejaVuSans.ttf")
F_BOLD = _font("LiberationSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf")
F_CAL = _font("Carlito-Regular.ttf", "Calibri.ttf", "DejaVuSans.ttf")
F_CALB = _font("Carlito-Bold.ttf", "Calibri Bold.ttf", "calibrib.ttf", "DejaVuSans-Bold.ttf")
for f in (F_REG, F_BOLD, F_CAL, F_CALB):
    fm.fontManager.addfont(f)
ARIAL, CALIBRI = (fm.FontProperties(fname=f).get_name() for f in (F_REG, F_CAL))
S_TICK, S_LABEL, S_VALUE, S_HEAD = 42 * PX, 46 * PX, 47 * PX, 54 * PX
plt.rcParams.update({"font.family": ARIAL, "font.size": S_TICK, "axes.unicode_minus": False,
                     "text.parse_math": False})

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
    for _ in range(12):
        fig = plt.figure(figsize=(fw_in, fh_in), dpi=DPI)
        plot_fn(fig)
        fig.savefig(tmp, dpi=DPI, facecolor="white", bbox_inches="tight", pad_inches=0.05); plt.close(fig)
        im = Image.open(tmp).convert("RGB"); b = _ink(im)
        iw, ih = b[2] - b[0], b[3] - b[1]
        if 0 <= cw - iw <= 2 and 0 <= th - ih <= 8:
            break
        fw_in += (cw - 1 - iw) / DPI; fh_in += (th - 3 - ih) / DPI
    assert iw <= cw, "the plot must fit the text width"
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
NAME = "260902-fig-14-steadiness"
# Contribution of growing years and of shrinking years to average annual growth of GDP per capita, 1950 to 2011,
# by level of GDP per capita: Broadberry and Wallis (2017), "Growing, Shrinking, and Long Run Economic Performance",
# NBER Working Paper 23343, as printed on the source chart. Each contribution is the share of years an economy
# grew (or shrank) times its average rate of change in those years; the net is the sum of the two.
#        income level, growing, shrinking
DATA = [("Over $20,000", 3.22, -0.38), ("$10,000 to $20,000", 3.80, -0.85), ("$5,000 to $10,000", 4.00, -1.10),
        ("$2,000 to $5,000", 3.28, -1.25), ("Under $2,000", 2.45, -1.65)]
NET = [round(g + s, 2) for _, g, s in DATA]

assert NET == [2.84, 2.95, 2.90, 2.03, 0.80]
assert DATA[0][1] < DATA[2][1] and abs(DATA[0][2]) < abs(DATA[-1][2]) / 4, \
    "the rich do not grow faster when they grow; they shrink far less"

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    y = np.arange(len(DATA))[::-1]
    for yi, (name, g, s), n in zip(y, DATA, NET):
        ax.barh(yi, g, 0.62, color=NAVY, lw=0, zorder=3); ax.barh(yi, s, 0.62, color=RED, lw=0, zorder=3)
        ax.text(g + 0.07, yi, f"+{g:.2f}", color=NAVY, fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE,
                ha="left", va="center_baseline")
        ax.text(s - 0.07, yi, f"−{abs(s):.2f}", color=RED, fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE,
                ha="right", va="center_baseline")
        ax.plot(n, yi, "D", ms=17, mfc="white", mec=INK, mew=2.6, zorder=5)
        ax.text(5.35, yi, f"{n:.2f}", color=INK, fontfamily=CALIBRI, fontweight="bold", fontsize=S_HEAD, ha="center",
                va="center_baseline")
    top = len(DATA) - 0.42
    ax.text(5.35, top, "Net", color=INK, fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE, ha="center", va="bottom")
    ax.text(0.06, top, "Growing years", color=NAVY, fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE, ha="left", va="bottom")
    ax.text(-0.06, top, "Shrinking years", color=RED, fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE, ha="right", va="bottom")
    ax.plot([0, 0], [-0.55, len(DATA) - 0.5], color=INK, lw=1.6, zorder=4)
    ax.set_yticks(y); ax.set_yticklabels([d[0] for d in DATA], fontsize=S_LABEL)
    ax.set_xlim(-2.45, 5.75); ax.set_ylim(-0.55, len(DATA) + 0.05)
    ax.set_xticks([-2, -1, 0, 1, 2, 3, 4]); ax.set_xticklabels(["−2", "−1", "0", "1", "2", "3", "4"])
    ax.spines["bottom"].set_bounds(-2.45, 4.6)

compose(plot, "Slow and steady wins the race",
        "Contributions to annual growth by income level, percentage points",
        "Source: Broadberry and Wallis (2017).\n"
        "Note: 1950 to 2011; income level is GDP per capita. Each bar is the share of years in which economies grew "
        "(or shrank) times their average rate of change in those years. The net is the sum of the two.\n"
        "Read more: movingfrontiers.substack.com/reframing-development",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["band", "growing", "shrinking", "net"], [[n, g, s, net] for (n, g, s), net in zip(DATA, NET)])
