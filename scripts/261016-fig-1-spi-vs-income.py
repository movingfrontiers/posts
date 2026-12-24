# Figure 1: Social Progress Index and GDP per capita, seven economies, 2011 to 2025
#
# Social Progress Imperative, 2026 Global Social Progress Index (ranked countries), October 2026. GDP per capita in constant 2021
# international dollars, from the same release.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2500, 150, 200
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
NAME = "261016-fig-1-spi-vs-income"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def spread(vals, gap):
    """Move label positions apart until neighbours are at least `gap` apart, keeping their order (high to low)."""
    p = list(vals)
    for _ in range(600):
        moved = False
        for i in range(len(p) - 1):
            d = gap - (p[i] - p[i + 1])
            if d > 1e-9:
                p[i] += d / 2; p[i + 1] -= d / 2; moved = True
        if not moved:
            break
    return p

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
country,spicountrycode,spiyear,status,score_spi,score_nbmc,score_ws,score_sh,score_ps,score_abk,score_aic,score_hw,score_eq,score_pr,score_pfc,score_incl,score_aae,GDPpc,population
Brazil,BRA,2011,Ranked,68.01,85.74,77.8,82.35000000000001,61.09,64.82000000000001,57.13,57.56,69.87,71.35000000000001,76.78,68.19,43.46,18062.1581,193701929
Brazil,BRA,2012,Ranked,68.95,86.12,77.07000000000001,82.02,61.480000000000004,65.23,66.11,58.89,70.12,71.76,77.35000000000001,67.4,43.86,18627.8105,195284734
Brazil,BRA,2013,Ranked,69.24,86.33,76.15,82.11,61.63,66.05,67.09,59.7,70.35000000000001,71.7,77.24,68.25,44.300000000000004,18832.2196,196876111
Brazil,BRA,2014,Ranked,69.01,86.47,76.15,82.11,60.31,65.97,65.92,60.69,70.73,69.62,76.55,68.43,45.19,19241.506,198478299
Brazil,BRA,2015,Ranked,69.27,86.54,77.08,82.68,60.27,65.62,67.53,60.86,70.83,69.03,76.5,68.59,45.730000000000004,19183.1727,200085127
Brazil,BRA,2016,Ranked,69.71000000000001,86.58,77.51,82.88,60.03,65.89,71.87,61.07,71.4,68.36,76.73,67.49,46.7,18357.0691,201675532
Brazil,BRA,2017,Ranked,69.4,86.52,78.08,83.39,60.46,66.0,72.19,61.57,71.69,65.74,76.56,64.46000000000001,46.13,17620.927200000002,203218114
Brazil,BRA,2018,Ranked,69.69,86.33,78.59,83.88,59.86,66.48,78.26,61.15,71.8,64.72,75.65,62.99,46.53,17724.48,204703445
Brazil,BRA,2019,Ranked,69.38,86.37,79.29,84.77,60.370000000000005,66.23,78.9,61.43,72.54,60.89,75.26,62.230000000000004,44.300000000000004,17917.749200000002,206107261
Brazil,BRA,2020,Ranked,68.85000000000001,86.06,79.24,84.46000000000001,62.230000000000004,64.97,79.11,60.800000000000004,72.91,59.050000000000004,74.96000000000001,58.5,43.89,18018.6209,207455459
Brazil,BRA,2021,Ranked,69.52,85.27,79.59,84.52,63.980000000000004,65.28,81.46000000000001,60.85,73.02,59.82,75.77,59.45,45.27,17327.5157,208660842
Brazil,BRA,2022,Ranked,69.5,85.35000000000001,80.23,84.67,64.56,65.39,80.61,59.63,73.36,59.54,75.37,59.85,45.47,18075.706000000002,209550294
Brazil,BRA,2023,Ranked,70.02,84.57000000000001,81.24,85.95,65.44,67.63,80.8,59.11,73.24,58.26,76.06,61.03,46.910000000000004,18554.0462,210306415
Brazil,BRA,2024,Ranked,72.13,86.0,81.26,86.78,66.3,69.24,81.98,61.2,72.88,67.41,79.33,63.17,50.04,19079.8122,211140729
Brazil,BRA,2025,Ranked,72.74,86.64,81.44,87.18,66.4,70.49,83.19,62.32,73.45,68.11,79.92,63.35,50.42,19647.909600000003,211998573
China,CHN,2011,Ranked,59.94,88.71000000000001,71.93,74.0,75.74,72.67,46.37,58.81,50.93,25.93,74.74,44.28,35.13,10476.3124,1337705000
China,CHN,2012,Ranked,61.22,89.33,73.08,75.71000000000001,76.92,73.45,53.0,59.78,51.07,25.98,75.23,44.62,36.53,11405.017300000001,1345035000
China,CHN,2013,Ranked,61.83,89.8,73.46000000000001,76.3,77.07000000000001,74.08,55.77,60.72,51.0,25.650000000000002,75.27,45.15,37.7,12217.8543,1354190000
China,CHN,2014,Ranked,62.42,90.22,73.73,77.29,77.86,73.93,60.09,61.34,51.02,25.650000000000002,74.74,44.160000000000004,39.03,13080.828800000001,1363240000
China,CHN,2015,Ranked,62.910000000000004,90.55,73.69,78.85000000000001,78.87,74.17,61.27,62.47,49.300000000000004,24.23,75.42,43.76,42.37,13968.5815,1371860000
China,CHN,2016,Ranked,63.75,90.85000000000001,73.58,80.4,79.79,74.28,64.53,63.410000000000004,49.35,24.48,75.62,44.58,44.08,14856.7808,1379860000
China,CHN,2017,Ranked,64.22,91.15,73.34,81.77,80.67,74.5,65.88,63.57,48.2,25.21,76.25,44.87,45.230000000000004,15772.7648,1387790000
China,CHN,2018,Ranked,64.88,91.41,73.21000000000001,83.09,81.55,74.86,68.41,63.0,48.9,24.78,76.93,45.81,46.63,16757.9736,1396215000
China,CHN,2019,Ranked,65.71000000000001,91.64,74.84,84.58,82.85000000000001,75.4,69.67,62.78,50.300000000000004,23.72,77.45,47.21,48.04,17806.7902,1402760000
China,CHN,2020,Ranked,66.88,91.85000000000001,76.72,85.92,84.3,75.94,72.9,63.190000000000005,52.99,23.7,77.34,48.76,48.96,18820.5131,1407745000
China,CHN,2021,Ranked,68.22,92.03,78.59,87.09,85.64,76.33,75.03,64.8,55.13,23.71,77.22,51.27,51.86,19215.1542,1411100000
China,CHN,2022,Ranked,69.11,92.16,79.5,87.67,85.84,76.67,76.82000000000001,65.59,56.53,24.7,77.08,52.980000000000004,53.730000000000004,20843.2978,1412360000
China,CHN,2023,Ranked,68.69,92.33,79.4,87.62,85.01,74.04,76.68,64.94,56.2,25.25,75.03,51.95,55.85,21499.3823,1412175000
China,CHN,2024,Ranked,68.68,92.5,79.12,87.51,84.01,73.54,80.77,64.29,55.88,24.27,73.37,51.74,57.17,22687.0759,1410710000
China,CHN,2025,Ranked,68.82000000000001,92.58,79.18,88.43,84.14,73.08,79.45,64.18,55.6,25.13,72.86,52.620000000000005,58.64,23845.619700000003,1408975000
Indonesia,IDN,2011,Ranked,59.95,67.76,68.18,63.79,82.55,72.05,39.35,48.36,60.63,62.38,69.79,48.230000000000004,36.38,8848.2247,246305322
Indonesia,IDN,2012,Ranked,61.300000000000004,69.13,68.72,66.45,82.98,72.34,47.62,48.78,60.550000000000004,62.34,70.27,49.34,37.13,9274.9696,249470032
Indonesia,IDN,2013,Ranked,61.870000000000005,70.37,69.56,69.45,82.88,71.27,48.38,49.68,60.26,62.2,72.07000000000001,47.92,38.44,9708.6118,252698525
Indonesia,IDN,2014,Ranked,61.730000000000004,71.37,71.41,71.93,82.7,70.19,45.88,49.51,59.33,61.08,70.8,47.56,39.04,10121.8142,255852467
Indonesia,IDN,2015,Ranked,62.18,72.22,71.67,74.52,81.99,70.77,46.13,50.53,59.32,61.43,71.17,46.69,39.68,10504.386900000001,258877399
Indonesia,IDN,2016,Ranked,62.92,72.85000000000001,71.29,76.98,81.78,71.31,47.61,49.82,58.38,64.19,71.74,47.94,41.09,10893.662100000001,261799249
Indonesia,IDN,2017,Ranked,63.59,73.59,71.41,79.67,81.65,72.04,49.34,49.63,57.99,64.4,73.11,47.42,42.87,11319.663400000001,264627418
Indonesia,IDN,2018,Ranked,64.6,74.26,72.23,81.37,81.81,71.9,55.71,49.5,58.61,63.440000000000005,73.94,48.36,44.09,11772.5743,267346658
Indonesia,IDN,2019,Ranked,65.11,74.97,71.8,83.18,82.27,72.73,57.71,49.71,59.03,63.34,73.73,48.58,44.32,12262.231,269951846
Indonesia,IDN,2020,Ranked,65.85,75.5,72.5,84.12,81.65,74.62,65.07000000000001,49.730000000000004,59.230000000000004,61.940000000000005,72.84,47.89,45.14,12757.785100000001,272489381
Indonesia,IDN,2021,Ranked,65.83,75.82000000000001,73.72,85.93,82.42,74.01,67.14,49.21,60.47,55.71,73.01,47.53,44.99,12388.5449,274814866
Indonesia,IDN,2022,Ranked,66.28,75.49,75.42,86.89,82.25,74.31,69.03,48.07,60.550000000000004,56.56,72.8,48.26,45.75,12757.0746,276758053
Indonesia,IDN,2023,Ranked,66.62,74.29,75.76,89.38,82.84,77.21000000000001,68.37,47.1,59.21,56.15,74.23,48.64,46.22,13334.2654,278830529
Indonesia,IDN,2024,Ranked,67.42,76.44,75.55,90.65,83.10000000000001,78.43,69.64,51.02,60.27,53.58,75.12,48.44,46.76,13889.974900000001,281190067
Indonesia,IDN,2025,Ranked,68.11,76.9,75.71000000000001,91.92,83.17,78.08,69.37,51.34,59.800000000000004,59.81,75.32000000000001,48.71,47.15,14470.4372,283487931
India,IND,2011,Ranked,51.300000000000004,56.5,49.84,50.660000000000004,74.35000000000001,54.64,43.99,46.92,43.61,64.43,56.19,41.38,33.12,5059.282700000001,1243481564
India,IND,2012,Ranked,51.83,57.870000000000005,50.02,51.93,72.93,54.410000000000004,50.58,47.37,43.12,64.65,56.15,38.19,34.74,5249.549300000001,1261224954
India,IND,2013,Ranked,52.300000000000004,59.34,52.27,53.14,73.33,54.77,50.44,46.62,41.730000000000004,64.89,56.61,38.95,35.550000000000004,5460.4377,1278674502
India,IND,2014,Ranked,52.730000000000004,60.95,54.01,53.370000000000005,72.01,56.11,51.35,46.67,40.08,66.01,57.160000000000004,39.63,35.37,5732.2419,1295829511
India,IND,2015,Ranked,53.44,62.440000000000005,55.89,55.86,73.12,56.64,52.33,46.49,39.0,65.05,59.050000000000004,41.28,34.17,6079.8439,1312277191
India,IND,2016,Ranked,53.910000000000004,63.660000000000004,56.32,58.9,73.93,57.33,57.7,47.15,37.03,63.64,58.0,38.9,34.37,6488.146000000001,1328024498
India,IND,2017,Ranked,54.410000000000004,64.77,57.300000000000004,61.43,76.14,59.19,56.74,47.35,36.24,62.18,59.02,38.62,33.92,6940.6259,1343944296
India,IND,2018,Ranked,55.35,65.85,58.81,63.65,76.34,59.34,62.050000000000004,47.46,33.95,61.46,60.43,40.15,34.7,7326.606900000001,1359657400
India,IND,2019,Ranked,56.03,67.0,60.620000000000005,65.31,76.27,60.58,60.79,46.76,35.95,61.36,60.94,41.5,35.26,7714.3397,1374659064
India,IND,2020,Ranked,56.39,67.84,62.96,69.12,75.68,60.980000000000004,61.83,47.410000000000004,34.97,58.95,61.21,40.49,35.26,7930.091100000001,1389030312
India,IND,2021,Ranked,57.26,68.2,64.65,70.64,75.32000000000001,61.54,62.7,47.67,39.13,58.78,60.9,41.660000000000004,35.97,7399.5307,1402617695
India,IND,2022,Ranked,58.120000000000005,67.63,65.9,73.28,75.05,64.2,60.02,47.45,40.11,59.79,61.72,45.47,36.82,8050.0186,1414203896
India,IND,2023,Ranked,57.65,67.13,65.84,74.61,74.83,65.4,60.6,42.980000000000004,38.06,57.480000000000004,61.940000000000005,45.81,37.07,8594.3919,1425423212
India,IND,2024,Ranked,58.31,69.12,65.91,75.38,75.92,65.75,61.410000000000004,47.980000000000004,39.0,53.76,63.230000000000004,45.26,37.050000000000004,9301.756000000001,1438069596
India,IND,2025,Ranked,58.79,70.08,66.47,76.37,76.34,68.0,63.36,48.95,38.56,52.39,63.9,43.56,37.480000000000004,9817.070800000001,1450935791
Japan,JPN,2011,Ranked,84.88,92.74,92.94,96.12,82.71000000000001,94.23,75.63,85.72,91.60000000000001,90.09,80.12,74.12,62.49,40881.7972,128070000
Japan,JPN,2012,Ranked,85.48,92.66,93.61,96.72,82.99,94.29,80.9,86.08,91.65,90.09,80.41,73.78,62.54,40967.343100000006,127833000
Japan,JPN,2013,Ranked,85.56,92.57000000000001,93.3,96.88,83.59,94.54,81.05,85.74,91.68,90.07000000000001,80.72,73.89,62.65,41596.923800000004,127629000
Japan,JPN,2014,Ranked,85.99,92.53,92.95,97.04,84.05,94.87,85.77,85.68,91.71000000000001,90.03,80.94,73.43,62.84,42492.244,127445000
Japan,JPN,2015,Ranked,86.08,92.44,93.16,96.9,83.78,95.10000000000001,85.89,85.61,91.45,91.35000000000001,81.61,72.99,62.65,42674.6976,127276000
Japan,JPN,2016,Ranked,86.11,92.38,93.36,96.83,84.16,95.41,84.59,86.01,91.39,91.72,82.05,72.56,62.84,43386.710100000004,127141000
Japan,JPN,2017,Ranked,86.36,92.32000000000001,93.47,96.83,84.69,95.91,85.33,86.29,91.41,90.98,82.65,73.23,63.160000000000004,43736.1305,127076000
Japan,JPN,2018,Ranked,86.64,92.26,93.25,96.69,85.23,95.99000000000001,87.24,86.49,91.62,91.12,82.72,73.86,63.18,44505.2793,126972000
Japan,JPN,2019,Ranked,86.7,92.21000000000001,93.16,96.4,85.56,95.88,86.7,85.93,91.92,91.12,83.79,74.51,63.190000000000005,44848.4899,126811000
Japan,JPN,2020,Ranked,86.72,92.18,93.27,96.33,85.81,95.71000000000001,86.46000000000001,85.16,92.15,91.28,83.77,75.39,63.11,44730.9103,126633000
Japan,JPN,2021,Ranked,86.89,92.11,93.62,96.26,85.93,95.59,86.29,85.45,92.26,90.99,84.44,77.23,62.52,42992.4796,126261000
Japan,JPN,2022,Ranked,86.91,91.98,93.53,96.33,86.07000000000001,95.38,84.24,86.56,92.4,91.01,84.39,77.9,63.160000000000004,44355.3487,125681593
Japan,JPN,2023,Ranked,86.95,91.85000000000001,93.12,96.12,86.06,95.28,85.3,86.43,92.35000000000001,91.13,84.08,78.58,63.14,44972.3438,125124989
Japan,JPN,2024,Ranked,86.99,91.72,92.81,96.12,86.10000000000001,95.36,86.09,85.98,92.17,91.26,84.03,79.54,62.75,45858.6595,124516650
Japan,JPN,2025,Ranked,87.23,91.76,92.81,95.98,85.97,95.67,86.35000000000001,86.36,92.14,90.54,84.37,80.39,64.47,46097.43,123975371
"Korea, Republic of",KOR,2011,Ranked,82.12,93.7,91.88,93.66,76.69,85.77,88.41,78.77,83.08,80.21000000000001,75.84,63.88,73.57000000000001,37610.9729,49554112
"Korea, Republic of",KOR,2012,Ranked,82.46000000000001,93.78,91.58,93.77,78.06,86.96000000000001,88.43,79.76,83.3,79.64,76.13,64.11,74.02,38698.4611,49936638
"Korea, Republic of",KOR,2013,Ranked,82.57000000000001,93.83,91.28,93.19,78.78,86.60000000000001,88.54,80.36,83.51,79.64,75.76,65.18,74.21000000000001,39420.4194,50199853
"Korea, Republic of",KOR,2014,Ranked,82.29,93.87,90.94,92.61,79.99,85.78,87.99,80.11,83.60000000000001,77.98,75.42,64.99,74.15,40483.2534,50428893
"Korea, Republic of",KOR,2015,Ranked,82.39,93.89,90.95,92.47,80.52,85.68,88.78,80.91,83.14,77.83,75.60000000000001,64.87,74.07000000000001,41518.0942,50746659
"Korea, Republic of",KOR,2016,Ranked,82.57000000000001,93.92,90.95,92.61,81.22,86.27,88.38,81.95,83.29,77.43,75.35000000000001,65.34,74.07000000000001,42459.9029,51014947
"Korea, Republic of",KOR,2017,Ranked,82.74,93.95,90.3,92.26,82.21000000000001,86.01,89.5,82.95,83.0,77.03,74.49,67.27,73.88,43538.0213,51217803
"Korea, Republic of",KOR,2018,Ranked,83.68,93.97,89.55,92.12,82.8,85.99,92.11,83.72,83.27,81.53,76.77,67.62,74.67,44787.6482,51361911
"Korea, Republic of",KOR,2019,Ranked,84.06,93.99,89.57000000000001,91.83,83.79,86.83,92.59,84.3,83.83,82.27,77.38,67.96000000000001,74.42,45890.430400000005,51585058
"Korea, Republic of",KOR,2020,Ranked,84.56,94.0,90.67,92.26,84.81,87.12,93.77,83.73,83.41,82.68,78.54,68.69,75.04,46757.2614,51764822
"Korea, Republic of",KOR,2021,Ranked,85.38,94.04,91.89,92.04,85.69,87.65,93.9,84.18,84.10000000000001,83.10000000000001,81.27,70.67,76.07000000000001,46361.5958,51836239
"Korea, Republic of",KOR,2022,Ranked,85.71000000000001,94.09,92.46000000000001,92.04,86.12,88.02,92.73,85.09,84.13,83.02,81.54,72.18,77.05,48419.6433,51769539
"Korea, Republic of",KOR,2023,Ranked,85.39,94.04,92.49,92.18,85.60000000000001,88.74,92.26,85.23,84.16,81.02,79.62,72.09,77.2,49777.9293,51672569
"Korea, Republic of",KOR,2024,Ranked,85.08,93.87,92.94,92.47,85.26,89.16,91.60000000000001,83.06,83.8,80.32000000000001,80.23,70.94,77.36,50414.208300000006,51712619
"Korea, Republic of",KOR,2025,Ranked,85.14,94.10000000000001,93.05,92.71000000000001,84.79,89.56,91.62,83.83,84.0,78.03,80.65,71.28,78.08,50414.207,51751065
United States,USA,2011,Ranked,84.17,91.56,94.08,94.01,74.48,88.48,84.38,68.60000000000001,82.7,87.87,86.49,78.03,79.31,59789.4129,309378227
United States,USA,2012,Ranked,84.32000000000001,91.53,94.16,93.66,74.38,88.19,85.63,69.05,83.24,87.87,86.4,78.10000000000001,79.67,60245.4844,311839461
United States,USA,2013,Ranked,84.34,91.48,93.76,93.8,73.96000000000001,87.56,87.56,69.47,83.60000000000001,87.4,85.96000000000001,77.64,79.95,61134.530600000006,314339099
United States,USA,2014,Ranked,83.95,91.48,93.7,94.01,73.23,87.31,84.22,69.98,83.89,87.3,86.16,77.13,78.96000000000001,61958.7234,316726282
United States,USA,2015,Ranked,84.04,91.47,93.4,93.59,73.45,87.52,84.99,70.14,84.07000000000001,87.54,86.69,76.88,78.74,63018.803400000004,319257560
United States,USA,2016,Ranked,83.97,91.42,93.33,92.68,73.77,87.69,85.51,70.13,84.38,87.64,86.58,75.93,78.61,64359.4726,321815121
United States,USA,2017,Ranked,84.02,91.44,92.93,91.97,73.56,87.53,87.94,69.59,84.56,86.95,86.76,76.47,78.53,65017.655000000006,324353340
United States,USA,2018,Ranked,83.59,91.52,92.87,91.76,73.01,87.24,89.92,68.89,84.76,83.74,86.88,74.14,78.32000000000001,66155.5556,326608609
United States,USA,2019,Ranked,83.56,91.5,92.81,91.69,73.02,86.97,89.96000000000001,68.81,84.38,82.24,87.86,75.02,78.45,67719.7656,328529577
United States,USA,2020,Ranked,83.46000000000001,91.42,93.62,91.69,73.92,86.63,89.71000000000001,68.25,84.7,81.57000000000001,87.56,74.45,78.07000000000001,69112.6027,330226227
United States,USA,2021,Ranked,83.35000000000001,91.17,93.67,91.27,74.11,86.07000000000001,90.31,68.45,84.82000000000001,79.05,86.91,76.07000000000001,78.35000000000001,67342.0709,331577720
United States,USA,2022,Ranked,82.37,90.87,93.59,89.93,72.4,84.74,89.88,66.36,84.8,78.0,86.42,74.8,76.64,71307.4017,332099760
United States,USA,2023,Ranked,81.72,90.83,93.07000000000001,88.53,71.03,84.71000000000001,89.94,65.7,84.93,78.55,85.15,73.04,75.14,72679.2575,334017321
United States,USA,2024,Ranked,81.35000000000001,91.31,93.29,87.33,71.26,84.78,88.99,66.03,84.99,76.96000000000001,83.35000000000001,73.83,74.09,74158.7164,336806231
United States,USA,2025,Ranked,81.76,91.59,93.53,87.23,71.46000000000001,85.33,88.71000000000001,66.95,85.37,78.3,84.28,74.12,74.32000000000001,75491.6084,340110988
"""
PALETTE = [(NAVY, NAVY), (RED, RED), (SKY, "#3E6FA8"), (GOLD, "#8A6612"), ("#3A8F85", "#2E7A71"), ("#8E7CC3", "#6E5BA8"), ("#B08B62", "#8A6A45"), ("#9AA3AF", "#5F6773"), ("#C2608F", "#A3447A"), ("#7A8F3A", "#61732B")]
ROWS = list(csv.DictReader(CSV.splitlines()))
signed = lambda v: ("+" if v > 0 else "−") + (f"{abs(v):.1f}" if abs(v) >= 0.05 else f"{abs(v):.2f}")

def lines(fig, names, lo, hi, step, gap):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True); end = []
    for (c, n), (col, tc) in zip(names.items(), PALETTE):
        x, v = zip(*[(int(r["spiyear"]), float(r["score_spi"])) for r in ROWS if r["spicountrycode"] == c])
        ax.plot(x, v, color=col, lw=5, solid_capstyle="round", zorder=3); ax.plot([x[0], x[-1]], [v[0], v[-1]], "o", color=col, ms=12, zorder=4, clip_on=False); end.append((v[-1], n, signed(v[-1] - v[0]), tc))
    end.sort(key=lambda e: -e[0])
    for (v, n, s, tc), y in zip(end, spread([e[0] for e in end], gap)): T(ax, 2025.5, y, f"{n} {s}", tc, ha="left")
    ax.set_xlim(2011, 2025.1); ax.set_ylim(lo, hi); ax.set_yticks(range(int(np.ceil(lo / step)) * step, hi + 1, step)); ax.set_xticks([2011, 2015, 2020, 2025])
#         label positions: GDP per capita, index, alignment
AT = {"USA": (72000, 79.4, "center"), "CHN": (26000, 68.8, "left"), "JPN": (42500, 88.7, "center"), "KOR": (35300, 82.1, "right"), "IND": (10700, 57.4, "left"), "IDN": (13300, 68.7, "right"), "BRA": (21300, 73.0, "left")}
NAMES = {"USA": "United States", "CHN": "China", "JPN": "Japan", "KOR": "Rep. of Korea", "IND": "India", "IDN": "Indonesia", "BRA": "Brazil"}

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True); ax.set_xscale("log")
    for (c, n), (col, tc) in zip(NAMES.items(), PALETTE):
        x, v = zip(*[(float(r["GDPpc"]), float(r["score_spi"])) for r in ROWS if r["spicountrycode"] == c and r["GDPpc"]]); ax.plot(x, v, color=col, lw=5, solid_capstyle="round", zorder=3)
        ax.plot(x[0], v[0], "o", mfc="white", mec=col, mew=3.6, ms=14, zorder=5); ax.plot(x[-1], v[-1], "o", color=col, ms=16, zorder=5); T(ax, AT[c][0], AT[c][1], n, tc, S_HEAD, AT[c][2], zorder=6)
    t = [5000, 10000, 20000, 40000, 80000]; ax.set_xticks(t); ax.set_xticklabels([f"{v:,}" for v in t]); ax.minorticks_off(); ax.set_xlim(4400, 105000); ax.set_ylim(49, 91); ax.set_yticks(range(50, 91, 10))
    ax.set_xlabel("GDP per capita, international dollars, log scale", fontfamily=ARIAL, fontweight="bold", fontsize=46 * PX, color=INK, labelpad=16); key(ax, [("2011", INK, "o"), ("2025", INK, "o")], y=1.02); ax.lines[-2].set(markerfacecolor="white", markeredgecolor=INK, markeredgewidth=2.4)

compose(plot, "Since 2011 the United States has grown richer while its social progress fell", "Social Progress Index and GDP per capita, 2011 to 2025",
        "Source: Social Progress Imperative, 2026 Global Social Progress Index.\n"
        "Read more: movingfrontiers.substack.com/social-progress-index",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
