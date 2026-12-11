# Chart 4: Changes in the HDI and the SPI, 2011 to 2025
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
NAME = "chart-4-hdi-and-spi-changes"
# iso3, country, HDI 2011, HDI 2025 (UNDP, Human Development Report 2026),
# SPI 2011, SPI 2025 (Social Progress Imperative, 2026 Global Social Progress Index).
# The 169 countries covered by both indices.
DATA = """AFG;Afghanistan;0.475;0.502;36.64;33.43
ALB;Albania;0.779;0.864;64.94;72.47
DZA;Algeria;0.723;0.775;60.12;67.62
AGO;Angola;0.558;0.624;38.24;45.26
ARG;Argentina;0.838;0.861;72.63;75.93
ARM;Armenia;0.759;0.811;62.78;72.74
AUS;Australia;0.934;0.961;86.96;87.52
AUT;Austria;0.914;0.926;85.43;87.77
AZE;Azerbaijan;0.747;0.798;56.55;62.40
BHR;Bahrain;0.834;0.911;64.81;69.94
BGD;Bangladesh;0.567;0.681;45.51;52.98
BRB;Barbados;0.802;0.794;74.06;76.06
BLR;Belarus;0.812;0.836;65.21;69.42
BEL;Belgium;0.922;0.956;85.32;87.97
BEN;Benin;0.482;0.516;46.78;50.64
BTN;Bhutan;0.604;0.71;56.93;66.11
BOL;Bolivia;0.704;0.742;57.68;63.24
BIH;Bosnia and Herzegovina;0.732;0.822;62.82;69.56
BWA;Botswana;0.659;0.733;56.40;62.96
BRA;Brazil;0.754;0.798;68.01;72.74
BGR;Bulgaria;0.803;0.848;70.36;75.38
BFA;Burkina Faso;0.385;0.464;42.53;45.56
BDI;Burundi;0.418;0.443;36.85;39.43
CPV;Cabo Verde;0.654;0.703;61.40;65.79
KHM;Cambodia;0.55;0.629;48.10;56.34
CMR;Cameroon;0.527;0.595;41.16;46.44
CAN;Canada;0.922;0.938;85.86;85.11
CAF;Central African Republic;0.374;0.432;29.61;28.78
TCD;Chad;0.396;0.435;26.06;29.60
CHL;Chile;0.821;0.897;75.62;79.50
CHN;China;0.717;0.813;59.94;68.82
COL;Colombia;0.747;0.798;65.80;69.93
COM;Comoros;0.542;0.621;47.83;49.94
COG;Congo Republic of;0.629;0.655;38.50;42.63
COD;Congo Democratic Republic of;0.451;0.534;34.63;39.44
CRI;Costa Rica;0.78;0.838;73.77;78.85
HRV;Croatia;0.836;0.893;74.22;79.32
CUB;Cuba;0.781;0.761;66.03;68.86
CYP;Cyprus;0.871;0.935;76.82;81.89
CZE;Czechia;0.883;0.91;80.89;85.05
CIV;Côte d'Ivoire;0.46;0.59;42.97;51.44
DNK;Denmark;0.933;0.964;88.69;91.16
DJI;Djibouti;0.432;0.521;43.41;50.74
DOM;Dominican Republic;0.721;0.789;62.30;67.40
ECU;Ecuador;0.742;0.784;64.63;67.30
EGY;Egypt;0.672;0.741;52.65;56.49
SLV;El Salvador;0.664;0.681;59.22;61.63
GNQ;Equatorial Guinea;0.635;0.668;38.18;43.22
ERI;Eritrea;0.473;0.51;36.57;39.12
EST;Estonia;0.879;0.904;79.03;86.12
SWZ;Eswatini;0.549;0.686;39.95;49.59
ETH;Ethiopia;0.417;0.533;39.97;44.35
FJI;Fiji;0.708;0.764;57.38;69.21
FIN;Finland;0.923;0.95;88.42;90.83
FRA;France;0.891;0.924;83.95;85.07
GAB;Gabon;0.676;0.746;49.64;56.00
GMB;Gambia The;0.462;0.543;41.44;51.43
GEO;Georgia;0.782;0.854;61.91;71.54
DEU;Germany;0.943;0.963;86.05;87.79
GHA;Ghana;0.568;0.64;52.81;59.35
GRC;Greece;0.874;0.917;76.21;80.04
GTM;Guatemala;0.627;0.666;53.75;58.98
GIN;Guinea;0.433;0.513;34.51;40.94
GNB;Guinea-Bissau;0.459;0.526;38.90;46.35
GUY;Guyana;0.65;0.778;57.07;64.22
HTI;Haiti;0.532;0.554;37.69;38.40
HND;Honduras;0.6;0.632;54.88;60.35
HUN;Hungary;0.84;0.878;75.82;77.16
ISL;Iceland;0.942;0.975;88.37;89.55
IND;India;0.601;0.7;51.30;58.79
IDN;Indonesia;0.676;0.756;59.95;68.11
IRN;Iran;0.779;0.804;57.09;62.16
IRQ;Iraq;0.664;0.696;49.75;57.08
IRL;Ireland;0.91;0.956;84.93;88.71
ISR;Israel;0.896;0.912;78.33;81.82
ITA;Italy;0.889;0.921;79.99;84.58
JAM;Jamaica;0.709;0.73;66.78;71.35
JPN;Japan;0.904;0.93;84.88;87.23
JOR;Jordan;0.735;0.76;65.21;68.75
KAZ;Kazakhstan;0.787;0.863;62.66;70.85
KEN;Kenya;0.556;0.635;49.46;57.43
KOR;Korea Republic of;0.901;0.948;82.12;85.14
KWT;Kuwait;0.823;0.857;69.85;74.06
KGZ;Kyrgyzstan;0.663;0.745;59.37;67.13
LAO;Laos;0.563;0.616;43.80;50.81
LVA;Latvia;0.838;0.887;72.73;81.03
LBN;Lebanon;0.757;0.739;65.24;65.22
LSO;Lesotho;0.481;0.56;44.32;50.42
LBR;Liberia;0.455;0.522;40.09;44.12
LBY;Libya;0.718;0.722;56.31;60.43
LTU;Lithuania;0.858;0.895;74.53;82.46
LUX;Luxembourg;0.911;0.938;84.74;89.11
MDG;Madagascar;0.487;0.48;39.16;42.73
MWI;Malawi;0.482;0.516;43.74;48.44
MYS;Malaysia;0.781;0.819;68.57;74.13
MDV;Maldives;0.716;0.78;62.55;68.62
MLI;Mali;0.417;0.427;42.81;43.91
MLT;Malta;0.858;0.936;78.10;83.38
MRT;Mauritania;0.529;0.578;41.66;44.20
MUS;Mauritius;0.759;0.822;69.65;72.28
MEX;Mexico;0.756;0.802;63.89;68.73
MDA;Moldova;0.731;0.81;61.98;72.02
MNG;Mongolia;0.707;0.771;59.56;65.87
MNE;Montenegro;0.816;0.872;68.44;74.42
MAR;Morocco;0.616;0.722;56.46;63.19
MOZ;Mozambique;0.421;0.503;42.80;47.01
MMR;Myanmar;0.538;0.614;45.45;49.98
NAM;Namibia;0.633;0.738;53.87;60.06
NPL;Nepal;0.556;0.633;48.63;58.21
NLD;Netherlands;0.935;0.96;87.52;88.24
NZL;New Zealand;0.92;0.941;84.97;85.46
NIC;Nicaragua;0.634;0.691;56.16;57.69
NER;Niger;0.352;0.466;38.29;41.05
NGA;Nigeria;0.507;0.568;42.47;49.94
MKD;Republic of North Macedonia;0.753;0.826;64.60;71.24
NOR;Norway;0.949;0.973;89.31;91.73
OMN;Oman;0.834;0.858;64.71;72.72
PAK;Pakistan;0.5;0.56;43.10;48.49
PAN;Panama;0.785;0.842;68.19;72.30
PNG;Papua New Guinea;0.505;0.59;42.94;47.84
PRY;Paraguay;0.724;0.767;61.55;67.42
PER;Peru;0.739;0.802;62.72;67.41
PHL;Philippines;0.667;0.723;60.62;66.76
POL;Poland;0.856;0.918;77.62;81.93
PRT;Portugal;0.843;0.892;80.26;84.44
QAT;Qatar;0.835;0.898;68.52;74.12
ROU;Romania;0.817;0.847;69.91;74.49
RUS;Russia;0.821;0.853;64.04;68.35
RWA;Rwanda;0.512;0.593;44.39;50.32
STP;Sao Tome and Principe;0.571;0.642;51.18;58.43
SAU;Saudi Arabia;0.842;0.922;59.00;69.80
SEN;Senegal;0.487;0.543;48.39;55.61
SRB;Serbia;0.786;0.842;66.49;73.99
SLE;Sierra Leone;0.441;0.503;36.54;43.91
SGP;Singapore;0.901;0.949;83.67;86.74
SVK;Slovakia;0.856;0.889;75.57;80.33
SVN;Slovenia;0.896;0.936;82.89;86.33
SLB;Solomon Islands;0.578;0.598;48.62;53.51
SOM;Somalia;;0.416;33.77;42.18
ZAF;South Africa;0.681;0.727;59.51;66.25
SSD;South Sudan;0.445;0.41;28.68;27.71
ESP;Spain;0.88;0.926;82.81;85.40
LKA;Sri Lanka;0.754;0.779;60.19;66.76
SDN;Sudan;0.482;0.489;37.73;43.68
SUR;Suriname;0.72;0.734;63.75;67.42
SWE;Sweden;0.919;0.962;88.50;90.47
CHE;Switzerland;0.946;0.971;87.76;90.41
SYR;Syria;0.662;0.563;52.87;48.62
TJK;Tajikistan;0.678;0.735;52.62;57.23
TZA;Tanzania;0.512;0.57;45.60;54.87
THA;Thailand;0.746;0.796;65.13;70.79
TLS;Timor-Leste;0.644;0.664;51.04;58.11
TGO;Togo;0.494;0.582;40.72;47.36
TTO;Trinidad and Tobago;0.798;0.816;69.64;70.47
TUN;Tunisia;0.724;0.746;62.34;66.53
TKM;Turkmenistan;0.708;0.761;54.12;58.08
TUR;Turkey;0.765;0.864;64.22;67.27
UGA;Uganda;0.523;0.585;43.49;49.06
UKR;Ukraine;0.773;0.807;63.25;70.02
ARE;United Arab Emirates;0.886;0.95;69.98;74.68
GBR;United Kingdom;0.913;0.948;85.30;85.54
USA;United States;0.92;0.94;84.17;81.76
URY;Uruguay;0.797;0.859;76.30;79.33
UZB;Uzbekistan;0.692;0.766;56.70;66.44
VEN;Venezuela;0.772;0.719;62.04;57.32
VNM;Vietnam;0.686;0.769;61.06;70.76
YEM;Yemen;0.494;0.487;40.33;42.72
ZMB;Zambia;0.539;0.6;42.23;51.20
ZWE;Zimbabwe;0.544;0.626;42.92;50.23"""
ROWS = [r.split(";") for r in DATA.strip().split("\n")]

ROWS = [r for r in ROWS if r[2] != ""]
ISO = [r[0] for r in ROWS]; CTRY = [r[1] for r in ROWS]
DH = np.array([float(r[3]) - float(r[2]) for r in ROWS]); DP = np.array([float(r[5]) - float(r[4]) for r in ROWS])
B = np.polyfit(DH, DP, 1); R = np.corrcoef(DH, DP)[0, 1]
LAB = [("IND", "India"), ("BGD", "Bangladesh"), ("CHN", "China"), ("USA", "United States"), ("SYR", "Syria"),
       ("VEN", "Venezuela")]

def ranks(a):
    # average ranks, so that ties are treated as in a Spearman rank correlation
    a = np.asarray(a); o = np.argsort(a, kind="mergesort"); r = np.empty(len(a)); r[o] = np.arange(1, len(a) + 1)
    for v in np.unique(a):
        i = a == v
        if i.sum() > 1:
            r[i] = r[i].mean()
    return r

def label_points(ax, fig, X, Y, items, line=None, keep_out=()):
    # Place each label where it touches no dot, no other label, no leader, no kept-out box and not the
    # fitted line. A label that fits right next to its dot gets no leader. One that has to sit further
    # away is joined to its dot by a thin leader that crosses no other label, leader or highlighted dot.
    # Everything is checked in pixels, so nothing overlaps.
    fig.canvas.draw(); rend = fig.canvas.get_renderer()
    P = ax.transData.transform(np.c_[X, Y]); inv = ax.transData.inverted(); A = ax.get_window_extent(rend)
    LINE = None if line is None else ax.transData.transform(np.c_[np.linspace(line[0], line[1], 400),
                                                                   np.polyval(line[2], np.linspace(line[0], line[1], 400))])
    boxes = [tuple(ax.transData.transform([(b[0], b[1]), (b[2], b[3])]).ravel()) for b in keep_out]
    segs, R, hl = [], 26, [k for k, _, _ in items]
    inside = lambda b, q, e=0: np.any((q[:, 0] > b[0] - e) & (q[:, 0] < b[2] + e) & (q[:, 1] > b[1] - e) & (q[:, 1] < b[3] + e))
    for k, text, col in items:
        t = ax.text(0, 0, text, fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE)
        bb = t.get_window_extent(rend); t.remove(); w, h, pad = bb.width, bb.height, 10
        others = np.delete(P, k, axis=0); found = None
        for dist in [40] + list(range(64, 640, 12)):
            near = dist == 40
            for ang in (0, 180, 90, 270, 45, 135, 315, 225, 20, 160, 340, 200, 70, 110, 250, 290):
                a = np.radians(ang)
                cx = P[k, 0] + np.cos(a) * (dist + w / 2); cy = P[k, 1] + np.sin(a) * (dist + h / 2)
                b = (cx - w / 2 - pad, cy - h / 2 - pad, cx + w / 2 + pad, cy + h / 2 + pad)
                if b[0] < A.x0 or b[2] > A.x1 or b[1] < A.y0 + 12 or b[3] > A.y1:
                    continue
                if inside(b, others, R) or any(b[0] < o[2] and b[2] > o[0] and b[1] < o[3] and b[3] > o[1] for o in boxes):
                    continue
                if (LINE is not None and inside(b, LINE)) or any(inside(b, sg, 8) for sg in segs):
                    continue
                seg = None
                if not near:
                    ex = min(max(P[k, 0], b[0] + pad), b[2] - pad); ey = min(max(P[k, 1], b[1] + pad - 4), b[3] - pad + 4)
                    seg = np.c_[np.linspace(P[k, 0], ex, 80), np.linspace(P[k, 1], ey, 80)]
                    if any(inside(o, seg, 6) for o in boxes):
                        continue
                    if any(np.hypot(seg[:, 0] - P[j, 0], seg[:, 1] - P[j, 1]).min() < R + 14 for j in hl if j != k):
                        continue
                    if any(np.hypot(seg[:, None, 0] - sg[None, :, 0], seg[:, None, 1] - sg[None, :, 1]).min() < 12 for sg in segs):
                        continue
                found = (cx, cy, b, seg); break
            if found:
                break
        cx, cy, b, seg = found
        boxes.append(b)
        tx, ty = inv.transform((cx, cy))
        ax.text(tx, ty, text, color=col, fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE,
                ha="center", va="center", zorder=7)
        if seg is not None:
            segs.append(seg)
            (x0, y0), (x1, y1) = inv.transform(seg[0]), inv.transform(seg[-1])
            ax.plot([x0, x1], [y0, y1], color=col, lw=2.2, zorder=4)

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    ax.set_xlim(-0.115, 0.15); ax.set_ylim(-6.5, 13.5)
    zero_line(ax)
    ax.plot([0, 0], [13.5, -6.5], color=INK, lw=2.6, dashes=(1, 1.6), zorder=1)
    ax.scatter(DH, DP, s=230, color=SKY, alpha=0.55, linewidths=0, zorder=2)
    xs = np.array([-0.105, 0.142]); ax.plot(xs, np.polyval(B, xs), color=INK, lw=2.2, zorder=3)
    for iso, nm in LAB:
        k = ISO.index(iso); c = NAVY if iso == "IND" else RED
        ax.scatter(DH[k], DP[k], s=520 if iso == "IND" else 300, color=c, linewidths=0, zorder=5)
    RS = np.corrcoef(ranks(DH), ranks(DP))[0, 1]
    ax.text(-0.112, 13.3, f"Correlation {R:.2f}\nRank correlation {RS:.2f}", color=INK, fontfamily=CALIBRI,
            fontweight="bold", fontsize=S_HEAD, ha="left", va="top", linespacing=1.2)
    ax.set_xticks([-0.10, -0.05, 0, 0.05, 0.10, 0.15]); ax.set_xticklabels(["-0.10", "-0.05", "0", "0.05", "0.10", "0.15"])
    ax.set_yticks([-4, 0, 4, 8, 12])
    ax.set_xlabel("Change in the Human Development Index", fontsize=S_LABEL, fontweight="bold", color=INK, labelpad=16)
    ax.set_ylabel("Change in the Social Progress Index, points", fontsize=S_LABEL, fontweight="bold", color=INK, labelpad=16)
    label_points(ax, fig, DH, DP, [(ISO.index(i), n, NAVY if i == "IND" else RED) for i, n in LAB],
                 line=(-0.105, 0.142, B), keep_out=[(-0.114, 10.2, -0.015, 13.5), (-0.115, -0.25, 0.15, 0.25), (-0.002, -6.5, 0.002, 13.5)])

compose(plot, "The HDI and the SPI agree less on who made progress",
        "Change in the HDI and in the SPI, 168 countries, 2011 to 2025",
        "Source: UNDP, Human Development Report 2026; Social Progress Imperative, 2026 Global Social Progress Index.\nRead more: movingfrontiers.substack.com/india-a-less-uncertain-glory",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"),
          ["iso3", "country", "HDI 2011", "HDI 2025", "SPI 2011", "SPI 2025", "change in HDI", "change in SPI"],
          [[r[0], r[1], r[2], r[3], r[4], r[5], round(a, 3), round(b, 2)] for r, a, b in zip(ROWS, DH, DP)])
