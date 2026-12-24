# Figure 11: How population growth and reclassification affect income group size
#
# Frozen vintage, nothing is read from disk or the network. World Bank OGHIST (July 2026) and WDI population; UN World Population
# Prospects 2024, medium variant, from 2026. "Already in the group" is what the economies that were there at the start held at the start;
# "arrived" is what the economies that climbed into the group held in the year they moved; growth is everything after that.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2280, 150, 200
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
NAME = "260810-fig-11-decomposition"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def key(ax, items, y=1.04, size=42, step=44, x0=0.0, up=None):
    """One row of colour keys above the plot, laid out in pixels (up: pixels above the axes). Items are (label, colour, mark); mark is s, o, l, t, d or D."""
    fig = ax.figure; fig.canvas.draw(); box = ax.get_window_extent(); r = fig.canvas.get_renderer()
    y = y if up is None else 1 + up / box.height
    x = x0 * box.width; tr = ax.transAxes; X = lambda p: p / box.width
    for lab, col, mark in items:
        if mark == "s":
            ax.add_patch(plt.Rectangle((X(x), y - 13 / box.height), X(26), 26 / box.height, transform=tr, facecolor=col,
                                       edgecolor="none", clip_on=False)); x += 37
        elif mark in "ltd":
            ax.plot([X(x), X(x + 62)], [y, y], transform=tr, color=col, lw=2 if mark == "t" else 5, clip_on=False, solid_capstyle="butt",
                    dashes=(1.6, 1.0) if mark == "d" else (None, None)); x += 76
        else:
            ax.plot(X(x + 13), y, mark, transform=tr, mfc=col, mec=INK if mark == "D" else "none", ms=9, clip_on=False); x += 37
        t = ax.text(X(x), y, lab, transform=tr, color=LABEL, fontfamily=CALIBRI, fontsize=size * PX, ha="left", va="center_baseline")
        x = t.get_window_extent(r).x1 - box.x0 + step

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
year,built_from,group,group_name,group_population_bn,already_in_group_bn,already_in_group_pct,arrived_by_upward_reclassification_bn,arrived_by_upward_reclassification_pct,population_growth_bn,population_growth_pct,economies_already_in_group,economies_arrived_upward,memo_incumbents_at_start_bn,memo_incumbent_growth_bn,memo_arrivals_at_start_bn,memo_arrivals_growth_before_move_bn,memo_arrivals_growth_after_move_bn,memo_downward_arrivals_at_move_bn,memo_downward_arrivals_growth_bn
2025,2000,LIC,Low income,0.7675,0.3815,49.7,0.0,0.0,0.386,50.3,24,0,0.3623,0.3796,0.0,0.0,0.0,0.0192,0.0064
2025,2000,MIC,Middle income,6.0242,2.3409,38.9,2.515,41.7,1.1683,19.4,61,40,2.3409,0.5392,2.1693,0.3457,0.6291,0.0,0.0
2025,2000,HIC,High income,1.4235,0.9045,63.5,0.3493,24.5,0.1697,11.9,52,28,0.9045,0.1433,0.3511,-0.0018,0.0264,0.0,0.0
2050,2025,LIC,Low income,0.651,0.3932,60.4,0.0,0.0,0.2579,39.6,16,0,0.3932,0.2579,0.0,0.0,0.0,0.0,0.0
2050,2025,MIC,Middle income,5.4029,3.7712,69.8,0.4619,8.6,1.1698,21.7,69,9,3.7712,0.9802,0.3743,0.0876,0.1896,0.0,0.0
2050,2025,HIC,High income,3.5949,1.4235,39.6,2.2826,63.5,-0.1113,-3.1,87,37,1.4235,0.0146,2.253,0.0296,-0.1258,0.0,0.0
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
PARTS = [("already_in_group", "Already in the group", NAVY, "white"), ("arrived_by_upward_reclassification", "Arrived from below", GOLD, "white"),
         ("population_growth", "Population growth", SKY, "white")]
HEAD = {2025: "2025, built from 2000", 2050: "2050, projected from 2025"}

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    for i, r in enumerate(ROWS):
        x = i + (0.45 if i > 2 else 0); up = 0.0; tot = float(r["group_population_bn"])
        for c, _, col, ink in PARTS:
            v = float(r[c + "_bn"]); pc = 100 * v / tot
            if v < 0:                                   # members that lose population, drawn below the axis
                ax.bar(x, v, 0.72, color=col, lw=0, zorder=3); T(ax, x + 0.40, -0.17, f"−{abs(pc):.0f}%", col, 42 * PX, "left"); continue
            ax.bar(x, v, 0.72, bottom=up, color=col, lw=0, zorder=3)
            if v > 0.22: T(ax, x, up + v / 2, f"{pc:.0f}%", ink, 42 * PX, va="center_baseline", zorder=4)
            elif v > 0: T(ax, x + 0.42, up + v / 2, f"{pc:.0f}%", col, 42 * PX, "left", "center_baseline")
            up += v
        T(ax, x, up + 0.09, f"{tot:.2f}", INK, S_HEAD, va="bottom")
    ax.plot([-0.5, 5.85], [0, 0], color=INK, lw=1.6, zorder=5); ax.spines["bottom"].set_visible(False)
    for x0, y in ((-0.36, 2025), (3.09, 2050)):
        ax.text(x0, 6.95, HEAD[y], color=INK, fontfamily=ARIAL, fontweight="bold", fontsize=46 * PX, ha="left", va="bottom")
    ax.set_xlim(-0.5, 6.0); ax.set_ylim(-0.3, 7.2); ax.set_yticks(range(0, 7, 2))
    ax.set_xticks([0, 1, 2, 3.45, 4.45, 5.45]); ax.set_xticklabels([r["group_name"].replace(" ", "\n") for r in ROWS]); ax.tick_params(axis="x", length=0)
    key(ax, [(l, c, "s") for _, l, c, _ in PARTS], up=70)

compose(plot, "How population growth and reclassification affect income group size",
        "Billions of people, by where they came from over the past 25 years",
        "Source: World Bank OGHIST and WDI, July 2026 release; UN World Population Prospects 2024, from 2026.\n"
        "Note: Percentages are shares of the group. The high-income group loses people after China joins in 2026, so that part is negative. Syria, "
        "reclassified downward, counts as already in the low-income group.\n"
        "Read more: movingfrontiers.substack.com/retire-the-middle-income-trap",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
