# Figure 9: Distribution of daily welfare across the world population, 2025
#
# World Bank PIP 1000-bin lined-up distributions (March 2026 vintage, 2021 PPP) and World Bank income classifications (OGHIST, July 2026).
# Standards are separated by the typicality lines of $3.80, $9.21 and $26.86 per person per day, where the welfare curve of one income
# group's population stops being the highest and the next takes over.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 1800, 150, 200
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
NAME = "260914-fig-9-world-skew"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
welfare,density_log,density_per_dollar
0.1025,0.0,0.0
0.1078,0.0,0.0
0.1133,0.0,0.0
0.1191,0.0,1e-06
0.1252,0.0,4e-06
0.1317,1e-06,9e-06
0.1384,3e-06,2.2e-05
0.1455,7e-06,4.9e-05
0.153,1.6e-05,0.000104
0.1608,3.3e-05,0.000206
0.169,6.5e-05,0.000385
0.1777,0.000121,0.000679
0.1868,0.000211,0.001128
0.1964,0.000347,0.001768
0.2065,0.00054,0.002616
0.2171,0.000795,0.003661
0.2282,0.001107,0.004852
0.2399,0.001463,0.0061
0.2522,0.001839,0.007293
0.2651,0.002206,0.008321
0.2787,0.002536,0.009098
0.293,0.002809,0.009586
0.308,0.003019,0.009802
0.3238,0.003177,0.009811
0.3404,0.003305,0.00971
0.3579,0.003435,0.009599
0.3762,0.003598,0.009563
0.3955,0.00382,0.009659
0.4158,0.004122,0.009914
0.4371,0.004513,0.010326
0.4595,0.004997,0.010874
0.4831,0.005572,0.011534
0.5078,0.006235,0.012278
0.5339,0.006987,0.013088
0.5613,0.007829,0.013949
0.59,0.008767,0.014858
0.6203,0.009808,0.015812
0.6521,0.010964,0.016813
0.6855,0.012244,0.017861
0.7207,0.013661,0.018956
0.7576,0.015224,0.020095
0.7965,0.016945,0.021276
0.8373,0.018835,0.022495
0.8802,0.020905,0.023749
0.9253,0.02317,0.025039
0.9728,0.025646,0.026364
1.0227,0.028353,0.027725
1.0751,0.031312,0.029125
1.1302,0.034545,0.030565
1.1882,0.038073,0.032044
1.2491,0.041918,0.033559
1.3131,0.046098,0.035106
1.3805,0.050631,0.036677
1.4512,0.055534,0.038267
1.5256,0.060831,0.039872
1.6039,0.066547,0.041492
1.6861,0.072717,0.043127
1.7725,0.079375,0.044781
1.8634,0.086562,0.046453
1.959,0.094315,0.048145
2.0594,0.102674,0.049856
2.165,0.111681,0.051585
2.276,0.121384,0.053332
2.3927,0.131837,0.0551
2.5154,0.143104,0.056892
2.6443,0.15525,0.058711
2.7799,0.168336,0.060555
2.9224,0.182406,0.062416
3.0723,0.197476,0.064277
3.2298,0.213521,0.06611
3.3954,0.230468,0.067877
3.5695,0.248186,0.06953
3.7525,0.266479,0.071014
3.9449,0.285079,0.072266
4.1471,0.303645,0.073218
4.3598,0.321772,0.073805
4.5833,0.339,0.073965
4.8183,0.354852,0.073647
5.0653,0.368867,0.072822
5.325,0.38064,0.071482
5.598,0.38987,0.069644
5.885,0.396383,0.067354
6.1868,0.400149,0.064678
6.504,0.401274,0.061697
6.8375,0.399986,0.058499
7.188,0.396591,0.055174
7.5566,0.391443,0.051802
7.944,0.384904,0.048452
8.3513,0.377318,0.045181
8.7795,0.368995,0.042029
9.2296,0.360199,0.039027
9.7028,0.351152,0.036191
10.2003,0.342029,0.033531
10.7233,0.332967,0.031051
11.273,0.324068,0.028747
11.851,0.315397,0.026613
12.4586,0.306993,0.024641
13.0974,0.298865,0.022819
13.7689,0.291001,0.021135
14.4749,0.283372,0.019577
15.217,0.275934,0.018133
15.9972,0.268643,0.016793
16.8174,0.261459,0.015547
17.6797,0.254349,0.014387
18.5861,0.247299,0.013306
19.539,0.240306,0.012299
20.5408,0.233386,0.011362
21.594,0.226565,0.010492
22.7011,0.219878,0.009686
23.865,0.213368,0.008941
25.0886,0.207076,0.008254
26.375,0.201043,0.007622
27.7272,0.195298,0.007044
29.1488,0.189862,0.006514
30.6433,0.184742,0.006029
32.2144,0.17993,0.005585
33.8661,0.175407,0.005179
35.6025,0.171141,0.004807
37.4278,0.167093,0.004464
39.3468,0.163214,0.004148
41.3642,0.159454,0.003855
43.485,0.155758,0.003582
45.7145,0.152075,0.003327
48.0583,0.148352,0.003087
50.5223,0.144543,0.002861
53.1126,0.140606,0.002647
55.8358,0.136501,0.002445
58.6985,0.132199,0.002252
61.7081,0.127674,0.002069
64.8719,0.122914,0.001895
68.198,0.117916,0.001729
71.6946,0.112693,0.001572
75.3704,0.107269,0.001423
79.2347,0.101682,0.001283
83.2972,0.095978,0.001152
87.5679,0.090209,0.00103
92.0576,0.084427,0.000917
96.7775,0.078682,0.000813
101.7394,0.07302,0.000718
106.9557,0.067485,0.000631
112.4395,0.062116,0.000552
118.2044,0.056948,0.000482
"""
ROWS = list(csv.DictReader(CSV.splitlines())); X = np.array([float(r["welfare"]) for r in ROWS]); F = np.array([float(r["density_per_dollar"]) for r in ROWS])
MEAN, MEDIAN, BELOW = 21.9, 9.45, 0.7395                        # dollars per person per day; share of people below the mean

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax); top = F.max() * 1.22; f = lambda v: np.interp(v, X, F)
    for lo, hi, a in ((0, MEAN, 0.28), (MEAN, 100, 0.10)):
        s = (X > lo) & (X < hi); xs = np.concatenate([[max(lo, X[0])], X[s], [hi]]); ax.fill_between(xs, 0, f(xs), color=NAVY, alpha=a, lw=0, zorder=1)
    s = X <= 101; ax.plot(X[s], F[s], color=NAVY, lw=5.5, solid_capstyle="round", zorder=3)
    ax.plot([MEDIAN] * 2, [0, top], color=INK, lw=2.6, dashes=(1, 1.6), zorder=4); ax.plot([MEAN] * 2, [0, top * 0.8], color=RED, lw=3, zorder=4)
    T(ax, MEDIAN + 1.2, top, f"Median: ${MEDIAN:.0f} a day", INK, S_HEAD, "left", "top"); T(ax, MEAN + 1.2, top * 0.8, f"Mean: ${MEAN:.0f} a day", RED, S_HEAD, "left", "top")
    T(ax, 37, top * 0.48, f"{100 * BELOW:.0f}% of people live\nbelow the world mean", NAVY, S_HEAD, "left", linespacing=1.05); ax.plot([13, 36], [top * 0.225, top * 0.45], color=NAVY, lw=1.8, zorder=4)
    T(ax, 62, top * 0.20, f"{100 * (1 - BELOW):.0f}% live above it, in a tail\nthat runs past $300 a day", LABEL, S_VALUE, "left", bold=False, linespacing=1.05)
    ax.set_xlim(0, 100); ax.set_ylim(0, top); ax.set_xticks(range(0, 101, 20))
    ax.set_xlabel("Dollars per person per day, 2021 PPP", fontfamily=ARIAL, fontweight="bold", fontsize=46 * PX, color=INK, labelpad=16)

compose(plot, "Most of the global population lives below the average", "Distribution of daily welfare across the world population, 2025",
        "Source: World Bank Poverty and Inequality Platform and income classifications.\n"
        "Note: All 218 economies, 8.21 billion people. The figure stops at $100 a day; the top 1 percent live above $165.\n"
        "Read more: movingfrontiers.substack.com/world-bank-income-classification-living-standards",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
