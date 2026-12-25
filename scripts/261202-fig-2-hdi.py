# 261202-fig-2-hdi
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
GREEN, ORANGE = "#00897B", "#F9A825"          # upper-middle and lower-middle income
INK, GREY_TXT, LABEL, BAND = "#111111", "#555555", "#333333", "#E6EAF2"
T_TITLE, T_UNIT, T_SOFT = (17, 17, 17), (34, 34, 34), (95, 95, 95)
FD = "/usr/share/fonts/truetype/"
F_REG, F_BOLD = FD + "liberation/LiberationSans-Regular.ttf", FD + "liberation/LiberationSans-Bold.ttf"
F_CAL, F_CALB = FD + "crosextra/Carlito-Regular.ttf", FD + "crosextra/Carlito-Bold.ttf"
for f in (F_REG, F_BOLD, F_CAL, F_CALB):
    fm.fontManager.addfont(f)
ARIAL, CALIBRI = "Liberation Sans", "Carlito"
S_TICK, S_LABEL, S_VALUE, S_HEAD = 42 * PX, 46 * PX, 47 * PX, 54 * PX
plt.rcParams.update({"font.family": ARIAL, "font.size": S_TICK, "axes.unicode_minus": False})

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
    for _ in range(6):
        fig = plt.figure(figsize=(fw_in, fh_in), dpi=DPI)
        plot_fn(fig)
        fig.savefig(tmp, dpi=DPI, facecolor="white", bbox_inches="tight", pad_inches=0.05); plt.close(fig)
        im = Image.open(tmp).convert("RGB"); b = _ink(im)
        iw, ih = b[2] - b[0], b[3] - b[1]
        if abs(iw - cw) <= 2 and 0 <= th - ih <= 8:
            break
        fw_in += (cw - iw) / DPI; fh_in += (th - 3 - ih) / DPI
    b = (b[0], b[1], min(b[2], b[0] + cw), b[3])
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
NAME = "261202-fig-2-hdi"
import io
import matplotlib.patheffects as pe
from matplotlib.colors import to_rgba
# Human Development Index, 2023: UNDP, Human Development Report 2025, statistical annex, table 1.
# Income group held in 2023: World Bank OGHIST. Population in 2023, millions: World Bank WDI.
# Venezuela, unclassified by the World Bank in 2023, is left out, which leaves 192 economies.
RAW = """\
code,economy,income_group,hdi,population_m
ISL,Iceland,H,0.972,0.386
NOR,Norway,H,0.97,5.52
CHE,Switzerland,H,0.97,8.889
DNK,Denmark,H,0.962,5.947
DEU,Germany,H,0.959,83.287
SWE,Sweden,H,0.959,10.537
AUS,Australia,H,0.958,26.66
HKG,"Hong Kong, China (SAR)",H,0.955,7.536
NLD,Netherlands,H,0.955,17.877
BEL,Belgium,H,0.951,11.78
IRL,Ireland,H,0.949,5.312
FIN,Finland,H,0.948,5.584
SGP,Singapore,H,0.946,5.918
GBR,United Kingdom,H,0.946,68.526
ARE,United Arab Emirates,H,0.94,10.484
CAN,Canada,H,0.939,40.049
LIE,Liechtenstein,H,0.938,0.04
NZL,New Zealand,H,0.938,5.2
USA,United States,H,0.938,336.755
KOR,Korea (Republic of),H,0.937,51.713
SVN,Slovenia,H,0.931,2.12
AUT,Austria,H,0.93,9.132
JPN,Japan,H,0.925,124.517
MLT,Malta,H,0.924,0.553
LUX,Luxembourg,H,0.922,0.666
FRA,France,H,0.92,68.372
ISR,Israel,H,0.919,9.849
ESP,Spain,H,0.918,48.353
CZE,Czechia,H,0.915,10.864
ITA,Italy,H,0.915,58.984
SMR,San Marino,H,0.915,0.034
AND,Andorra,H,0.913,0.081
CYP,Cyprus,H,0.913,1.345
GRC,Greece,H,0.908,10.407
POL,Poland,H,0.906,36.687
EST,Estonia,H,0.905,1.37
SAU,Saudi Arabia,H,0.9,33.703
BHR,Bahrain,H,0.899,1.577
LTU,Lithuania,H,0.895,2.872
PRT,Portugal,H,0.89,10.578
HRV,Croatia,H,0.889,3.86
LVA,Latvia,H,0.889,1.884
QAT,Qatar,H,0.886,2.656
SVK,Slovakia,H,0.88,5.427
CHL,Chile,H,0.878,19.659
HUN,Hungary,H,0.87,9.592
URY,Uruguay,H,0.862,3.388
OMN,Oman,H,0.858,5.049
KWT,Kuwait,H,0.852,4.853
ATG,Antigua and Barbuda,H,0.851,0.093
SYC,Seychelles,H,0.848,0.12
BGR,Bulgaria,H,0.845,6.447
ROU,Romania,H,0.845,19.061
KNA,Saint Kitts and Nevis,H,0.84,0.047
PAN,Panama,H,0.839,4.459
BRN,Brunei Darussalam,H,0.837,0.459
RUS,Russian Federation,H,0.832,143.826
BHS,Bahamas,H,0.82,0.399
BRB,Barbados,H,0.811,0.282
TTO,Trinidad and Tobago,H,0.807,1.368
PLW,Palau,H,0.786,0.018
GUY,Guyana,H,0.776,0.826
NRU,Nauru,H,0.703,0.012
UGA,Uganda,L,0.582,48.657
RWA,Rwanda,L,0.578,13.954
TGO,Togo,L,0.571,8.224
SYR,Syrian Arab Republic,L,0.564,23.595
GMB,Gambia,L,0.524,2.698
COD,Congo (Democratic Republic of the),L,0.522,105.79
MWI,Malawi,L,0.517,21.104
GNB,Guinea-Bissau,L,0.514,2.153
SDN,Sudan,L,0.511,50.043
LBR,Liberia,L,0.51,5.493
ERI,Eritrea,L,0.503,3.47
ETH,Ethiopia,L,0.497,128.692
AFG,Afghanistan,L,0.496,41.455
MOZ,Mozambique,L,0.493,33.635
MDG,Madagascar,L,0.487,31.196
YEM,Yemen,L,0.47,39.391
SLE,Sierra Leone,L,0.467,8.461
BFA,Burkina Faso,L,0.459,23.026
BDI,Burundi,L,0.439,13.689
MLI,Mali,L,0.419,23.769
NER,Niger,L,0.419,26.16
TCD,Chad,L,0.416,19.319
CAF,Central African Republic,L,0.414,5.152
SOM,Somalia,L,0.404,18.359
SSD,South Sudan,L,0.388,11.483
LKA,Sri Lanka,LM,0.776,22.037
VNM,Viet Nam,LM,0.766,100.352
EGY,Egypt,LM,0.754,114.536
JOR,Jordan,LM,0.754,11.439
LBN,Lebanon,LM,0.752,5.773
TUN,Tunisia,LM,0.746,12.2
UZB,Uzbekistan,LM,0.74,35.652
BOL,Bolivia (Plurinational State of),LM,0.733,12.244
KGZ,Kyrgyzstan,LM,0.72,7.1
PHL,Philippines,LM,0.72,114.891
MAR,Morocco,LM,0.71,37.713
WSM,Samoa,LM,0.708,0.217
NIC,Nicaragua,LM,0.706,6.824
BTN,Bhutan,LM,0.698,0.786
SWZ,Eswatini (Kingdom of),LM,0.695,1.231
TJK,Tajikistan,LM,0.691,10.39
BGD,Bangladesh,LM,0.685,171.467
IND,India,LM,0.685,1438.07
PSE,"Palestine, State of",LM,0.674,5.166
CPV,Cabo Verde,LM,0.668,0.522
COG,Congo,LM,0.649,6.183
HND,Honduras,LM,0.645,10.645
KIR,Kiribati,LM,0.644,0.133
STP,Sao Tome and Principe,LM,0.637,0.231
TLS,Timor-Leste,LM,0.634,1.384
GHA,Ghana,LM,0.628,33.788
KEN,Kenya,LM,0.628,55.339
NPL,Nepal,LM,0.622,29.695
VUT,Vanuatu,LM,0.621,0.32
LAO,Lao People's Democratic Republic,LM,0.617,7.665
AGO,Angola,LM,0.616,36.75
FSM,Micronesia (Federated States of),LM,0.615,0.113
MMR,Myanmar,LM,0.609,54.134
KHM,Cambodia,LM,0.606,17.424
COM,Comoros,LM,0.603,0.85
ZWE,Zimbabwe,LM,0.598,16.341
ZMB,Zambia,LM,0.595,20.724
CMR,Cameroon,LM,0.588,28.373
SLB,Solomon Islands,LM,0.584,0.8
CIV,Côte d'Ivoire,LM,0.582,31.166
PNG,Papua New Guinea,LM,0.576,10.39
MRT,Mauritania,LM,0.563,5.022
NGA,Nigeria,LM,0.56,227.883
TZA,Tanzania (United Republic of),LM,0.555,66.618
HTI,Haiti,LM,0.554,11.637
LSO,Lesotho,LM,0.55,2.311
PAK,Pakistan,LM,0.544,247.504
SEN,Senegal,LM,0.53,18.078
BEN,Benin,LM,0.515,14.111
DJI,Djibouti,LM,0.513,1.153
GIN,Guinea,LM,0.5,14.405
ARG,Argentina,UM,0.865,45.538
MNE,Montenegro,UM,0.862,0.624
TUR,Türkiye,UM,0.853,85.326
GEO,Georgia,UM,0.844,3.715
KAZ,Kazakhstan,UM,0.837,20.33
CRI,Costa Rica,UM,0.833,5.106
SRB,Serbia,UM,0.833,6.623
BLR,Belarus,UM,0.824,9.178
MYS,Malaysia,UM,0.819,35.126
MKD,North Macedonia,UM,0.815,1.828
ARM,Armenia,UM,0.811,2.964
ALB,Albania,UM,0.81,2.412
MUS,Mauritius,UM,0.806,1.249
BIH,Bosnia and Herzegovina,UM,0.804,3.185
IRN,Iran (Islamic Republic of),UM,0.799,90.609
VCT,Saint Vincent and the Grenadines,UM,0.798,0.101
THA,Thailand,UM,0.798,71.702
CHN,China,UM,0.797,1410.71
PER,Peru,UM,0.794,33.846
GRD,Grenada,UM,0.791,0.117
AZE,Azerbaijan,UM,0.789,10.154
MEX,Mexico,UM,0.789,129.74
COL,Colombia,UM,0.788,52.321
BRA,Brazil,UM,0.786,211.141
MDA,Moldova (Republic of),UM,0.785,2.458
UKR,Ukraine,UM,0.779,37.733
ECU,Ecuador,UM,0.777,17.98
DOM,Dominican Republic,UM,0.776,11.331
TON,Tonga,UM,0.769,0.105
MDV,Maldives,UM,0.766,0.526
TKM,Turkmenistan,UM,0.764,7.364
DZA,Algeria,UM,0.763,46.164
CUB,Cuba,UM,0.762,11.02
DMA,Dominica,UM,0.761,0.067
PRY,Paraguay,UM,0.756,6.844
LCA,Saint Lucia,UM,0.748,0.179
MNG,Mongolia,UM,0.747,3.481
ZAF,South Africa,UM,0.741,63.212
GAB,Gabon,UM,0.733,2.485
MHL,Marshall Islands,UM,0.733,0.039
BWA,Botswana,UM,0.731,2.48
FJI,Fiji,UM,0.731,0.924
IDN,Indonesia,UM,0.728,281.19
SUR,Suriname,UM,0.722,0.629
BLZ,Belize,UM,0.721,0.411
LBY,Libya,UM,0.721,7.306
JAM,Jamaica,UM,0.72,2.84
IRQ,Iraq,UM,0.695,45.074
TUV,Tuvalu,UM,0.689,0.01
SLV,El Salvador,UM,0.678,6.31
GNQ,Equatorial Guinea,UM,0.674,1.848
NAM,Namibia,UM,0.665,2.963
GTM,Guatemala,UM,0.662,18.125
"""

ROWS = list(csv.DictReader(io.StringIO(RAW)))
for r in ROWS:
    r["hdi"] = float(r["hdi"]); r["population_m"] = float(r["population_m"])
FOCUS, FORCE = "MYS", {"SGP", "HKG", "KOR"}
GROUPS = [("H", "High\nincome", NAVY), ("UM", "Upper-middle\nincome", GREEN),
          ("LM", "Lower-middle\nincome", ORANGE), ("L", "Low\nincome", RED)]
S_PER_MILLION, FACE_ALPHA = 3.6, 0.72
LEGEND_POPS, LABEL_POP, LABEL_TAIL, BAR_LW = [1, 10, 100, 1000], 50, 3, 3.0
XLIM, YLIM = (-0.58, 3.58), (0.36, 1.0)
CODE_PX, LEG_PX, LEG_FONT = 34, 300, 40
FOCUS_LW = 1.3                         # Malaysia keeps the colour of its group, at its true size, with a thin black contour
ANGLES = [0, 180, 90, 270, 45, 135, 315, 225]

def col(g, key): return np.array([r[key] for r in g])
def group(code): return sorted([r for r in ROWS if r["income_group"] == code], key=lambda r: -r["hdi"])
WAVG = {c: float(np.average(col(group(c), "hdi"), weights=col(group(c), "population_m"))) for c, _, _ in GROUPS}
MYS = next(r for r in ROWS if r["code"] == FOCUS)

# ---- the figures quoted in the post must follow from the embedded data ----
assert len(ROWS) == 192 and MYS["income_group"] == "UM" and MYS["hdi"] == 0.819
assert [r["code"] for r in group("UM")].index(FOCUS) + 1 == 9 and len(group("UM")) == 53
assert sum(r["hdi"] < MYS["hdi"] for r in group("H")) == 5 and len(group("H")) == 63
assert round(WAVG["UM"], 3) == 0.786 and round(WAVG["H"], 3) == 0.918

def pack(xc, ys, sizes, xin, yin, fixed=None, span=0.495, step=0.005, tighten=(1.25, 0.95, 0.7)):
    """Largest first, each bubble takes the smallest offset from the column centre that clears those
    already placed. Position inside a column carries no information."""
    r = np.sqrt(np.asarray(sizes) / np.pi) / 72.0; out = np.full(len(ys), np.nan); placed = []
    def try_place(i, t):
        for d in np.arange(0, span, step):
            for cand in ((xc,) if d == 0 else (xc + d, xc - d)):
                if all(((cand - px) * xin) ** 2 + ((ys[i] - py) * yin) ** 2 >= (t * (r[i] + pr)) ** 2
                       for px, py, pr in placed):
                    return cand
        return None
    order = list(np.argsort(-np.asarray(sizes)))
    if fixed:
        i, x = fixed; order.remove(i); out[i] = x; placed.append((x, ys[i], r[i] * 2.2))
    left = []
    for i in order:
        c = try_place(i, tighten[0])
        if c is None: left.append(i)
        else: out[i] = c; placed.append((c, ys[i], r[i]))
    for i in left:                                   # crowded rows: accept a little overlap before giving up
        c = try_place(i, tighten[1])
        if c is None: c = try_place(i, tighten[2])
        out[i] = xc if c is None else c; placed.append((out[i], ys[i], r[i]))
    return out

def place_labels(ax, items, xin, yin, boxes):
    """A code sits at its bubble's centre where free, else at the nearest clear ring position."""
    pt = CODE_PX * PX
    for x, y, r, text in items:
        w = 0.60 * pt / 72 * len(text) + 0.04; h = pt / 72 + 0.02
        for gap, a in [(None, None)] + [(g, a) for g in (0.035, 0.14, 0.26) for a in ANGLES]:
            if gap is None: cx, cy = x, y
            else:
                cx = x + np.cos(np.radians(a)) * (r + gap + w / 2) / xin
                cy = y + np.sin(np.radians(a)) * (r + gap + h / 2) / yin
            b = (cx - w / 2 / xin, cx + w / 2 / xin, cy - h / 2 / yin, cy + h / 2 / yin)
            if b[0] < XLIM[0] or b[1] > XLIM[1] or b[2] < YLIM[0] or b[3] > YLIM[1]: continue
            if any(b[0] < q[1] and b[1] > q[0] and b[2] < q[3] and b[3] > q[2] for q in boxes): continue
            boxes.append(b)
            ax.text(cx, cy, text, color=INK, ha="center", va="center", zorder=6, fontfamily=CALIBRI,
                    fontsize=pt, path_effects=[pe.withStroke(linewidth=3, foreground="white")])
            break

def plot(fig):
    w, h = fig.get_size_inches() * DPI
    L, R, T, B = 130 / w, 1 - 4 / w, 1 - 20 / h, (LEG_PX + 190) / h
    ax = fig.add_axes([L, B, R - L, T - B])
    xin = w * (R - L) / DPI / (XLIM[1] - XLIM[0]); yin = h * (T - B) / DPI / (YLIM[1] - YLIM[0])
    ax.plot(XLIM, [MYS["hdi"]] * 2, color=RED, lw=2.2, dashes=(4, 3), zorder=2)
    items, focus = [], None
    for i, (code, name, colr) in enumerate(GROUPS):
        g = group(code); ys = col(g, "hdi"); s = col(g, "population_m") * S_PER_MILLION
        fixed = None
        if code == MYS["income_group"]:
            fixed = ([r["code"] for r in g].index(FOCUS), i + 0.45)
        x = pack(i, ys, s, xin, yin, fixed)
        keep = np.array([r["code"] != FOCUS for r in g])
        ax.scatter(x[keep], ys[keep], s=s[keep], facecolors=to_rgba(colr, FACE_ALPHA), edgecolors="none", zorder=3)
        if fixed:
            j = fixed[0]; focus = (x[j], ys[j], np.sqrt(s[j] / np.pi) / 72.0)
            ax.scatter([x[j]], [ys[j]], s=s[j], facecolors=colr, edgecolors=INK, linewidths=FOCUS_LW, zorder=7)
        ax.plot([i - 0.30, i + 0.30], [WAVG[code]] * 2, color=INK, lw=BAR_LW, solid_capstyle="butt", zorder=5)
        tails = set(range(LABEL_TAIL)) | set(range(len(g) - LABEL_TAIL, len(g)))
        for j, r in enumerate(g):
            if r["code"] != FOCUS and (r["population_m"] > LABEL_POP or j in tails or r["code"] in FORCE):
                items.append((r["population_m"] + (1e4 if r["code"] in FORCE else 0), x[j], ys[j],
                              np.sqrt(s[j] / np.pi) / 72.0, r["code"]))
    fx, fy, fr = focus
    t = ax.text(fx + (fr + 0.10) / xin, fy + 0.012, f"Malaysia {MYS['hdi']:.3f}", color=RED, fontfamily=CALIBRI,
                fontweight="bold", fontsize=50 * PX, ha="left", va="bottom", zorder=8,
                path_effects=[pe.withStroke(linewidth=5, foreground="white")])
    fig.canvas.draw(); bb = t.get_window_extent().transformed(ax.transData.inverted())
    boxes = [(bb.x0, bb.x1, bb.y0, bb.y1)]
    items.sort(key=lambda t: -t[0]); place_labels(ax, [t[1:] for t in items], xin, yin, boxes)
    ax.set_xlim(*XLIM); ax.set_ylim(*YLIM)
    style_axes(ax, yticks=True); ax.spines["bottom"].set_visible(False)
    ax.set_yticks([0.4, 0.6, 0.8, 1.0])
    ax.set_xticks(range(len(GROUPS))); ax.set_xticklabels([n for _, n, _ in GROUPS])
    ax.tick_params(axis="x", length=0, pad=14)
    for tl, (_, _, colr) in zip(ax.get_xticklabels(), GROUPS):
        tl.set_fontfamily(CALIBRI); tl.set_fontweight("bold"); tl.set_fontsize(S_HEAD); tl.set_color("#B8860B" if colr == ORANGE else colr)
        tl.set_linespacing(1.05); tl.set_va("top")
    # legend strip: the circles use the scatter scale of the chart, so they are to size
    LH = LEG_PX / DPI; lg = fig.add_axes([L, 0, R - L, LEG_PX / h]); LW = w * (R - L) / DPI
    lg.set_xlim(0, LW); lg.set_ylim(0, LH); lg.axis("off")
    rmax = np.sqrt(max(LEGEND_POPS) * S_PER_MILLION / np.pi) / 72.0; base = LH - 2 * rmax - 0.02
    lt = lg.text(0, base + rmax, "Population (millions)", ha="left", va="center", color=LABEL,
                 fontfamily=CALIBRI, fontsize=LEG_FONT * PX)
    fig.canvas.draw(); cursor = lt.get_window_extent().x1 / DPI - L * w / DPI + 0.25
    for pop in LEGEND_POPS:
        r = np.sqrt(pop * S_PER_MILLION / np.pi) / 72.0; half = max(r, 0.12); cx = cursor + half
        lg.scatter([cx], [base + r], s=pop * S_PER_MILLION, facecolors="none", edgecolors=GREY_TXT,
                   linewidths=1.6, clip_on=False)
        lg.text(cx, base - 0.07, f"{pop:,}", ha="center", va="top", color=LABEL, fontfamily=CALIBRI, fontsize=LEG_FONT * PX)
        cursor = cx + half + 0.20
    lg.plot([cursor + 0.20, cursor + 0.75], [base + rmax] * 2, color=INK, lw=BAR_LW, solid_capstyle="butt",
            clip_on=False)
    lg.text(cursor + 0.88, base + rmax, "Group average (population-weighted)", ha="left", va="center",
            color=LABEL, fontfamily=CALIBRI, fontsize=LEG_FONT * PX)
    fig.canvas.draw()
    assert max(t.get_window_extent().x1 for t in lg.texts) <= w, "legend runs past the plot width"

compose(plot, "Ahead on the Human Development Index",
        "Index value in 2023, by World Bank income group",
        "Source: UNDP, Human Development Report 2025; World Bank income classification and population data.\n"
        "movingfrontiers.substack.com/seeing-malaysia-differently",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["iso3", "economy", "income group 2023", "HDI 2023", "population 2023 (million)"],
          [[r["code"], r["economy"], r["income_group"], r["hdi"], r["population_m"]] for r in ROWS])
