# Figure 14: How the thresholds would be translated into daily welfare, 2025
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

W, H, M, DPI = 2160, 2407, 150, 200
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
NAME = "260914-fig-14-translation"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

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
code,group,gni_2025,pop_m,rho_mean
AGO,LM,2860.0,39.0,0.7263
ALB,UM,12060.0,2.4,0.544
ARG,UM,14650.0,45.9,0.6685
ARM,UM,9020.0,3.1,0.4105
AUS,H,64120.0,27.6,0.4404
AUT,H,60360.0,9.2,0.4873
AZE,UM,7360.0,10.2,0.997
BDI,L,240.0,14.4,4.07
BEL,H,59500.0,11.9,0.4332
BEN,LM,1600.0,14.8,1.318
BFA,L,980.0,24.1,1.7192
BGD,LM,2840.0,175.7,1.0315
BGR,H,17780.0,6.4,0.8988
BIH,UM,9940.0,3.1,0.7692
BLR,UM,9160.0,9.1,1.006
BLZ,UM,7530.0,0.4,1.0395
BOL,LM,4420.0,12.6,1.8116
BRA,UM,10550.0,212.8,0.9366
BRB,H,27080.0,0.3,0.2614
BTN,LM,4310.0,0.8,1.7422
BWA,UM,7390.0,2.6,0.5858
CAF,L,560.0,5.5,1.7673
CAN,H,56420.0,41.7,0.4764
CHE,H,110330.0,9.1,0.2915
CHL,H,16960.0,19.9,0.7754
CHN,UM,14230.0,1406.6,0.508
CIV,LM,2780.0,32.7,0.8657
CMR,LM,1860.0,29.9,1.3733
COD,L,720.0,112.8,1.1225
COG,LM,2280.0,6.5,0.7219
COL,UM,7900.0,53.4,0.9262
COM,LM,1950.0,0.9,1.4724
CPV,UM,5590.0,0.5,0.7237
CRI,H,17930.0,5.2,0.6936
CYP,H,36110.0,1.4,0.67
CZE,H,32960.0,10.9,0.4965
DEU,H,60200.0,83.5,0.4483
DJI,LM,3960.0,1.2,0.7046
DNK,H,77190.0,6.0,0.3562
DOM,UM,10620.0,11.5,0.7971
DZA,UM,5850.0,47.4,0.7381
ECU,UM,6890.0,18.3,1.0049
EGY,LM,3260.0,118.4,1.0439
ESP,H,37120.0,49.4,0.561
EST,H,32310.0,1.4,0.4953
ETH,L,1110.0,135.5,1.5543
FIN,H,55250.0,5.6,0.4255
FJI,UM,6230.0,0.9,0.5366
FRA,H,48630.0,68.7,0.5075
FSM,UM,4760.0,0.1,0.4896
GAB,UM,8090.0,2.6,0.5886
GBR,H,54550.0,69.5,0.4435
GEO,UM,8990.0,3.9,0.4569
GHA,LM,2630.0,35.1,0.8079
GIN,LM,1730.0,15.1,1.5662
GMB,L,930.0,2.8,2.8006
GNB,L,1090.0,2.2,1.536
GNQ,UM,5890.0,1.9,0.5524
GRC,H,25360.0,10.4,0.5139
GRD,UM,11660.0,0.1,0.694
GTM,UM,6360.0,18.7,0.7638
GUY,H,28470.0,0.8,1.3371
HND,LM,3270.0,11.0,1.3142
HRV,H,25360.0,3.9,0.6496
HTI,LM,2010.0,11.9,0.7383
HUN,H,23850.0,9.5,0.4683
IDN,UM,5120.0,285.7,0.6139
IND,LM,2760.0,1463.9,0.932
IRL,H,87360.0,5.5,0.2689
IRN,UM,4650.0,92.4,1.0107
IRQ,UM,5690.0,47.0,0.7987
ISL,H,89220.0,0.4,0.2892
ISR,H,56180.0,10.1,0.2825
ITA,H,42080.0,58.9,0.5054
JAM,UM,7790.0,2.8,0.9536
JOR,UM,5260.0,11.5,1.1073
JPN,H,38340.0,123.4,0.4941
KAZ,UM,13740.0,20.8,0.4552
KEN,LM,2200.0,57.5,0.7727
KGZ,LM,2800.0,7.3,1.0893
KIR,LM,3930.0,0.1,0.8652
KOR,H,37880.0,51.7,0.6713
LAO,LM,2150.0,7.9,1.3564
LBR,L,830.0,5.7,2.1633
LCA,UM,13410.0,0.2,1.0331
LKA,UM,4670.0,21.8,0.8146
LSO,LM,1280.0,2.4,1.3694
LTU,H,30500.0,2.9,0.584
LUX,H,95720.0,0.7,0.3963
LVA,H,24980.0,1.8,0.5967
MAR,LM,4360.0,38.4,1.1012
MDA,UM,8050.0,2.4,0.6614
MDG,L,560.0,32.7,1.9623
MDV,UM,12950.0,0.5,0.6219
MEX,UM,13730.0,131.9,0.531
MHL,UM,9710.0,0.0,0.5477
MKD,UM,9490.0,1.8,0.8118
MLI,L,1120.0,25.2,1.6202
MLT,H,41440.0,0.6,0.6029
MMR,LM,1320.0,54.9,1.6246
MNE,UM,14150.0,0.6,0.7378
MNG,UM,6210.0,3.6,0.9935
MOZ,L,570.0,35.6,1.535
MRT,LM,2210.0,5.3,1.2656
MUS,UM,14040.0,1.2,0.4817
MWI,L,600.0,22.2,1.5402
MYS,UM,12380.0,36.0,1.3639
NAM,LM,4340.0,3.1,1.0895
NER,L,750.0,27.9,1.7739
NGA,LM,1360.0,237.5,1.147
NIC,LM,2850.0,7.0,1.9183
NLD,H,68530.0,18.1,0.4272
NOR,H,97310.0,5.6,0.3302
NPL,LM,1570.0,29.6,2.3501
NRU,H,20690.0,0.0,0.1587
PAK,LM,1500.0,255.2,1.3246
PAN,H,19140.0,4.6,0.562
PER,UM,8430.0,34.6,0.6116
PHL,UM,4850.0,116.8,0.5815
PNG,LM,2890.0,10.8,0.5693
POL,H,25520.0,36.4,0.6724
PRT,H,29930.0,10.8,0.5117
PRY,UM,6750.0,7.0,1.186
PSE,LM,3250.0,5.4,1.3727
QAT,H,74330.0,3.0,0.4281
ROU,H,20190.0,19.0,0.6339
RUS,H,15960.0,143.5,1.0024
RWA,L,1150.0,14.6,1.6209
SDN,L,900.0,51.7,1.7258
SEN,LM,1780.0,18.9,1.4201
SLB,LM,2020.0,0.8,0.7206
SLE,L,830.0,8.8,2.1333
SLV,UM,5410.0,6.4,1.0924
SRB,UM,13480.0,6.5,0.7115
STP,LM,3800.0,0.2,0.782
SUR,UM,6140.0,0.6,1.138
SVK,H,26410.0,5.4,0.3624
SVN,H,35520.0,2.1,0.5743
SWE,H,63010.0,10.6,0.3653
SWZ,LM,3730.0,1.3,0.6893
SYC,H,19200.0,0.1,0.4715
TCD,L,970.0,21.0,1.7097
TGO,LM,1350.0,8.6,1.4775
THA,UM,7690.0,71.6,0.9397
TJK,LM,2080.0,10.8,1.7419
TKM,UM,6340.0,7.6,0.8684
TLS,LM,1510.0,1.4,0.8701
TON,UM,6840.0,0.1,0.7466
TTO,H,18550.0,1.4,0.7541
TUN,LM,4300.0,12.3,1.3829
TUR,UM,16300.0,85.9,0.9449
TUV,UM,9780.0,0.0,0.523
TZA,LM,1270.0,70.5,1.308
UGA,L,1120.0,51.4,1.2891
UKR,UM,5510.0,39.0,1.0505
URY,H,24020.0,3.4,0.5491
USA,H,88810.0,341.8,0.3965
UZB,LM,3670.0,37.1,1.9302
VEN,LM,3860.0,28.5,2.1328
VNM,UM,4970.0,101.6,1.3582
VUT,LM,4410.0,0.3,0.4623
WSM,UM,5640.0,0.2,0.8555
XKX,UM,7760.0,1.6,0.7324
ZAF,UM,6270.0,64.7,0.7104
ZMB,LM,1200.0,21.9,0.909
ZWE,LM,2660.0,17.0,0.7512
"""
from matplotlib.colors import to_rgba
ROWS = list(csv.DictReader(CSV.splitlines())); COL = {"L": RED, "LM": ORANGE, "UM": GREEN, "H": NAVY}
G = np.array([float(r["gni_2025"]) for r in ROWS]); R = np.array([float(r["rho_mean"]) for r in ROWS]); P = np.array([float(r["pop_m"]) for r in ROWS])
#        threshold, median ratio, translated line, colour, type colour, height of the label
CUT = [(1175, 1.472, 4.74, RED, RED, 2.55), (4635, 0.867, 11.01, ORANGE, "#B8860B", 2.25), (14375, 0.665, 26.19, GREEN, "#00695C", 1.95)]

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True); ax.set_xscale("log"); ax.set_xlim(400, 150000); ax.set_ylim(0, 2.75)
    for t, r, z, c, tc, y in CUT:
        ax.fill_between([t / 2, t * 2], 0, 2.75, color=c, alpha=0.08, lw=0, zorder=0); ax.plot([t, t], [0, 2.75], color=c, lw=3, zorder=2)
        for e in (t / 2, t * 2): ax.plot([e, e], [0, 2.75], color=c, lw=1.6, dashes=(1, 2), zorder=1)
        ax.plot(t, r, "D", ms=17, mfc=c, mec=INK, mew=2.2, zorder=6)
        T(ax, t, y, f"Median ratio {r:.2f}\nline ${z:.2f} a day", tc, 44 * PX, zorder=7, linespacing=1.05, bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor=c, lw=1.6))
    for i in np.argsort(-P): ax.scatter(G[i], R[i], s=max(P[i], 1) * 3.6, facecolors=to_rgba(COL[ROWS[i]["group"]], 0.6), edgecolors="none", zorder=3)
    t = [500, 1000, 2000, 5000, 10000, 20000, 50000, 100000]; ax.set_xticks(t); ax.set_xticklabels([f"{v:,}" for v in t]); ax.minorticks_off(); ax.set_yticks([0, 0.5, 1, 1.5, 2, 2.5])
    ax.set_xlabel("GNI per capita in 2025, US dollars (Atlas method), log scale", fontfamily=ARIAL, fontweight="bold", fontsize=46 * PX, color=INK, labelpad=16)
    key(ax, [("Low income", RED, "o"), ("Lower-middle", ORANGE, "o"), ("Upper-middle", GREEN, "o"), ("High income", NAVY, "o")], y=1.03)

compose(plot, "How the thresholds would be translated into daily welfare", "Survey welfare as a ratio of GNI per capita, 166 economies, 2025",
        "Source: World Bank Poverty and Inequality Platform and income classifications.\n"
        "Note: The ratio is mean daily welfare times 365 over GNI per capita. Shaded bands hold the economies within a factor of two of each threshold ($1,175, $4,635 and $14,375); diamonds mark their median ratio. Threshold times ratio over 365 gives the line.\n"
        "movingfrontiers.substack.com/world-bank-income-classification-living-standards",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
