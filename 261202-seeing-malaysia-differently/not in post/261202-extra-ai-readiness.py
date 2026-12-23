# 261202-extra-ai-readiness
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
NAME = "261202-extra-ai-readiness"
import io
import matplotlib.patheffects as pe
from matplotlib.colors import to_rgba
# AI Preparedness Index (0 to 1): IMF, AI Preparedness Index dataset (Cazzaniga and others, 2024); 164 economies with a score.
# Income group held in 2023: World Bank OGHIST. Population in 2023, millions: World Bank WDI.
RAW = """code,economy,income_group,aipi,population_m
SGP,Singapore,H,0.8006,5.918
DNK,Denmark,H,0.7785,5.947
USA,United States,H,0.7713,336.755
NLD,Netherlands,H,0.7665,17.877
EST,Estonia,H,0.7644,1.37
FIN,Finland,H,0.758,5.584
CHE,Switzerland,H,0.757,8.889
NZL,New Zealand,H,0.7537,5.2
DEU,Germany,H,0.7533,83.287
SWE,Sweden,H,0.7478,10.537
LUX,Luxembourg,H,0.7353,0.666
JPN,Japan,H,0.7332,124.517
GBR,United Kingdom,H,0.7309,68.526
AUS,Australia,H,0.7271,26.66
KOR,Korea,H,0.7266,51.713
ISR,Israel,H,0.7255,9.849
AUT,Austria,H,0.7246,9.132
CAN,Canada,H,0.7132,40.049
NOR,Norway,H,0.7058,5.52
HKG,Hong Kong,H,0.7006,7.536
ISL,Iceland,H,0.7001,0.386
FRA,France,H,0.6975,68.372
IRL,Ireland,H,0.6931,5.312
BEL,Belgium,H,0.6725,11.78
LTU,Lithuania,H,0.6649,2.872
MLT,Malta,H,0.6592,0.553
ESP,Spain,H,0.6483,48.353
CZE,Czechia,H,0.6462,10.864
PRT,Portugal,H,0.646,10.578
SVN,Slovenia,H,0.6339,2.12
CYP,Cyprus,H,0.6324,1.345
LVA,Latvia,H,0.6324,1.884
ARE,United Arab Emirates,H,0.6282,10.484
ITA,Italy,H,0.6207,58.984
POL,Poland,H,0.5969,36.687
SVK,Slovakia,H,0.5916,5.427
CHL,Chile,H,0.5858,19.659
ROU,Romania,H,0.5836,19.061
GRC,Greece,H,0.582,10.407
HRV,Croatia,H,0.5817,3.86
BGR,Bulgaria,H,0.5773,6.447
SAU,Saudi Arabia,H,0.5769,33.703
HUN,Hungary,H,0.563,9.592
RUS,Russian Federation,H,0.5592,143.826
URY,Uruguay,H,0.5486,3.388
QAT,Qatar,H,0.5346,2.656
OMN,Oman,H,0.5328,5.049
SYC,Seychelles,H,0.5307,0.12
BHR,Bahrain,H,0.5153,1.577
BRB,Barbados,H,0.5047,0.282
PAN,Panama,H,0.5013,4.459
BRN,Brunei Darussalam,H,0.4953,0.459
KWT,Kuwait,H,0.4613,4.853
BHS,Bahamas,H,0.4575,0.399
TTO,Trinidad and Tobago,H,0.4356,1.368
GUY,Guyana,H,0.4242,0.826
RWA,Rwanda,L,0.4374,13.954
LBR,Liberia,L,0.3703,5.493
GMB,Gambia,L,0.36,2.698
UGA,Uganda,L,0.3539,48.657
MWI,Malawi,L,0.34,21.104
NER,Niger,L,0.3258,26.16
TGO,Togo,L,0.3157,8.224
BFA,Burkina Faso,L,0.3118,23.026
MDG,Madagascar,L,0.3054,31.196
SYR,Syrian Arab Republic,L,0.2981,23.595
SLE,Sierra Leone,L,0.2978,8.461
MLI,Mali,L,0.2961,23.769
BDI,Burundi,L,0.2946,13.689
GNB,Guinea-Bissau,L,0.2649,2.153
MOZ,Mozambique,L,0.2574,33.635
ETH,Ethiopia,L,0.2536,128.692
YEM,Yemen,L,0.2533,39.391
COD,Congo,L,0.2475,105.79
TCD,Chad,L,0.2336,19.319
SDN,Sudan,L,0.2329,50.043
CAF,Central African Republic,L,0.1844,5.152
PHL,Philippines,LM,0.4985,114.891
IND,India,LM,0.4925,1438.07
JOR,Jordan,LM,0.4828,11.439
VNM,Viet Nam,LM,0.4819,100.352
TUN,Tunisia,LM,0.4654,12.2
KEN,Kenya,LM,0.4452,55.339
BTN,Bhutan,LM,0.4419,0.786
LKA,Sri Lanka,LM,0.4361,22.037
CPV,Cabo Verde,LM,0.4326,0.522
MAR,Morocco,LM,0.4291,37.713
TLS,Timor-Leste,LM,0.4277,1.384
KGZ,Kyrgyzstan,LM,0.4258,7.1
GHA,Ghana,LM,0.4252,33.788
LBN,Lebanon,LM,0.4178,5.773
SEN,Senegal,LM,0.396,18.078
EGY,Egypt,LM,0.3941,114.536
BGD,Bangladesh,LM,0.3841,171.467
BOL,Bolivia,LM,0.3766,12.244
ZMB,Zambia,LM,0.3707,20.724
KHM,Cambodia,LM,0.37,17.424
PAK,Pakistan,LM,0.3686,247.504
TJK,Tajikistan,LM,0.3664,10.39
CIV,Côte d'Ivoire,LM,0.3655,31.166
BEN,Benin,LM,0.3632,14.111
LSO,Lesotho,LM,0.3554,2.311
TZA,Tanzania,LM,0.3524,66.618
NPL,Nepal,LM,0.351,29.695
HND,Honduras,LM,0.3418,10.645
CMR,Cameroon,LM,0.3413,28.373
NGA,Nigeria,LM,0.3363,227.883
NIC,Nicaragua,LM,0.3314,6.824
LAO,Lao People's Democratic Republic,LM,0.3305,7.665
MMR,Myanmar,LM,0.3275,54.134
GIN,Guinea,LM,0.3235,14.405
DJI,Djibouti,LM,0.3189,1.153
SWZ,Eswatini,LM,0.3062,1.231
ZWE,Zimbabwe,LM,0.3048,16.341
PNG,Papua New Guinea,LM,0.2901,10.39
COG,Congo,LM,0.2766,6.183
HTI,Haiti,LM,0.2683,11.637
AGO,Angola,LM,0.2597,36.75
COM,Comoros,LM,0.2542,0.85
MRT,Mauritania,LM,0.2329,5.022
CHN,China,UM,0.6355,1410.71
MYS,Malaysia,UM,0.632,35.126
KAZ,Kazakhstan,UM,0.5524,20.33
CRI,Costa Rica,UM,0.5402,5.106
TUR,Turkey,UM,0.5402,85.326
SRB,Serbia,UM,0.5375,6.623
THA,Thailand,UM,0.5357,71.702
MEX,Mexico,UM,0.532,129.74
GEO,Georgia,UM,0.5299,3.715
ALB,Albania,UM,0.5268,2.412
MUS,Mauritius,UM,0.5251,1.249
IDN,Indonesia,UM,0.5163,281.19
UKR,Ukraine,UM,0.5125,37.733
MNE,Montenegro,UM,0.5037,0.624
BRA,Brazil,UM,0.5013,211.141
ZAF,South Africa,UM,0.4968,63.212
ARM,Armenia,UM,0.4929,2.964
PER,Peru,UM,0.4911,33.846
COL,Colombia,UM,0.4895,52.321
MNG,Mongolia,UM,0.4844,3.481
MKD,Republic of North Macedonia,UM,0.482,1.828
MDA,Moldova,UM,0.4806,2.458
ARG,Argentina,UM,0.4738,45.538
AZE,Azerbaijan,UM,0.4709,10.154
BLR,Belarus,UM,0.4708,9.178
DOM,Dominican Republic,UM,0.4688,11.331
FJI,Fiji,UM,0.4488,0.924
ECU,Ecuador,UM,0.4421,17.98
JAM,Jamaica,UM,0.4338,2.84
BIH,Bosnia and Herzegovina,UM,0.4279,3.185
BLZ,Belize,UM,0.4226,0.411
NAM,Namibia,UM,0.4196,2.963
SUR,Suriname,UM,0.4179,0.629
BWA,Botswana,UM,0.4128,2.48
PRY,Paraguay,UM,0.4098,6.844
GTM,Guatemala,UM,0.3901,18.125
SLV,El Salvador,UM,0.3897,6.31
IRN,Iran,UM,0.3783,90.609
LCA,Saint Lucia,UM,0.3742,0.179
DZA,Algeria,UM,0.3704,46.164
VCT,Saint Vincent and the Grenadines,UM,0.3419,0.101
GAB,Gabon,UM,0.3225,2.485
IRQ,Iraq,UM,0.2698,45.074
LBY,Libya,UM,0.245,7.306
"""
ROWS = list(csv.DictReader(io.StringIO(RAW)))
for r in ROWS:
    r["aipi"] = float(r["aipi"]); r["population_m"] = float(r["population_m"])
FOCUS, FORCE = "MYS", {"SGP", "KOR", "VNM", "THA"}
GROUPS = [("H", "High\nincome", NAVY), ("UM", "Upper-middle\nincome", SKY),
          ("LM", "Lower-middle\nincome", GOLD), ("L", "Low\nincome", RED)]
S_PER_MILLION, FACE_ALPHA = 3.6, 0.72
LEGEND_POPS, LABEL_POP, LABEL_TAIL, BAR_LW = [1, 10, 100, 1000], 50, 3, 3.0
XLIM, YLIM = (-0.58, 3.58), (0.14, 0.86)
CODE_PX, LEG_PX, LEG_FONT = 34, 300, 40
ANGLES = [0, 180, 90, 270, 45, 135, 315, 225]

def col(g, key): return np.array([r[key] for r in g])
def group(code): return sorted([r for r in ROWS if r["income_group"] == code], key=lambda r: -r["aipi"])
WAVG = {c: float(np.average(col(group(c), "aipi"), weights=col(group(c), "population_m"))) for c, _, _ in GROUPS}
MYS = next(r for r in ROWS if r["code"] == FOCUS)

# ---- the figures quoted in the post must follow from the embedded data ----
assert len(ROWS) == 164 and MYS["income_group"] == "UM" and MYS["aipi"] == 0.632
assert [r["code"] for r in group("UM")].index(FOCUS) + 1 == 2 and len(group("UM")) == 44      # second only to China
assert sum(r["aipi"] < MYS["aipi"] for r in group("H")) == 24 and len(group("H")) == 56
assert round(WAVG["UM"], 2) == 0.56 and round(WAVG["H"], 2) == 0.69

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
    ax.plot(XLIM, [MYS["aipi"]] * 2, color=RED, lw=2.2, dashes=(4, 3), zorder=2)
    items, focus = [], None
    for i, (code, name, colr) in enumerate(GROUPS):
        g = group(code); ys = col(g, "aipi"); s = col(g, "population_m") * S_PER_MILLION
        fixed = None
        if code == MYS["income_group"]:
            fixed = ([r["code"] for r in g].index(FOCUS), i + 0.45)
        x = pack(i, ys, s, xin, yin, fixed)
        keep = np.array([r["code"] != FOCUS for r in g])
        ax.scatter(x[keep], ys[keep], s=s[keep], facecolors=to_rgba(colr, FACE_ALPHA), edgecolors="none", zorder=3)
        if fixed:
            j = fixed[0]; focus = (x[j], ys[j], np.sqrt(s[j] / np.pi) / 72.0)
            ax.scatter([x[j]], [ys[j]], s=s[j] * 1.6, facecolors=RED, edgecolors=INK, linewidths=2.4, zorder=7)
        ax.plot([i - 0.30, i + 0.30], [WAVG[code]] * 2, color=INK, lw=BAR_LW, solid_capstyle="butt", zorder=5)
        tails = set(range(LABEL_TAIL)) | set(range(len(g) - LABEL_TAIL, len(g)))
        for j, r in enumerate(g):
            if r["code"] != FOCUS and (r["population_m"] > LABEL_POP or j in tails or r["code"] in FORCE):
                items.append((r["population_m"] + (1e4 if r["code"] in FORCE else 0), x[j], ys[j],
                              np.sqrt(s[j] / np.pi) / 72.0, r["code"]))
    fx, fy, fr = focus
    t = ax.text(fx + (fr + 0.10) / xin, fy + 0.012, f"Malaysia {MYS['aipi']:.2f}", color=RED, fontfamily=CALIBRI,
                fontweight="bold", fontsize=50 * PX, ha="left", va="bottom", zorder=8,
                path_effects=[pe.withStroke(linewidth=5, foreground="white")])
    fig.canvas.draw(); bb = t.get_window_extent().transformed(ax.transData.inverted())
    boxes = [(bb.x0, bb.x1, bb.y0, bb.y1)]
    items.sort(key=lambda t: -t[0]); place_labels(ax, [t[1:] for t in items], xin, yin, boxes)
    ax.set_xlim(*XLIM); ax.set_ylim(*YLIM)
    style_axes(ax, yticks=True); ax.spines["bottom"].set_visible(False)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8])
    ax.set_xticks(range(len(GROUPS))); ax.set_xticklabels([n for _, n, _ in GROUPS])
    ax.tick_params(axis="x", length=0, pad=14)
    for tl, (_, _, colr) in zip(ax.get_xticklabels(), GROUPS):
        tl.set_fontfamily(CALIBRI); tl.set_fontweight("bold"); tl.set_fontsize(S_HEAD); tl.set_color(colr)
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

compose(plot, "AI-ready beyond its income group",
        "IMF AI Preparedness Index (0 to 1), by World Bank income group",
        "Source: IMF, AI Preparedness Index; World Bank income classification and population data.\n"
        "Read more: movingfrontiers.substack.com/seeing-malaysia-differently",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["iso3", "economy", "income group 2023", "AI Preparedness Index", "population 2023 (million)"],
          [[r["code"], r["economy"], r["income_group"], r["aipi"], r["population_m"]] for r in ROWS])
