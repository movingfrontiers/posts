# Figure 10: Distribution of daily welfare within each income group, 2025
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

W, H, M, DPI = 2160, 2547, 150, 200
PX = 72 / DPI
GAP_TITLE_UNIT, GAP_UNIT_EXPL, GAP_HEAD_PLOT, GAP_PLOT_CAP, GAP_CAP_MARK = 34, 22, 70, 70, 90
NAVY, RED, SKY, GOLD = "#0B2265", "#D0412F", "#5B8FCC", "#C9962B"
GREEN, ORANGE = "#00897B", "#F9A825"          # upper-middle and lower-middle income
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
NAME = "260914-fig-10-group-skew"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
welfare,density_per_dollar_L,density_per_dollar_LM,density_per_dollar_UM,density_per_dollar_H
0.1025,0.0,0.0,0.0,0.0
0.1078,0.0,0.0,0.0,0.0
0.1133,1e-06,0.0,0.0,1e-06
0.1191,4e-06,0.0,1e-06,4e-06
0.1252,1.1e-05,1e-06,1e-06,1.1e-05
0.1317,2.8e-05,2e-06,3e-06,2.7e-05
0.1384,6.7e-05,4e-06,8e-06,6.4e-05
0.1455,0.000152,1e-05,1.8e-05,0.000142
0.153,0.000325,2.2e-05,3.8e-05,0.000296
0.1608,0.000656,4.6e-05,7.4e-05,0.000581
0.169,0.00125,8.9e-05,0.000137,0.001072
0.1777,0.002255,0.000162,0.000238,0.001857
0.1868,0.003847,0.000279,0.000388,0.003025
0.1964,0.00622,0.000453,0.000596,0.00463
0.2065,0.009539,0.000697,0.000862,0.006662
0.2171,0.0139,0.001016,0.001175,0.009012
0.2282,0.019273,0.001404,0.00151,0.011461
0.2399,0.025478,0.001846,0.001831,0.01371
0.2522,0.032185,0.002314,0.002102,0.015431
0.2651,0.038961,0.002776,0.002288,0.016353
0.2787,0.045347,0.003201,0.002368,0.016336
0.293,0.050965,0.003569,0.002342,0.015411
0.308,0.055603,0.003876,0.002224,0.013771
0.3238,0.059265,0.004132,0.002038,0.011717
0.3404,0.062164,0.004361,0.001815,0.009571
0.3579,0.064665,0.004592,0.00158,0.007603
0.3762,0.067188,0.004853,0.001353,0.00598
0.3955,0.070114,0.00516,0.00115,0.004759
0.4158,0.073709,0.005525,0.000978,0.003904
0.4371,0.078092,0.005948,0.000844,0.003329
0.4595,0.083245,0.006423,0.00075,0.002934
0.4831,0.089056,0.006946,0.000698,0.002634
0.5078,0.09537,0.007513,0.000686,0.002375
0.5339,0.102033,0.008126,0.00071,0.002129
0.5613,0.108927,0.008789,0.000764,0.001894
0.59,0.115978,0.00951,0.000839,0.001677
0.6203,0.123146,0.010297,0.00093,0.001492
0.6521,0.130415,0.011159,0.001029,0.001347
0.6855,0.137774,0.012102,0.001133,0.001247
0.7207,0.145205,0.013133,0.001241,0.001189
0.7576,0.152676,0.014257,0.001352,0.001163
0.7965,0.160146,0.01548,0.00147,0.001158
0.8373,0.167562,0.016811,0.001597,0.001161
0.8802,0.174869,0.018259,0.001737,0.001159
0.9253,0.18201,0.019834,0.001894,0.001147
0.9728,0.188927,0.021551,0.002069,0.001124
1.0227,0.195564,0.023424,0.002266,0.001095
1.0751,0.201865,0.025465,0.002488,0.001068
1.1302,0.207772,0.027683,0.00274,0.001052
1.1882,0.213222,0.030083,0.003029,0.001055
1.2491,0.218148,0.032665,0.003361,0.001077
1.3131,0.222482,0.035424,0.003745,0.001118
1.3805,0.226159,0.038357,0.004188,0.001169
1.4512,0.229122,0.041459,0.004697,0.001223
1.5256,0.23132,0.044731,0.005276,0.001272
1.6039,0.23271,0.048181,0.005931,0.001309
1.6861,0.233254,0.051818,0.006665,0.001334
1.7725,0.232917,0.055653,0.007483,0.001346
1.8634,0.231666,0.059693,0.008389,0.001345
1.959,0.229473,0.063942,0.009387,0.001336
2.0594,0.226321,0.068398,0.010479,0.001321
2.165,0.222213,0.073056,0.011665,0.001303
2.276,0.217174,0.077909,0.012944,0.001285
2.3927,0.211257,0.082951,0.014314,0.001271
2.5154,0.204542,0.088175,0.015771,0.001265
2.6443,0.197127,0.093566,0.017311,0.001268
2.7799,0.189118,0.099094,0.01893,0.00128
2.9224,0.180621,0.10471,0.020629,0.001297
3.0723,0.171732,0.110336,0.022415,0.001319
3.2298,0.162533,0.115863,0.024298,0.001341
3.3954,0.153093,0.121149,0.026294,0.001364
3.5695,0.143478,0.126027,0.028421,0.001388
3.7525,0.133755,0.130311,0.030691,0.001416
3.9449,0.124003,0.133805,0.033099,0.001452
4.1471,0.114313,0.136326,0.035623,0.001497
4.3598,0.104782,0.137709,0.038214,0.001554
4.5833,0.095512,0.137833,0.040801,0.001622
4.8183,0.086597,0.136627,0.043296,0.001702
5.0653,0.078116,0.134078,0.045608,0.001792
5.325,0.07013,0.130234,0.047657,0.001893
5.598,0.062679,0.125201,0.04938,0.002005
5.885,0.055783,0.11913,0.050744,0.002128
6.1868,0.04945,0.11221,0.051747,0.002263
6.504,0.043672,0.104649,0.052406,0.002408
6.8375,0.038434,0.096664,0.052756,0.00256
7.188,0.033714,0.088463,0.05284,0.002718
7.5566,0.029486,0.08024,0.052695,0.002881
7.944,0.025717,0.072166,0.052352,0.003047
8.3513,0.022372,0.064381,0.051832,0.00322
8.7795,0.019411,0.056996,0.051147,0.003404
9.2296,0.016799,0.050096,0.050301,0.003605
9.7028,0.014497,0.043737,0.049295,0.003828
10.2003,0.012473,0.03795,0.048129,0.00408
10.7233,0.010697,0.032746,0.046805,0.004364
11.273,0.009142,0.02812,0.04533,0.004683
11.851,0.007786,0.024047,0.043712,0.005037
12.4586,0.006609,0.020494,0.041966,0.005425
13.0974,0.005591,0.017418,0.040109,0.005846
13.7689,0.004716,0.014772,0.03816,0.006294
14.4749,0.003967,0.012508,0.036141,0.006766
15.217,0.00333,0.010578,0.034071,0.007257
15.9972,0.002789,0.008937,0.031969,0.007761
16.8174,0.002333,0.007544,0.029856,0.008273
17.6797,0.001949,0.006363,0.02775,0.008788
18.5861,0.001626,0.005364,0.025667,0.009301
19.539,0.001355,0.00452,0.023623,0.009806
20.5408,0.001128,0.003808,0.021635,0.010298
21.594,0.000938,0.00321,0.019717,0.010771
22.7011,0.000779,0.002708,0.017881,0.011216
23.865,0.000646,0.002286,0.01614,0.011629
25.0886,0.000536,0.001933,0.014501,0.012002
26.375,0.000445,0.001636,0.012972,0.012332
27.7272,0.000369,0.001385,0.011557,0.012615
29.1488,0.000307,0.001171,0.010256,0.012845
30.6433,0.000256,0.00099,0.009069,0.01302
32.2144,0.000213,0.000834,0.007993,0.013136
33.8661,0.000178,0.000701,0.007022,0.013188
35.6025,0.000149,0.000587,0.006151,0.013174
37.4278,0.000124,0.000491,0.005374,0.013091
39.3468,0.000104,0.000409,0.004683,0.012939
41.3642,8.7e-05,0.000342,0.004072,0.012718
43.485,7.2e-05,0.000286,0.003532,0.012431
45.7145,6e-05,0.000241,0.003058,0.012084
48.0583,5e-05,0.000203,0.002643,0.01168
50.5223,4.2e-05,0.000172,0.002282,0.011226
53.1126,3.4e-05,0.000146,0.001967,0.010729
55.8358,2.8e-05,0.000124,0.001695,0.010197
58.6985,2.3e-05,0.000105,0.001459,0.009636
61.7081,1.9e-05,8.9e-05,0.001256,0.009053
64.8719,1.5e-05,7.4e-05,0.001081,0.008457
68.198,1.2e-05,6.2e-05,0.00093,0.007854
71.6946,1e-05,5.1e-05,0.000799,0.007251
75.3704,8e-06,4.2e-05,0.000686,0.006656
79.2347,7e-06,3.5e-05,0.000588,0.006075
83.2972,5e-06,2.8e-05,0.000503,0.005514
87.5679,4e-06,2.3e-05,0.00043,0.004978
92.0576,3e-06,1.8e-05,0.000367,0.004471
96.7775,3e-06,1.5e-05,0.000313,0.003994
101.7394,2e-06,1.2e-05,0.000265,0.003551
106.9557,2e-06,1e-05,0.000225,0.003142
112.4395,2e-06,8e-06,0.00019,0.002767
118.2044,1e-06,7e-06,0.00016,0.002425
124.2648,1e-06,6e-06,0.000135,0.002117
130.636,1e-06,5e-06,0.000114,0.00184
137.3339,1e-06,4e-06,9.5e-05,0.001593
144.3751,1e-06,3e-06,8e-05,0.001374
151.7774,1e-06,3e-06,6.7e-05,0.00118
159.5592,1e-06,2e-06,5.5e-05,0.001011
167.74,1e-06,2e-06,4.6e-05,0.000862
176.3402,1e-06,1e-06,3.7e-05,0.000733
185.3813,1e-06,1e-06,3e-05,0.000621
194.886,1e-06,1e-06,2.5e-05,0.000524
204.878,0.0,1e-06,2e-05,0.000441
215.3824,0.0,1e-06,1.6e-05,0.00037
226.4253,0.0,1e-06,1.3e-05,0.00031
238.0343,0.0,0.0,1e-05,0.000259
250.2386,0.0,0.0,8e-06,0.000216
263.0686,0.0,0.0,7e-06,0.00018
276.5564,0.0,0.0,6e-06,0.00015
290.7358,0.0,0.0,5e-06,0.000125
"""
ROWS = list(csv.DictReader(CSV.splitlines())); X = np.array([float(r["welfare"]) for r in ROWS])
#          group, name, colour, type colour, right edge, mean, median, share below the mean, population (millions)
PANELS = [("L", "Low income", RED, RED, 12, 3.886, 2.889, 0.660, 767.49), ("LM", "Lower-middle income", ORANGE, "#B8860B", 30, 7.195, 5.776, 0.661, 2946.368),
          ("UM", "Upper-middle income", GREEN, GREEN, 70, 18.958, 13.542, 0.677, 3077.902), ("H", "High income", NAVY, NAVY, 200, 68.556, 53.293, 0.647, 1418.868)]

def plot(fig):
    axes = fig.subplots(2, 2, gridspec_kw=dict(left=0, right=1, bottom=0, top=1, hspace=0.42, wspace=0.12))
    for ax, (g, name, c, tc, hi, mean, med, below, pop) in zip(axes.flat, PANELS):
        style_axes(ax); F = np.array([float(r["density_per_dollar_" + g]) for r in ROWS]); f = lambda v: np.interp(v, X, F); s = (X >= 0.5) & (X <= hi); top = F[s].max() * 1.3
        for lo, up, a in ((0.5, mean, 0.30), (mean, hi, 0.10)):
            q = (X > lo) & (X < up); xs = np.concatenate([[lo], X[q], [up]]); ax.fill_between(xs, 0, f(xs), color=c, alpha=a, lw=0, zorder=1)
        ax.plot(X[s], F[s], color=c, lw=5, solid_capstyle="round", zorder=3)
        ax.plot([med] * 2, [0, top], color=INK, lw=2.6, dashes=(1, 1.6), zorder=4); ax.plot([mean] * 2, [0, top], color=INK, lw=2.6, zorder=4)
        T(ax, mean + hi * 0.02, top, f"Mean ${mean:.0f}", INK, 44 * PX, "left", "top"); T(ax, mean + hi * 0.02, top * 0.885, f"Median ${med:.0f} (dotted)", INK, 44 * PX, "left", "top", bold=False)
        T(ax, hi, top * 0.56, f"{100 * below:.0f}% below\nthe mean", tc, S_HEAD, "right", linespacing=1.05)
        ax.set_xlim(0, hi); ax.set_ylim(0, top); ax.set_xticks({12: range(0, 13, 4), 30: range(0, 31, 10), 70: range(0, 61, 20), 200: range(0, 201, 50)}[hi]); px = 1 / ax.get_window_extent().height
        ax.text(0, 1 + 74 * px, name, transform=ax.transAxes, color=INK, fontfamily=ARIAL, fontweight="bold", fontsize=46 * PX, ha="left", va="baseline")
        T(ax, 0, 1 + 22 * px, f"{pop / 1000:.2f} billion people", LABEL, 42 * PX, "left", "baseline", bold=False, transform=ax.transAxes)

compose(plot, "Across income groups, two thirds of people live below the mean", "Daily welfare within each income group, 2021 PPP dollars per person, 2025",
        "Source: World Bank Poverty and Inequality Platform and income classifications.\n"
        "Note: Each panel has its own dollar scale, drawn from $0.50 a day.\n"
        "movingfrontiers.substack.com/world-bank-income-classification-living-standards",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
