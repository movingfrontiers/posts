# Figure 3: Completed runs from upper-middle to high income
#
# Frozen vintage, nothing is read from disk or the network.
#   Income groups and thresholds: World Bank OGHIST and FY27 classification, July 2026.
#   GNI per capita, Atlas method, current US$: World Bank WDI, update of 13 July 2026.
# A run starts in the first year an economy crosses into the bracket from below and completes in the first year it reaches the
# next one; runs under two years, economies already in the bracket in 1987 and Equatorial Guinea (extreme volatility) are left out.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2890, 150, 200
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
NAME = "260810-fig-3-done-umic-hic"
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
rank,economy,iso3,status,run_start,run_end,duration_years,tag,year,years_since_entry,gni_per_capita_atlas_usd,hic_threshold_usd,income_pct_of_line,income_pct_censored_100
1,Russia,RUS,completed,2004,2012,8,fastest,2004,0,3410.0,10065.0,33.88,33.88
1,Russia,RUS,completed,2004,2012,8,fastest,2005,1,4450.0,10725.0,41.49,41.49
1,Russia,RUS,completed,2004,2012,8,fastest,2006,2,5810.0,11115.0,52.27,52.27
1,Russia,RUS,completed,2004,2012,8,fastest,2007,3,7560.0,11455.0,66.0,66.0
1,Russia,RUS,completed,2004,2012,8,fastest,2008,4,9580.0,11905.0,80.47,80.47
1,Russia,RUS,completed,2004,2012,8,fastest,2009,5,9230.0,12195.0,75.69,75.69
1,Russia,RUS,completed,2004,2012,8,fastest,2010,6,9980.0,12275.0,81.3,81.3
1,Russia,RUS,completed,2004,2012,8,fastest,2011,7,11060.0,12475.0,88.66,88.66
1,Russia,RUS,completed,2004,2012,8,fastest,2012,8,13470.0,12615.0,106.78,100.0
2,Czechia,CZE,completed,1994,2006,12,,1994,0,4200.0,8955.0,46.9,46.9
2,Czechia,CZE,completed,1994,2006,12,,1995,1,5170.0,9385.0,55.09,55.09
2,Czechia,CZE,completed,1994,2006,12,,1996,2,6010.0,9645.0,62.31,62.31
2,Czechia,CZE,completed,1994,2006,12,,1997,3,6200.0,9655.0,64.22,64.22
2,Czechia,CZE,completed,1994,2006,12,,1998,4,6140.0,9360.0,65.6,65.6
2,Czechia,CZE,completed,1994,2006,12,,1999,5,6150.0,9265.0,66.38,66.38
2,Czechia,CZE,completed,1994,2006,12,,2000,6,6380.0,9265.0,68.86,68.86
2,Czechia,CZE,completed,1994,2006,12,,2001,7,6380.0,9205.0,69.31,69.31
2,Czechia,CZE,completed,1994,2006,12,,2002,8,6680.0,9075.0,73.61,73.61
2,Czechia,CZE,completed,1994,2006,12,,2003,9,8130.0,9385.0,86.63,86.63
2,Czechia,CZE,completed,1994,2006,12,,2004,10,10280.0,10065.0,102.14,100.0
2,Czechia,CZE,completed,1994,2006,12,,2005,11,12480.0,10725.0,116.36,100.0
2,Czechia,CZE,completed,1994,2006,12,,2006,12,13990.0,11115.0,125.87,100.0
3,Poland,POL,completed,1996,2009,13,,1996,0,3880.0,9645.0,40.23,40.23
3,Poland,POL,completed,1996,2009,13,,1997,1,4270.0,9655.0,44.23,44.23
3,Poland,POL,completed,1996,2009,13,,1998,2,4390.0,9360.0,46.9,46.9
3,Poland,POL,completed,1996,2009,13,,1999,3,4460.0,9265.0,48.14,48.14
3,Poland,POL,completed,1996,2009,13,,2000,4,4690.0,9265.0,50.62,50.62
3,Poland,POL,completed,1996,2009,13,,2001,5,4720.0,9205.0,51.28,51.28
3,Poland,POL,completed,1996,2009,13,,2002,6,4890.0,9075.0,53.88,53.88
3,Poland,POL,completed,1996,2009,13,,2003,7,5510.0,9385.0,58.71,58.71
3,Poland,POL,completed,1996,2009,13,,2004,8,6290.0,10065.0,62.49,62.49
3,Poland,POL,completed,1996,2009,13,,2005,9,7340.0,10725.0,68.44,68.44
3,Poland,POL,completed,1996,2009,13,,2006,10,8450.0,11115.0,76.02,76.02
3,Poland,POL,completed,1996,2009,13,,2007,11,9940.0,11455.0,86.77,86.77
3,Poland,POL,completed,1996,2009,13,,2008,12,11980.0,11905.0,100.63,100.0
3,Poland,POL,completed,1996,2009,13,,2009,13,12520.0,12195.0,102.67,100.0
4,Romania,ROU,completed,2005,2021,16,median,2005,0,3880.0,10725.0,36.18,36.18
4,Romania,ROU,completed,2005,2021,16,median,2006,1,4900.0,11115.0,44.08,44.08
4,Romania,ROU,completed,2005,2021,16,median,2007,2,6510.0,11455.0,56.83,56.83
4,Romania,ROU,completed,2005,2021,16,median,2008,3,8800.0,11905.0,73.92,73.92
4,Romania,ROU,completed,2005,2021,16,median,2009,4,9220.0,12195.0,75.6,75.6
4,Romania,ROU,completed,2005,2021,16,median,2010,5,8770.0,12275.0,71.45,71.45
4,Romania,ROU,completed,2005,2021,16,median,2011,6,9080.0,12475.0,72.79,72.79
4,Romania,ROU,completed,2005,2021,16,median,2012,7,9260.0,12615.0,73.4,73.4
4,Romania,ROU,completed,2005,2021,16,median,2013,8,9390.0,12745.0,73.68,73.68
4,Romania,ROU,completed,2005,2021,16,median,2014,9,9760.0,12735.0,76.64,76.64
4,Romania,ROU,completed,2005,2021,16,median,2015,10,9610.0,12475.0,77.03,77.03
4,Romania,ROU,completed,2005,2021,16,median,2016,11,9460.0,12235.0,77.32,77.32
4,Romania,ROU,completed,2005,2021,16,median,2017,12,10030.0,12055.0,83.2,83.2
4,Romania,ROU,completed,2005,2021,16,median,2018,13,11490.0,12375.0,92.85,92.85
4,Romania,ROU,completed,2005,2021,16,median,2019,14,12660.0,12535.0,101.0,100.0
4,Romania,ROU,completed,2005,2021,16,median,2020,15,12720.0,12695.0,100.2,100.0
4,Romania,ROU,completed,2005,2021,16,median,2021,16,14180.0,13205.0,107.38,100.0
5,Venezuela,VEN,completed,1997,2014,17,,1997,0,3420.0,9655.0,35.42,35.42
5,Venezuela,VEN,completed,1997,2014,17,,1998,1,3380.0,9360.0,36.11,36.11
5,Venezuela,VEN,completed,1997,2014,17,,1999,2,3530.0,9265.0,38.1,38.1
5,Venezuela,VEN,completed,1997,2014,17,,2000,3,4060.0,9265.0,43.82,43.82
5,Venezuela,VEN,completed,1997,2014,17,,2001,4,4540.0,9205.0,49.32,49.32
5,Venezuela,VEN,completed,1997,2014,17,,2002,5,3940.0,9075.0,43.42,43.42
5,Venezuela,VEN,completed,1997,2014,17,,2003,6,3450.0,9385.0,36.76,36.76
5,Venezuela,VEN,completed,1997,2014,17,,2004,7,4050.0,10065.0,40.24,40.24
5,Venezuela,VEN,completed,1997,2014,17,,2005,8,4910.0,10725.0,45.78,45.78
5,Venezuela,VEN,completed,1997,2014,17,,2006,9,6040.0,11115.0,54.34,54.34
5,Venezuela,VEN,completed,1997,2014,17,,2007,10,7520.0,11455.0,65.65,65.65
5,Venezuela,VEN,completed,1997,2014,17,,2008,11,9260.0,11905.0,77.78,77.78
5,Venezuela,VEN,completed,1997,2014,17,,2009,12,10240.0,12195.0,83.97,83.97
5,Venezuela,VEN,completed,1997,2014,17,,2010,13,11650.0,12275.0,94.91,94.91
5,Venezuela,VEN,completed,1997,2014,17,,2011,14,11850.0,12475.0,94.99,94.99
5,Venezuela,VEN,completed,1997,2014,17,,2012,15,12480.0,12615.0,98.93,98.93
5,Venezuela,VEN,completed,1997,2014,17,,2013,16,10330.0,12745.0,81.05,81.05
5,Venezuela,VEN,completed,1997,2014,17,,2014,17,8380.0,12735.0,65.8,65.8
6,Chile,CHL,completed,1993,2012,19,,1993,0,3450.0,8625.0,40.0,40.0
6,Chile,CHL,completed,1993,2012,19,,1994,1,3740.0,8955.0,41.76,41.76
6,Chile,CHL,completed,1993,2012,19,,1995,2,4430.0,9385.0,47.2,47.2
6,Chile,CHL,completed,1993,2012,19,,1996,3,5070.0,9645.0,52.57,52.57
6,Chile,CHL,completed,1993,2012,19,,1997,4,5580.0,9655.0,57.79,57.79
6,Chile,CHL,completed,1993,2012,19,,1998,5,5470.0,9360.0,58.44,58.44
6,Chile,CHL,completed,1993,2012,19,,1999,6,5100.0,9265.0,55.05,55.05
6,Chile,CHL,completed,1993,2012,19,,2000,7,5030.0,9265.0,54.29,54.29
6,Chile,CHL,completed,1993,2012,19,,2001,8,4780.0,9205.0,51.93,51.93
6,Chile,CHL,completed,1993,2012,19,,2002,9,4520.0,9075.0,49.81,49.81
6,Chile,CHL,completed,1993,2012,19,,2003,10,4570.0,9385.0,48.69,48.69
6,Chile,CHL,completed,1993,2012,19,,2004,11,5200.0,10065.0,51.66,51.66
6,Chile,CHL,completed,1993,2012,19,,2005,12,6200.0,10725.0,57.81,57.81
6,Chile,CHL,completed,1993,2012,19,,2006,13,7350.0,11115.0,66.13,66.13
6,Chile,CHL,completed,1993,2012,19,,2007,14,8700.0,11455.0,75.95,75.95
6,Chile,CHL,completed,1993,2012,19,,2008,15,9950.0,11905.0,83.58,83.58
6,Chile,CHL,completed,1993,2012,19,,2009,16,9880.0,12195.0,81.02,81.02
6,Chile,CHL,completed,1993,2012,19,,2010,17,10720.0,12275.0,87.33,87.33
6,Chile,CHL,completed,1993,2012,19,,2011,18,11860.0,12475.0,95.07,95.07
6,Chile,CHL,completed,1993,2012,19,,2012,19,14170.0,12615.0,112.33,100.0
7,Argentina,ARG,completed,1991,2014,23,slowest,1991,0,3850.0,7910.0,48.67,48.67
7,Argentina,ARG,completed,1991,2014,23,slowest,1992,1,6040.0,8355.0,72.29,72.29
7,Argentina,ARG,completed,1991,2014,23,slowest,1993,2,7080.0,8625.0,82.09,82.09
7,Argentina,ARG,completed,1991,2014,23,slowest,1994,3,7570.0,8955.0,84.53,84.53
7,Argentina,ARG,completed,1991,2014,23,slowest,1995,4,7310.0,9385.0,77.89,77.89
7,Argentina,ARG,completed,1991,2014,23,slowest,1996,5,7680.0,9645.0,79.63,79.63
7,Argentina,ARG,completed,1991,2014,23,slowest,1997,6,8080.0,9655.0,83.69,83.69
7,Argentina,ARG,completed,1991,2014,23,slowest,1998,7,7960.0,9360.0,85.04,85.04
7,Argentina,ARG,completed,1991,2014,23,slowest,1999,8,7510.0,9265.0,81.06,81.06
7,Argentina,ARG,completed,1991,2014,23,slowest,2000,9,7400.0,9265.0,79.87,79.87
7,Argentina,ARG,completed,1991,2014,23,slowest,2001,10,6930.0,9205.0,75.29,75.29
7,Argentina,ARG,completed,1991,2014,23,slowest,2002,11,4010.0,9075.0,44.19,44.19
7,Argentina,ARG,completed,1991,2014,23,slowest,2003,12,3620.0,9385.0,38.57,38.57
7,Argentina,ARG,completed,1991,2014,23,slowest,2004,13,3340.0,10065.0,33.18,33.18
7,Argentina,ARG,completed,1991,2014,23,slowest,2005,14,4230.0,10725.0,39.44,39.44
7,Argentina,ARG,completed,1991,2014,23,slowest,2006,15,5440.0,11115.0,48.94,48.94
7,Argentina,ARG,completed,1991,2014,23,slowest,2007,16,6460.0,11455.0,56.39,56.39
7,Argentina,ARG,completed,1991,2014,23,slowest,2008,17,7600.0,11905.0,63.84,63.84
7,Argentina,ARG,completed,1991,2014,23,slowest,2009,18,7720.0,12195.0,63.3,63.3
7,Argentina,ARG,completed,1991,2014,23,slowest,2010,19,9160.0,12275.0,74.62,74.62
7,Argentina,ARG,completed,1991,2014,23,slowest,2011,20,10590.0,12475.0,84.89,84.89
7,Argentina,ARG,completed,1991,2014,23,slowest,2012,21,11770.0,12615.0,93.3,93.3
7,Argentina,ARG,completed,1991,2014,23,slowest,2013,22,12760.0,12745.0,100.12,100.0
7,Argentina,ARG,completed,1991,2014,23,slowest,2014,23,12240.0,12735.0,96.11,96.11
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
# the completed runs that frame every panel, from figure 3
REF = {
    "fastest": ("Russia", [33.88, 41.49, 52.27, 66.0, 80.47, 75.69, 81.3, 88.66, 100.0]),
    "median": ("Romania", [36.18, 44.08, 56.83, 73.92, 75.6, 71.45, 72.79, 73.4, 73.68, 76.64, 77.03, 77.32, 83.2, 92.85, 100.0, 100.0, 100.0]),
    "slowest": ("Argentina", [48.67, 72.29, 82.09, 84.53, 77.89, 79.63, 83.69, 85.04, 81.06, 79.87, 75.29, 44.19, 38.57, 33.18, 39.44, 48.94, 56.39, 63.84, 63.3, 74.62, 84.89, 93.3, 100.0, 96.11])}
NCOL, XMAX, LINE, DONE = 3, 33, NAVY, True
KEY = [("Completed run, from entry (open dot)", NAVY, "l"), ("Fastest to slowest run", BAND, "s"), ("Median run", "#8A93A6", "t")]
RUNS, SPAN = {}, {}
for r in ROWS:
    RUNS.setdefault(r["economy"], []).append((int(r["years_since_entry"]), float(r["income_pct_censored_100"])))
    SPAN[r["economy"]] = (int(r["run_start"]), int(r["run_end"]), r["tag"])

def plot(fig):
    n = len(RUNS); nrow = -(-n // NCOL)
    axes = fig.subplots(nrow, NCOL, squeeze=False, gridspec_kw=dict(left=0, right=1, bottom=0, top=1, hspace=0.56, wspace=0.10))
    fast, med, slow = (REF[k][1] for k in ("fastest", "median", "slowest"))
    xb = np.arange(len(slow)); up = np.array([fast[x] if x < len(fast) else 100 for x in xb]); lo = np.minimum(slow, up)
    for k, ax in enumerate(axes.flat):
        if k >= n:
            ax.axis("off"); continue
        name = list(RUNS)[k]; x, y = np.array(RUNS[name]).T; a, b, tag = SPAN[name]
        style_axes(ax, yticks=True)
        ax.fill_between(xb, lo, up, color=BAND, lw=0, zorder=1)
        ax.plot(range(len(med)), med, color="#8A93A6", lw=2.0, zorder=2)
        ax.plot([0, XMAX], [100, 100], color=INK, lw=2.0, dashes=(1, 1.6), zorder=2)
        ax.plot(x, y, color=LINE, lw=5, solid_capstyle="round", zorder=4)
        ax.plot(x[0 if DONE else -1], y[0 if DONE else -1], "o", mfc="white", mec=LINE, mew=3, ms=10, zorder=5, clip_on=False)
        if DONE:
            ax.plot(x[-1], y[-1], "o", color=LINE, ms=11, zorder=5, clip_on=False)
        ax.set_xlim(-0.8, XMAX); ax.set_ylim(10, 106); ax.set_xticks(range(0, XMAX, 10)); ax.set_yticks([25, 50, 75, 100])
        px = 1 / ax.get_window_extent().height
        ax.text(0, 1 + 62 * px, name + (f": {tag}" if tag else ""), transform=ax.transAxes, color=RED if tag else INK, fontfamily=ARIAL,
                fontweight="bold", fontsize=44 * PX, ha="left", va="baseline")
        ax.text(0, 1 + 16 * px, f"{b - a} years, {a} to {b}", transform=ax.transAxes, color=LABEL, fontfamily=CALIBRI, fontsize=38 * PX,
                ha="left", va="baseline")
        if k % NCOL:
            ax.set_yticklabels([])
        if k + NCOL < n:
            ax.set_xticklabels([])
    key(axes[0][0], KEY, y=1 + 168 / axes[0][0].get_window_extent().height)

compose(plot, "Completed runs from UMIC to HIC",
        "GNI per capita as a percent of the HIC entry line, by years since entry",
        "Source: World Bank OGHIST and WDI, July 2026 release.\n"
        "Note: UMIC and HIC are upper-middle- and high-income countries. Economies of at least 10 million people, fastest to slowest. A run ends in "
        "the first year the next bracket is reached. The entry line is that of each year, and values are capped at 100.\n"
        "Read more: movingfrontiers.substack.com/retire-the-middle-income-trap",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
