# Figure 5: The 15 steepest falls in the rate of acute multidimensional poverty
#
# UNDP and OPHI, 2026 global Multidimensional Poverty Index statistical update (October 2026), Table 2 (harmonised estimates). Ranked by the
# annual fall in the headcount ratio between the first and the latest survey in the trend series.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2050, 150, 200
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
NAME = "261015-fig-5-fastest-falls"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
country,survey_first,survey_latest,rate_first_pct,rate_latest_pct,fall_points_per_year
Timor-Leste,2009/2010,2016,69.6,46.9,3.5
Sierra Leone,2013,2019,74.1,55.2,3.14
Congo,2005,2014/2015,53.8,24.7,3.06
Sao Tome and Principe,2008/2009,2019,40.7,11.6,2.77
India,2005/2006,2020,55.1,16.4,2.67
Cambodia,2010,2021/2022,47.1,16.6,2.65
Gambia,2013,2019/2020,54.7,38.1,2.55
Nicaragua,2001,2011/2012,41.7,16.5,2.41
Bangladesh,2014,2022,30.5,11.5,2.38
Liberia,2007,2019/2020,81.4,52.3,2.33
Togo,2010,2017,58.2,43.0,2.18
Uganda,2011,2016,67.7,57.2,2.11
Eswatini,2006/2007,2021/2022,38.7,8.0,2.05
Kenya,2008/2009,2022,50.1,23.0,2.01
Lao PDR,2011/2012,2023,40.4,17.8,1.96
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
year = lambda s: s if "/" not in s else s[:4] + "/" + s[-2:]

def plot(fig):
    ax = fig.add_axes([0.40, 0, 0.60, 1]); style_axes(ax, yticks=True); n = len(ROWS); tr = ax.get_yaxis_transform()
    for y, r in zip(range(n - 1, -1, -1), ROWS):
        a, b = float(r["rate_first_pct"]), float(r["rate_latest_pct"])
        ax.annotate("", xy=(b, y), xytext=(a, y), arrowprops=dict(arrowstyle="-|>,head_width=0.45,head_length=0.8", color=NAVY, lw=3.4, shrinkA=0, shrinkB=0), zorder=3)
        T(ax, b - 1.5, y, f"{b:.0f}%", NAVY, S_VALUE, "right", "center_baseline"); T(ax, a + 1.5, y, f"{a:.0f}%", LABEL, 42 * PX, "left", "center_baseline", bold=False); T(ax, 104, y, f"{float(r['fall_points_per_year']):.1f}", INK, S_VALUE, "right", "center_baseline")
        ax.text(-0.66, y, r["country"], transform=tr, ha="left", va="center_baseline", fontfamily=ARIAL, fontsize=41 * PX, color=INK); ax.text(-0.02, y, f"{year(r['survey_first'])} to {year(r['survey_latest'])}", transform=tr, ha="right", va="center_baseline", fontfamily=CALIBRI, fontsize=36 * PX, color=GREY_TXT)
    T(ax, 104, n - 0.35, "Points\nper year", LABEL, 38 * PX, "right", "bottom", bold=False, linespacing=1.0); ax.set_yticks([]); ax.set_xlim(0, 104); ax.set_ylim(-0.6, n - 0.4); ax.set_xticks(range(0, 81, 20)); ax.spines["bottom"].set_bounds(0, 90)

compose(plot, "34 of 89 countries halved their MPI between surveys", "Percent of the population that is multidimensionally poor",
        "Source: UNDP and OPHI, global Multidimensional Poverty Index 2026.\n"
        "Note: The 15 steepest falls, ranked by the points lost per year between the first and the latest survey in the trend series. Harmonised estimates.\n"
        "Read more: movingfrontiers.substack.com/global-poverty-is-rising-again",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
