# Figure 2: Actual and benchmark-predicted net FDI inflows, 1996 to 2024
#
# World Bank, World Development Indicators and Worldwide Governance Indicators; CEPII GeoDist; UCDP/PRIO Armed Conflict Dataset v26.1. The
# benchmark is the fitted value of a pooled OLS regression with year fixed effects on log GDP, log GDP per capita, GDP growth, trade
# openness, inflation, log surrounding market potential and government effectiveness, estimated without Sri Lanka. Years without complete
# data (1997, 1999, 2001 and 2010 to 2014) are missing.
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
NAME = "260906-fig-2-benchmark"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
year,actual,benchmark,gap,period
1996,0.862546,2.899,-2.036455,War
1998,1.227252,3.779941,-2.552689,War
2000,1.042074,4.408311,-3.366237,War
2002,1.188278,3.935718,-2.74744,War
2003,1.211327,3.577504,-2.366177,War
2004,1.126677,3.663997,-2.53732,War
2005,1.116129,4.496472,-3.380344,War
2006,1.697007,4.942277,-3.24527,War
2007,1.863974,5.675264,-3.81129,War
2008,1.84753,4.707731,-2.860201,War
2009,0.96039,3.233808,-2.273418,War
2015,0.798746,2.336155,-1.537409,Post-war
2016,1.019372,2.679952,-1.66058,Post-war
2017,1.454628,2.336736,-0.882108,Post-war
2018,1.708887,1.427744,0.281143,Post-war
2019,0.835367,1.639303,-0.803935,Post-war
2020,0.514701,1.100664,-0.585963,Post-war
2021,0.668826,2.133964,-1.465138,Post-war
2022,1.192493,0.82809,0.364403,Default/IMF
2023,0.848017,1.198479,-0.350462,Default/IMF
2024,0.764078,1.735785,-0.971707,Default/IMF
"""
ROWS = list(csv.DictReader(CSV.splitlines())); X = [int(r["year"]) for r in ROWS]

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    ax.fill_between([1995.5, 2009.4], 0, 6.3, color=BAND, lw=0, zorder=0)
    T(ax, 2002.4, 6.2, "Civil war", LABEL, S_HEAD, va="top", bold=False); T(ax, 2017, 6.2, "Post-war peace", LABEL, S_HEAD, va="top", bold=False)
    for c, col in (("benchmark", NAVY), ("actual", RED)):
        v = [float(r[c]) for r in ROWS]; ax.plot(X, v, color=col, lw=5.5, solid_capstyle="round", solid_joinstyle="round", zorder=3); ax.plot(X, v, "o", color=col, ms=9, zorder=4)
    T(ax, 2010.4, 3.42, "Cross-country benchmark", NAVY, S_HEAD, "left"); T(ax, 1996, 1.62, "Actual net FDI inflows", RED, S_HEAD, "left")
    ax.set_xlim(1995.5, 2024.6); ax.set_ylim(0, 6.3); ax.set_yticks(range(0, 7)); ax.set_xticks([1996, 2000, 2004, 2008, 2012, 2016, 2020, 2024])

compose(plot, "Sri Lanka has attracted less FDI than its fundamentals would predict", "Actual and benchmark net FDI inflows, percent of GDP, 1996 to 2024",
        "Source: World Bank WDI and Worldwide Governance Indicators; CEPII GeoDist; UCDP/PRIO Armed Conflict Dataset v26.1.\n"
        "Note: The benchmark is the inflow predicted by a pooled regression on 130 economies, estimated without Sri Lanka, from size, income, growth, "
        "trade openness, inflation, market access and governance. 1997, 1999, 2001 and 2010 to 2014 lack data.\n"
        "Read more: movingfrontiers.substack.com/sri-lankas-opportunity",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
