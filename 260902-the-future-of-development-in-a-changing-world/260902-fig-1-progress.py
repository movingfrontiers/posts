# Figure 1: Progress in education and health by developing region
#
# World Bank, World Development Indicators. Education: 1990 and the latest year available, which differs by economy.
# Health: 1980 and 2022. Tertiary completion counts everyone aged 25 and above with at least a short-cycle programme (ISCED level 5).
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2250, 150, 200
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
NAME = "260902-fig-1-progress"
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
region,indicator,earlier_year,earlier,later_year,later
Latin America & Caribbean,Adult literacy,1990,88.6,Latest,95.2
Asia and the Pacific,Adult literacy,1990,66.0,Latest,87.7
Arab States,Adult literacy,1990,53.9,Latest,81.2
sub-Saharan Africa,Adult literacy,1990,51.0,Latest,65.3
Latin America & Caribbean,Short-cycle tertiary completion,1990,11.2,Latest,20.1
Asia and the Pacific,Short-cycle tertiary completion,1990,6.6,Latest,17.7
Arab States,Short-cycle tertiary completion,1990,16.4,Latest,18.5
sub-Saharan Africa,Short-cycle tertiary completion,1990,1.5,Latest,9.3
Latin America & Caribbean,Under-five mortality,1980,80.9,2022,14.9
Asia and the Pacific,Under-five mortality,1980,105.8,2022,21.0
Arab States,Under-five mortality,1980,134.1,2022,26.2
sub-Saharan Africa,Under-five mortality,1980,199.7,2022,68.1
Latin America & Caribbean,Life expectancy at birth,1980,63.6,2022,73.7
Asia and the Pacific,Life expectancy at birth,1980,60.5,2022,72.9
Arab States,Life expectancy at birth,1980,57.3,2022,71.2
sub-Saharan Africa,Life expectancy at birth,1980,48.3,2022,60.6
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
PANELS = [("Adult literacy", "Adult literacy, percent", (34.5, 107.5), [40, 60, 80, 100]),
          ("Short-cycle tertiary completion", "Tertiary completion, percent", (-2.3, 23.8), [0, 5, 10, 15, 20]),
          ("Under-five mortality", "Under-five deaths per 1,000 births", (-30, 240), [0, 50, 100, 150, 200]),
          ("Life expectancy at birth", "Life expectancy, years", (42.4, 79.6), [50, 60, 70])]
REG = {"Latin America & Caribbean": "Latin America\nand Caribbean", "Asia and the Pacific": "Asia and\nthe Pacific", "Arab States": "Arab States",
       "sub-Saharan Africa": "Sub-Saharan\nAfrica"}

def plot(fig):
    axes = fig.subplots(2, 2, gridspec_kw=dict(left=0, right=1, bottom=0, top=1, hspace=0.50, wspace=0.08))
    for k, (ax, (name, head, lim, ticks)) in enumerate(zip(axes.flat, PANELS)):
        style_axes(ax, yticks=True); rows = [r for r in ROWS if r["indicator"] == name]; pad = (lim[1] - lim[0]) * 0.048
        for y, r in zip(range(3, -1, -1), rows):
            a, b = float(r["earlier"]), float(r["later"]); s = 1 if b > a else -1
            ax.plot([a, b], [y, y], color=SKY, lw=5, zorder=2)
            ax.plot(a, y, "o", mfc="white", mec=SKY, mew=4, ms=15, zorder=3); ax.plot(b, y, "o", color=NAVY, ms=17, zorder=4)
            T(ax, a - s * pad, y, f"{int(a + 0.5)}", SKY, ha="right" if s > 0 else "left", va="center_baseline")
            T(ax, b + s * pad, y, f"{int(b + 0.5)}", NAVY, ha="left" if s > 0 else "right", va="center_baseline")
        ax.set_xlim(*lim); ax.set_ylim(-0.6, 3.6); ax.set_xticks(ticks); ax.set_yticks(range(3, -1, -1))
        ax.set_yticklabels([REG[r["region"]] for r in rows] if k % 2 == 0 else [], linespacing=1.0)
        px = 1 / ax.get_window_extent().height
        ax.text(0, 1 + 26 * px, head, transform=ax.transAxes, color=INK, fontfamily=ARIAL, fontweight="bold", fontsize=46 * PX, ha="left", va="baseline")
    key(axes[0, 0], [("Earlier year", SKY, "o"), ("Later year", NAVY, "o")], up=130)

compose(plot, "The world has made substantial long-term progress", "Education from 1990 to the latest year, health from 1980 to 2022",
        "Source: World Bank, World Development Indicators.\n"
        "Note: Literacy covers people aged 15 and above. Tertiary completion covers people aged 25 and above with at least a short-cycle programme, "
        "bachelor's and higher degrees included. The latest year differs by economy.\n"
        "Read more: movingfrontiers.substack.com/reframing-development",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
