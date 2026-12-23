# Figure 5: Poverty in Sri Lanka at three lines, 2017 to 2028
#
# Nothing is read from disk or the network. Sources and method are in the comment lines of the data below.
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
NAME = "260906-fig-5-poverty"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
# chart,"Sri Lanka: poverty headcount at the global poverty lines, chained across MPO vintages to 2021 PPP, 2017 to 2028"
# source,"World Bank, Macro Poverty Outlook for Sri Lanka, April 2020 through April 2026 editions, poverty headcount rows; author's calculations."
# method,"Each year is taken from the most recent edition reporting it in an unflagged column (neither e nor f); 2025 to 2028 exist only flagged and come from April 2026. Line-definition changes are bridged at the oldest unflagged year both vintages share: 2017 PPP values are scaled to the 2021 PPP lines by the April 2026 / April 2025 ratio at 2023 (2.000, 1.018, 1.046), and 2011 PPP values are carried through it by the April 2023 / April 2022 ratio at 2020 (1.333, 1.085, 1.180), rounded to one decimal."
# note,"published_* columns are the values exactly as printed at that edition's own line set; the *_eq columns are the chained 2021 PPP equivalents that the chart plots. Each edition's actual data end with the 2016 or 2019 HIES, so every row is model-based."
# rates are percent of population

year,source_edition,line_set,column_flag,published_low,published_mid,published_high,poverty_rate_300eq_percent,poverty_rate_420eq_percent,poverty_rate_830eq_percent
2017,April 2020,2011 PPP,none,0.7,9.5,39.0,1.9,10.5,48.1
2018,April 2021,2011 PPP,none,0.7,9.6,39.5,1.9,10.6,48.7
2019,April 2022,2011 PPP,none,0.7,9.5,39.3,1.9,10.5,48.5
2020,April 2023,2017 PPP,none,1.6,12.7,49.9,3.2,12.9,52.2
2021,April 2024,2017 PPP,none,1.5,13.1,51.2,3.0,13.3,53.5
2022,April 2025,2017 PPP,none,4.1,22.7,64.4,8.2,23.1,67.3
2023,April 2026,2021 PPP,none,10.8,27.6,71.1,10.8,27.6,71.1
2024,April 2026,2021 PPP,none,9.3,25.0,69.3,9.3,25.0,69.3
2025,April 2026,2021 PPP,e,7.9,22.1,66.7,7.9,22.1,66.7
2026,April 2026,2021 PPP,f,6.9,20.1,65.4,6.9,20.1,65.4
2027,April 2026,2021 PPP,f,6.5,19.5,64.5,6.5,19.5,64.5
2028,April 2026,2021 PPP,f,6.2,18.9,63.4,6.2,18.9,63.4
"""
ROWS = list(csv.DictReader(l for l in CSV.splitlines() if l and not l.startswith("#"))); X = np.array([int(r["year"]) for r in ROWS])
SER = [("poverty_rate_830eq_percent", "$8.30 a day", NAVY, NAVY), ("poverty_rate_420eq_percent", "$4.20 a day", GOLD, "#8A6612"), ("poverty_rate_300eq_percent", "$3.00 a day", RED, RED)]

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    ax.fill_between([2025.5, 2028.35], 0, 80, color=BAND, lw=0, zorder=0); T(ax, 2026.9, 79, "Forecast", LABEL, S_VALUE, va="top", bold=False)
    for c, lab, col, tc in SER:
        v = np.array([float(r[c]) for r in ROWS]); a, p = X <= 2024, X >= 2024
        ax.plot(X[p], v[p], color=col, lw=4.5, dashes=(2.2, 1.2), zorder=3); ax.plot(X[a], v[a], color=col, lw=5.5, solid_capstyle="round", zorder=4)
        for y in (2017, 2021, 2023, 2025, 2028):
            w = v[X == y][0]; ax.plot(y, w, "o", color=col, ms=12, zorder=5, clip_on=False); T(ax, y - (0.12 if y == 2021 else 0), w + 1.8, f"{w:.1f}", tc, S_VALUE, "right" if y == 2021 else "center", "bottom")
        T(ax, 2028.55, v[-1], lab, tc, S_VALUE, "left")
    ax.set_xlim(2016.6, 2028.35); ax.set_ylim(0, 80); ax.set_yticks(range(0, 81, 20)); ax.set_xticks(range(2017, 2029, 2))

compose(plot, "After crisis surge, poverty is receding only slowly", "Percent of the population below each poverty line, 2017 to 2028",
        "Source: World Bank, Macro Poverty Outlook for Sri Lanka, April 2020 to April 2026 editions.\n"
        "Note: Lines are in 2021 PPP dollars: $3.00 is the extreme poverty line, $4.20 and $8.30 the lines typical of lower-middle- and upper-middle-income countries. Earlier editions "
        "used older lines, so the series are chained. 2025 is an estimate.\n"
        "Read more: movingfrontiers.substack.com/sri-lankas-opportunity",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
