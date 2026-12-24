# Figure 16: The world distribution of daily welfare with one kind of inequality removed, 2025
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

W, H, M, DPI = 2160, 2330, 150, 200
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
NAME = "260914-fig-16-what-if"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
welfare,actual,between_only,within_only
0.308,0.00302,0.0,0.00039
0.3238,0.00318,0.0,0.00039
0.3404,0.00331,0.0,0.00038
0.3579,0.00344,0.0,0.00037
0.3762,0.0036,0.0,0.00036
0.3955,0.00382,0.0,0.00035
0.4158,0.00412,0.0,0.00035
0.4371,0.00451,0.0,0.00036
0.4595,0.005,0.0,0.00037
0.4831,0.00557,0.0,0.0004
0.5078,0.00624,0.0,0.00043
0.5339,0.00699,0.0,0.00046
0.5613,0.00783,0.0,0.00051
0.59,0.00877,0.0,0.00055
0.6203,0.00981,0.0,0.0006
0.6521,0.01096,0.0,0.00065
0.6855,0.01224,0.0,0.0007
0.7207,0.01366,0.0,0.00076
0.7576,0.01522,0.0,0.00082
0.7965,0.01695,0.0,0.00088
0.8373,0.01883,0.0,0.00095
0.8802,0.0209,1e-05,0.00103
0.9253,0.02317,2e-05,0.00112
0.9728,0.02565,4e-05,0.00123
1.0227,0.02835,9e-05,0.00135
1.0751,0.03131,0.00019,0.00149
1.1302,0.03454,0.00039,0.00165
1.1882,0.03807,0.00073,0.00183
1.2491,0.04192,0.00133,0.00204
1.3131,0.0461,0.00232,0.00227
1.3805,0.05063,0.00387,0.00253
1.4512,0.05553,0.00619,0.00283
1.5256,0.06083,0.00947,0.00318
1.6039,0.06655,0.01386,0.00358
1.6861,0.07272,0.01941,0.00403
1.7725,0.07938,0.02601,0.00456
1.8634,0.08656,0.03336,0.00516
1.959,0.09432,0.04097,0.00585
2.0594,0.10267,0.04827,0.00665
2.165,0.11168,0.05471,0.00756
2.276,0.12138,0.05989,0.00861
2.3927,0.13184,0.06373,0.00981
2.5154,0.1431,0.06654,0.01118
2.6443,0.15525,0.06906,0.01273
2.7799,0.16834,0.07238,0.01447
2.9224,0.18241,0.07789,0.01645
3.0723,0.19748,0.08698,0.01869
3.2298,0.21352,0.10085,0.02127
3.3954,0.23047,0.12014,0.02425
3.5695,0.24819,0.14472,0.02777
3.7525,0.26648,0.17354,0.03196
3.9449,0.28508,0.20482,0.03699
4.1471,0.30365,0.23649,0.04305
4.3598,0.32177,0.26681,0.05031
4.5833,0.339,0.29505,0.05894
4.8183,0.35485,0.32185,0.06907
5.0653,0.36887,0.3491,0.08079
5.325,0.38064,0.37923,0.09416
5.598,0.38987,0.414,0.10917
5.885,0.39638,0.45336,0.12582
6.1868,0.40015,0.49464,0.14407
6.504,0.40127,0.53269,0.1639
6.8375,0.39999,0.56102,0.18532
7.188,0.39659,0.57354,0.20835
7.5566,0.39144,0.56636,0.23304
7.944,0.3849,0.53902,0.25943
8.3513,0.37732,0.49463,0.28755
8.7795,0.36899,0.43901,0.31735
9.2296,0.3602,0.37917,0.34874
9.7028,0.35115,0.32176,0.38149
10.2003,0.34203,0.27195,0.41526
10.7233,0.33297,0.23291,0.44958
11.273,0.32407,0.20605,0.48386
11.851,0.3154,0.19167,0.51738
12.4586,0.30699,0.18969,0.54938
13.0974,0.29887,0.20018,0.57903
13.7689,0.291,0.22335,0.60553
14.4749,0.28337,0.259,0.62814
15.217,0.27593,0.30553,0.6462
15.9972,0.26864,0.35915,0.65918
16.8174,0.26146,0.41358,0.66672
17.6797,0.25435,0.46082,0.6686
18.5861,0.2473,0.49282,0.66481
19.539,0.24031,0.50355,0.6555
20.5408,0.23339,0.49073,0.64099
21.594,0.22656,0.45643,0.62174
22.7011,0.21988,0.40641,0.59833
23.865,0.21337,0.34836,0.57142
25.0886,0.20708,0.28987,0.54171
26.375,0.20104,0.23684,0.50992
27.7272,0.1953,0.19281,0.47674
29.1488,0.18986,0.15908,0.44284
30.6433,0.18474,0.13539,0.40882
32.2144,0.17993,0.12069,0.37523
33.8661,0.17541,0.11357,0.34254
35.6025,0.17114,0.11254,0.31112
37.4278,0.16709,0.11606,0.28129
39.3468,0.16321,0.12256,0.25327
41.3642,0.15945,0.13052,0.22723
43.485,0.15576,0.13868,0.20322
45.7145,0.15207,0.14617,0.18126
48.0583,0.14835,0.15256,0.1613
50.5223,0.14454,0.15776,0.14325
53.1126,0.14061,0.16188,0.12698
55.8358,0.1365,0.16504,0.11236
58.6985,0.1322,0.16726,0.09925
61.7081,0.12767,0.16848,0.08751
64.8719,0.12291,0.1686,0.07703
68.198,0.11792,0.16762,0.0677
71.6946,0.11269,0.16561,0.05941
75.3704,0.10727,0.16267,0.05208
79.2347,0.10168,0.15879,0.04561
83.2972,0.09598,0.15375,0.03992
87.5679,0.09021,0.14706,0.03494
92.0576,0.08443,0.13815,0.03056
96.7775,0.07868,0.12659,0.02673
101.7394,0.07302,0.1124,0.02337
106.9557,0.06748,0.0961,0.02041
112.4395,0.06212,0.07875,0.01781
118.2044,0.05695,0.06164,0.01553
124.2648,0.05201,0.04602,0.01354
130.636,0.04733,0.03279,0.01181
137.3339,0.04292,0.02237,0.01031
144.3751,0.03878,0.01472,0.00903
151.7774,0.03491,0.00945,0.00791
159.5592,0.03131,0.00602,0.00693
167.74,0.02798,0.00388,0.00605
176.3402,0.02491,0.00255,0.00525
185.3813,0.02209,0.00172,0.00451
194.886,0.01952,0.00118,0.00384
204.878,0.01721,0.0008,0.00324
215.3824,0.01513,0.00053,0.00271
226.4253,0.01327,0.00034,0.00227
238.0343,0.01163,0.00021,0.00191
250.2386,0.01019,0.00012,0.00163
263.0686,0.00891,7e-05,0.00142
276.5564,0.0078,3e-05,0.00125
290.7358,0.00681,2e-05,0.00112
305.6421,0.00595,1e-05,0.00101
321.3127,0.00518,0.0,0.0009
337.7868,0.00451,0.0,0.00079
355.1055,0.00392,0.0,0.00069
373.3121,0.0034,0.0,0.00059
392.4523,0.00295,0.0,0.00051
412.5737,0.00255,0.0,0.00044
433.7268,0.00221,0.0,0.00038
455.9645,0.00192,0.0,0.00034
479.3423,0.00167,0.0,0.00031
503.9187,0.00145,0.0,0.00028
529.7551,0.00127,0.0,0.00025
556.9163,0.00111,0.0,0.00023
585.47,0.00097,0.0,0.0002
"""
ROWS = list(csv.DictReader(CSV.splitlines())); X = np.array([float(r["welfare"]) for r in ROWS]); MEAN = 21.9      # dollars per person per day
SER = [("actual", "Actual: 74%\nbelow the mean", NAVY, NAVY), ("between_only", "Everyone at their country's\nmean: 77% below", RED, RED), ("within_only", "Every country at the\nworld mean: 65% below", GOLD, "#8A6612")]
AT = {"actual": (2.4, 0.33, "right"), "between_only": (4.6, 0.56, "right"), "within_only": (45, 0.52, "left")}

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax); ax.set_xscale("log")
    ax.plot([MEAN] * 2, [0, 0.77], color=INK, lw=2.6, dashes=(1, 1.6), zorder=2); T(ax, MEAN * 1.08, 0.77, f"World mean ${MEAN:.0f}", INK, S_HEAD, "left", "top")
    for c, lab, col, tc in SER:
        ax.plot(X, [float(r[c]) for r in ROWS], color=col, lw=6 if c == "actual" else 4.5, solid_capstyle="round", zorder=3); x, y, ha = AT[c]; T(ax, x, y, lab, tc, ha=ha, linespacing=1.05)
    ax.set_xlim(0.3, 600); ax.set_ylim(0, 0.78); t = [0.5, 1, 2, 5, 10, 20, 50, 100, 300]; ax.set_xticks(t); ax.set_xticklabels([f"{v:g}" for v in t]); ax.minorticks_off()
    ax.set_xlabel("Dollars per person per day, 2021 PPP, log scale", fontfamily=ARIAL, fontweight="bold", fontsize=46 * PX, color=INK, labelpad=16)

compose(plot, "What the world distribution would look like with one kind of inequality removed", "Distribution of daily welfare across the world population, 2025",
        "Source: World Bank Poverty and Inequality Platform and income classifications.\n"
        "Note: All three curves have the same mean. Red places each person at their country's mean welfare. Gold scales each country's distribution so that its mean equals the world mean, which keeps its shape.\n"
        "Read more: movingfrontiers.substack.com/world-bank-income-classification-living-standards",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
