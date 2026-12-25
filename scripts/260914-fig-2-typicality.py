# Figure 2: Where the typicality lines come from, 2025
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

W, H, M, DPI = 2160, 2233, 150, 200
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
NAME = "260914-fig-2-typicality"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
welfare,density_L,density_LM,density_UM,density_H
0.308,0.01713,0.00119,0.00068,0.00424
0.3238,0.01919,0.00134,0.00066,0.00379
0.3404,0.02116,0.00148,0.00062,0.00326
0.3579,0.02314,0.00164,0.00057,0.00272
0.3762,0.02528,0.00183,0.00051,0.00225
0.3955,0.02773,0.00204,0.00045,0.00188
0.4158,0.03065,0.0023,0.00041,0.00162
0.4371,0.03413,0.0026,0.00037,0.00146
0.4595,0.03825,0.00295,0.00034,0.00135
0.4831,0.04302,0.00336,0.00034,0.00127
0.5078,0.04843,0.00382,0.00035,0.00121
0.5339,0.05447,0.00434,0.00038,0.00114
0.5613,0.06114,0.00493,0.00043,0.00106
0.59,0.06843,0.00561,0.0005,0.00099
0.6203,0.07639,0.00639,0.00058,0.00093
0.6521,0.08504,0.00728,0.00067,0.00088
0.6855,0.09445,0.0083,0.00078,0.00085
0.7207,0.10464,0.00946,0.00089,0.00086
0.7576,0.11567,0.0108,0.00102,0.00088
0.7965,0.12755,0.01233,0.00117,0.00092
0.8373,0.1403,0.01408,0.00134,0.00097
0.8802,0.15392,0.01607,0.00153,0.00102
0.9253,0.16842,0.01835,0.00175,0.00106
0.9728,0.18379,0.02097,0.00201,0.00109
1.0227,0.2,0.02396,0.00232,0.00112
1.0751,0.21703,0.02738,0.00268,0.00115
1.1302,0.23483,0.03129,0.0031,0.00119
1.1882,0.25334,0.03574,0.0036,0.00125
1.2491,0.27249,0.0408,0.0042,0.00135
1.3131,0.29215,0.04652,0.00492,0.00147
1.3805,0.3122,0.05295,0.00578,0.00161
1.4512,0.33251,0.06017,0.00682,0.00177
1.5256,0.35291,0.06824,0.00805,0.00194
1.6039,0.37323,0.07728,0.00951,0.0021
1.6861,0.39329,0.08737,0.01124,0.00225
1.7725,0.41286,0.09865,0.01326,0.00238
1.8634,0.43169,0.11123,0.01563,0.00251
1.959,0.44953,0.12526,0.01839,0.00262
2.0594,0.46609,0.14086,0.02158,0.00272
2.165,0.48109,0.15816,0.02525,0.00282
2.276,0.49429,0.17732,0.02946,0.00292
2.3927,0.50547,0.19848,0.03425,0.00304
2.5154,0.5145,0.22179,0.03967,0.00318
2.6443,0.52127,0.24742,0.04577,0.00335
2.7799,0.52573,0.27547,0.05262,0.00356
2.9224,0.52785,0.30601,0.06029,0.00379
3.0723,0.52761,0.33898,0.06886,0.00405
3.2298,0.52495,0.37421,0.07848,0.00433
3.3954,0.51981,0.41135,0.08928,0.00463
3.5695,0.51214,0.44985,0.10145,0.00495
3.7525,0.50191,0.48899,0.11517,0.00531
3.9449,0.48918,0.52784,0.13057,0.00573
4.1471,0.47407,0.56536,0.14773,0.00621
4.3598,0.45682,0.60038,0.1666,0.00677
4.5833,0.43776,0.63173,0.187,0.00743
4.8183,0.41725,0.65831,0.20861,0.0082
5.0653,0.39568,0.67914,0.23102,0.00908
5.325,0.37344,0.6935,0.25377,0.01008
5.598,0.35088,0.70088,0.27643,0.01122
5.885,0.32829,0.70109,0.29863,0.01253
6.1868,0.30594,0.69422,0.32014,0.014
6.504,0.28404,0.68064,0.34084,0.01566
6.8375,0.26279,0.66093,0.36072,0.01751
7.188,0.24234,0.63587,0.37981,0.01954
7.5566,0.22281,0.60634,0.39819,0.02177
7.944,0.2043,0.57329,0.41588,0.02421
8.3513,0.18683,0.53766,0.43287,0.02689
8.7795,0.17042,0.5004,0.44905,0.02989
9.2296,0.15505,0.46237,0.46426,0.03327
9.7028,0.14066,0.42437,0.4783,0.03715
10.2003,0.12723,0.3871,0.49093,0.04162
10.7233,0.1147,0.35115,0.50191,0.0468
11.273,0.10306,0.31699,0.511,0.05279
11.851,0.09227,0.28498,0.51803,0.05969
12.4586,0.08233,0.25532,0.52283,0.06759
13.0974,0.07322,0.22813,0.52532,0.07656
13.7689,0.06493,0.2034,0.52543,0.08666
14.4749,0.05742,0.18106,0.52313,0.09794
15.217,0.05067,0.16097,0.51845,0.11043
15.9972,0.04462,0.14296,0.51142,0.12415
16.8174,0.03924,0.12686,0.50211,0.13913
17.6797,0.03446,0.11249,0.49061,0.15536
18.5861,0.03023,0.09969,0.47704,0.17286
19.539,0.02648,0.08831,0.46158,0.1916
20.5408,0.02318,0.07822,0.44441,0.21153
21.594,0.02026,0.06931,0.42577,0.23258
22.7011,0.01768,0.06146,0.40593,0.25462
23.865,0.01542,0.05456,0.38517,0.27752
25.0886,0.01345,0.04849,0.36381,0.30112
26.375,0.01173,0.04314,0.34214,0.32527
27.7272,0.01024,0.03839,0.32044,0.34977
29.1488,0.00895,0.03415,0.29896,0.37442
30.6433,0.00783,0.03033,0.27791,0.39898
32.2144,0.00687,0.02687,0.25747,0.42316
33.8661,0.00602,0.02374,0.2378,0.44663
35.6025,0.00529,0.02091,0.219,0.46902
37.4278,0.00465,0.01836,0.20113,0.48997
39.3468,0.00408,0.01611,0.18427,0.50909
41.3642,0.00359,0.01414,0.16842,0.52607
43.485,0.00315,0.01245,0.1536,0.54058
45.7145,0.00276,0.011,0.13981,0.55239
48.0583,0.00242,0.00977,0.12703,0.5613
50.5223,0.00211,0.00871,0.11527,0.56717
53.1126,0.00183,0.00778,0.10448,0.56987
55.8358,0.00157,0.00694,0.09463,0.56936
58.6985,0.00135,0.00618,0.08567,0.56561
61.7081,0.00115,0.00548,0.07752,0.55866
64.8719,0.00098,0.00483,0.07012,0.5486
68.198,0.00084,0.00423,0.06339,0.5356
71.6946,0.00072,0.00368,0.05727,0.51986
75.3704,0.00061,0.00319,0.05168,0.50168
79.2347,0.00052,0.00274,0.04659,0.48137
83.2972,0.00044,0.00234,0.04194,0.45933
87.5679,0.00037,0.00199,0.03769,0.43592
92.0576,0.00031,0.0017,0.0338,0.41154
96.7775,0.00026,0.00145,0.03025,0.38655
101.7394,0.00022,0.00124,0.027,0.36128
106.9557,0.0002,0.00107,0.02405,0.33602
112.4395,0.00018,0.00093,0.02136,0.31107
118.2044,0.00018,0.00081,0.01895,0.28666
124.2648,0.00017,0.00071,0.01678,0.26302
130.636,0.00018,0.00061,0.01484,0.24033
137.3339,0.00018,0.00053,0.0131,0.21873
144.3751,0.00018,0.00045,0.01154,0.19832
151.7774,0.00018,0.00039,0.01012,0.17915
159.5592,0.00017,0.00033,0.00883,0.16125
167.74,0.00016,0.00029,0.00766,0.14461
176.3402,0.00015,0.00025,0.00659,0.12923
185.3813,0.00013,0.00022,0.00564,0.11507
194.886,0.00011,0.00019,0.00479,0.10213
204.878,9e-05,0.00017,0.00406,0.09036
215.3824,6e-05,0.00015,0.00343,0.07974
226.4253,4e-05,0.00013,0.00291,0.07021
238.0343,3e-05,0.00012,0.00247,0.0617
250.2386,2e-05,0.00011,0.00211,0.05414
263.0686,1e-05,0.0001,0.00181,0.04744
276.5564,1e-05,0.0001,0.00156,0.04151
290.7358,0.0,9e-05,0.00136,0.03627
305.6421,0.0,9e-05,0.0012,0.03163
321.3127,0.0,9e-05,0.00106,0.02752
337.7868,0.0,8e-05,0.00094,0.02389
355.1055,0.0,8e-05,0.00084,0.0207
373.3121,0.0,7e-05,0.00075,0.01789
392.4523,0.0,6e-05,0.00068,0.01544
412.5737,0.0,6e-05,0.00062,0.01331
433.7268,0.0,5e-05,0.00057,0.01147
455.9645,0.0,4e-05,0.00053,0.00989
479.3423,0.0,3e-05,0.0005,0.00853
503.9187,0.0,2e-05,0.00046,0.00736
529.7551,0.0,2e-05,0.00043,0.00636
556.9163,0.0,1e-05,0.0004,0.00551
585.47,0.0,1e-05,0.00036,0.00479
"""
import matplotlib.patheffects as pe
ROWS = list(csv.DictReader(CSV.splitlines())); X = np.array([float(r["welfare"]) for r in ROWS]); LINES = [3.7998, 9.2132, 26.861]
GROUPS = [("L", "LOW", RED), ("LM", "LOWER\nMIDDLE", ORANGE), ("UM", "UPPER\nMIDDLE", GREEN), ("H", "HIGH", NAVY)]

def curves(ax, D, lo_x, hi_x):
    """The four group curves; the highest one at each level of welfare is drawn heavier."""
    edges = [lo_x] + LINES + [hi_x]; s = (X >= lo_x) & (X <= hi_x)
    for k, (g, _, c) in enumerate(GROUPS):
        ax.plot(X[s], D[g][s], color=c, lw=2.8, solid_capstyle="round", zorder=3); lo, hi = edges[k], edges[k + 1]; on = (X > lo) & (X < hi)
        xs = np.concatenate([[lo], X[on], [hi]]); ys = np.concatenate([[np.interp(lo, X, D[g])], D[g][on], [np.interp(hi, X, D[g])]])
        ax.plot(xs, ys, color=c, lw=5.5, solid_capstyle="round", zorder=3.2)

def tags(ax, foot, ys, top):
    for z, y in zip(LINES, ys):
        ax.plot([z, z], [foot, top], color=INK, lw=2.6, dashes=(1, 1.6), zorder=4)
        T(ax, z, y, f"${z:.2f}", INK, zorder=5, bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor=INK, lw=1.6))

def strip(ax, lo_x, hi_x, y0, y1):
    edges = [lo_x] + LINES + [hi_x]
    for k, (g, n, c) in enumerate(GROUPS):
        ax.fill_between([edges[k], edges[k + 1]], y0, y1, color=c, lw=0, zorder=2)
        T(ax, np.sqrt(edges[k] * edges[k + 1]), (y0 + y1) / 2, n, "white", 41 * PX, linespacing=0.92, zorder=4)
    for z in LINES: ax.plot([z, z], [y0, y1], color="white", lw=4, zorder=3.5)

def log_axis(ax):
    ax.set_xscale("log"); ax.set_xlim(0.3, 600); t = [0.5, 1, 2, 5, 10, 20, 50, 100, 300]; ax.set_xticks(t); ax.set_xticklabels([f"{v:g}" for v in t]); ax.minorticks_off()
AXT = dict(fontfamily=ARIAL, fontweight="bold", fontsize=46 * PX, color=INK, labelpad=16)

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax); D = {g: np.array([float(r["density_" + g]) for r in ROWS]) for g, _, _ in GROUPS}
    curves(ax, D, 0.3, 600); strip(ax, 0.3, 600, 0.86, 0.96); tags(ax, 0, (0.79,) * 3, 0.86)
    T(ax, 0.3, 0.97, "Most typical living standard at each level of welfare", LABEL, 50 * PX, "left", "bottom", bold=False)
    log_axis(ax); ax.set_ylim(0, 0.98); ax.set_xlabel("Dollars per person per day, 2021 PPP, log scale", **AXT)

compose(plot, "Where the typicality lines come from", "Distribution of daily welfare of the people living in each income group, 2025",
        "Source: World Bank Poverty and Inequality Platform and income classifications.\n"
        "Note: Each curve is scaled to the same area, so the curves compare shapes, not group sizes. The lines fall where the highest curve changes; they move by less than 4 percent for any smoothing bandwidth between 0.05 and 0.4.\n"
        "movingfrontiers.substack.com/world-bank-income-classification-living-standards",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
