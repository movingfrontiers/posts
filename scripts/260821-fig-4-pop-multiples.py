# Figure 4: Population by economy GNI per capita relative to the world average, 2026
#
# Frozen vintage, nothing is read from disk or the network. Sources and method are in the comment lines of the data below.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2240, 150, 200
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
NAME = "260821-fig-4-pop-multiples"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
# chart,"Population by economy GNI per capita relative to the world average, 2026"
# source,"World Bank WDI, GNI per capita, Atlas method (NY.GNP.PCAP.CD) and population (SP.POP.TOTL); World Bank OGHIST (1 July 2026) for the operational thresholds; UN World Population Prospects 2024, medium variant; author's calculations and projections. Schellekens 2026, The Great Income Inversion, Moving Frontiers."
# note,"Bands are multiples of world GNI per capita, $14801 in 2026. Population is the sum over economies falling in each band."
# note,"5.20 billion people, 64 percent of the total, live in an economy below the world average."
# note,"China is nowcast to cross above the world average in 2026, at 1.01 times, which places its 1.4 billion people in the 1 to 2x band; on 2025 actuals China sat below the line."
# note,"Every person carries their own country's average, so these are measures of inequality between countries, not within them. A survey-based measure would be considerably wider."
# note,Values from 2026 reflect a nowcast based on a conservative constant-pace scenario that replicates country-level median per capita income growth over the last decade. See Schellekens 2026 for methodology.

band,lower_bound_multiple,upper_bound_multiple,population_millions,population_billions,share_of_covered_population_percent,n_economies,side_of_world_average
under 0.1x,0,0.1,1079.83,1.08,13.27,26,below
0.1 to 0.25x,0.1,0.25,2441.84,2.442,30.01,29,below
0.25 to 0.5x,0.25,0.5,1047.19,1.047,12.87,36,below
0.5 to 1x,0.5,1.0,630.84,0.631,7.75,30,below
1 to 2x,1.0,2.0,1817.42,1.817,22.34,29,above
2 to 4x,2.0,4.0,570.39,0.57,7.01,26,above
over 4x,4.0,,549.5,0.549,6.75,21,above
all bands,,,8137.0,8.137,100.0,197,
"""
ROWS = [r for r in csv.DictReader(l for l in CSV.splitlines() if l and not l.startswith("#")) if r["n_economies"] and r["side_of_world_average"]]
LAB = ["under 0.1", "0.1 to\n0.25", "0.25 to\n0.5", "0.5 to 1", "1 to 2", "2 to 4", "over 4"]
V = [float(r["population_billions"]) for r in ROWS]; BELOW = [r["side_of_world_average"] == "below" for r in ROWS]
LOW, HIGH = sum(v for v, b in zip(V, BELOW) if b), sum(v for v, b in zip(V, BELOW) if not b)
assert round(LOW, 1) == 5.2 and round(HIGH, 2) == 2.94 and round(100 * LOW / (LOW + HIGH)) == 64

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax)
    for i, (r, v, b) in enumerate(zip(ROWS, V, BELOW)):
        c = RED if b else NAVY
        ax.bar(i, v, 0.74, color=c, lw=0, zorder=3); T(ax, i, v + 0.03, f"{v:.2f}", c, S_HEAD, va="bottom")
        T(ax, i, 0.05, r["n_economies"], "white", va="bottom", zorder=4)
    ax.plot([3.5, 3.5], [0, 3.2], color=INK, lw=2.6, dashes=(1, 1.6), zorder=2)
    T(ax, 3.38, 3.2, f"Below the world average\n{LOW:.2f} billion people, 64%", RED, S_HEAD, "right", "top", linespacing=1.1)
    T(ax, 3.62, 3.2, f"Above\n{HIGH:.2f} billion, 36%", NAVY, S_HEAD, "left", "top", linespacing=1.1)
    T(ax, 4.5, 1.88, "China crosses the average\nin 2026, moving 1.4 billion", NAVY, 44 * PX, "left", "center", bold=False, linespacing=1.05)
    ax.set_xlim(-0.5, 6.5); ax.set_ylim(0, 3.25); ax.set_xticks(range(7)); ax.set_xticklabels(LAB)
    ax.set_xlabel("GNI per capita as a multiple of the world average", fontfamily=ARIAL, fontweight="bold", fontsize=46 * PX, color=INK, labelpad=16)

compose(plot, "Two in three people live in a country poorer than the world average",
        "Billions of people, by GNI per capita of their economy, 2026",
        "Source: World Bank OGHIST and WDI, July 2026 release; UN World Population Prospects 2024.\n"
        "Note: White numbers count the economies. World GNI per capita is $14,801 in 2026. Values for 2026 extend each economy's median growth "
        "over the decade to 2025. Inequality within countries is not shown.\n"
        "Read more: movingfrontiers.substack.com/the-world-turns-rich-this-year",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
