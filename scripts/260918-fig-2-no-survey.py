# Figure 2: Economies with no household survey in the Poverty and Inequality Platform, by UN region and income group, 2025
#
# World Bank PIP 1000-bin lined-up distributions (March 2026 vintage, 2021 PPP) and World Bank income classifications (OGHIST, July 2026).
# Standards are separated by the typicality lines of $3.80, $9.21 and $26.86 per person per day; on their derivation see
# movingfrontiers.substack.com/world-bank-income-classification-living-standards.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2410, 150, 200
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
NAME = "260918-fig-2-no-survey"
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
code,economy,region,subregion,group,pop,median,at_L,at_LM,at_UM,at_H
ERI,Eritrea,Africa,Eastern Africa,L,3.607003,4.7871247584377405,0.363334858767826,0.467259655090736,0.154444105834407,0.0149613803070308
SOM,"Somalia, Fed. Rep.",Africa,Eastern Africa,L,19.654739,2.413075019629682,0.7529449025026391,0.2110712749342215,0.0332255527744081,0.0027582697887311
LBY,Libya,Africa,Northern Africa,UM,7.458555,11.49565174406243,0.0393564639894488,0.3061655918991373,0.5749978898305835,0.0794800542808302
ATG,Antigua and Barbuda,Americas,Caribbean,H,0.094209,21.61586478431036,0.0289031974786786,0.1224511642442247,0.4567119076773998,0.3919337305996968
ABW,Aruba,Americas,Caribbean,H,0.108031,33.162590276735145,0.0123765536227412,0.0574568842396828,0.3252359289748536,0.6049306331627222
BHS,"Bahamas, The",Americas,Caribbean,H,0.403033,27.84721071010071,0.017522859356554,0.0790319692238128,0.3852292569049014,0.5182159145147316
BMU,Bermuda,Americas,Caribbean,H,0.064555,64.65093508006291,0.0004279089797577,0.0031144549498977,0.0693126645124838,0.9271449715578608
VGB,British Virgin Islands,Americas,Caribbean,H,0.0397319999999999,27.33476312918189,0.0186544298643854,0.0825276784878371,0.3900398420888199,0.5087780495589574
CYM,Cayman Islands,Americas,Caribbean,H,0.075844,68.21936994971901,0.0030468367176481,0.0145751672659235,0.1156974219640141,0.8666805740524142
CUW,Curaçao,Americas,Caribbean,H,0.155975,37.2845180829369,0.0100942815269286,0.0468214635073725,0.2841481179301433,0.6589361370355555
GRL,Greenland,Americas,Northern America,H,0.056915,30.638503479821395,0.0015701419496433,0.0219310343084399,0.3758617647931329,0.6006370589487838
PRI,Puerto Rico (U.S.),Americas,Caribbean,H,3.191033,42.08002493716712,0.0076886427674895,0.036643975529305,0.243178476237022,0.7124889054661834
SXM,Sint Maarten (Dutch part),Americas,Caribbean,H,0.043923,35.77800957153599,0.0109552761628923,0.050572538066603,0.298389843927358,0.6400823418431465
KNA,St. Kitts and Nevis,Americas,Caribbean,H,0.046922,20.57611977107707,0.0318350035381886,0.1327694992356838,0.4669405808015425,0.3684549164245849
MAF,St. Martin (French part),Americas,Caribbean,H,0.024941,43.302156028707714,0.0074910546527801,0.0352843759689762,0.234290999296248,0.7229335700819957
TCA,Turks and Caicos Islands,Americas,Caribbean,H,0.046855,44.91375957110634,0.0069735618104784,0.0328960858948791,0.2227397615747025,0.7373905907199398
VIR,Virgin Islands (U.S.),Americas,Caribbean,H,0.103513,43.338413172927,0.0074789891303287,0.0352274898696383,0.2340233946566615,0.7232701263433714
CUB,Cuba,Americas,Caribbean,UM,10.937203,19.78439579540585,0.0351047358213685,0.1421702264255792,0.4716064195401616,0.3511186182128906
DMA,Dominica,Americas,Caribbean,UM,0.065871,11.19493807435076,0.1011601079505138,0.3016282150853795,0.4515878958810617,0.1456237810830448
VCT,St. Vincent and the Grenadines,Americas,Caribbean,UM,0.099924,11.921039905281956,0.090179591580702,0.2824609480325062,0.4652067758632093,0.1621526845235824
BHR,Bahrain,Asia,Western Asia,H,1.622245,53.63175793687242,0.0005762934983845,0.0055977310667543,0.1134882711201869,0.8803377043146742
BRN,Brunei Darussalam,Asia,South-eastern Asia,H,0.4663299999999999,56.26119615626424,0.0004962103293827,0.0048832767462621,0.1004783860496916,0.8941421268746634
HKG,"Hong Kong SAR, China",Asia,Eastern Asia,H,7.522034,76.56035847931506,0.000364645454001,0.001892626590048,0.0441455267270125,0.9535972012289384
KWT,Kuwait,Asia,Western Asia,H,4.978982,39.6707685636794,0.0012567812823517,0.0133235513619413,0.2304304618171127,0.7549892055385943
MAC,"Macao SAR, China",Asia,Eastern Asia,H,0.6777029999999999,112.11387929714436,0.000249009193609,0.0006364492010978,0.0150467638469079,0.984067777758385
OMN,Oman,Asia,Western Asia,H,5.494691,29.91223099863596,0.0026071272734132,0.0297295862297761,0.3906504687766721,0.5770128177201386
SAU,Saudi Arabia,Asia,Western Asia,H,35.916992,51.19927258834037,0.0006681608493228,0.0063813429312367,0.127458578175507,0.8654919180439334
SGP,Singapore,Asia,South-eastern Asia,H,6.07236,132.60618495105763,0.0002105285412326,0.0003283384478012,0.0093422173495426,0.9901189156614236
AFG,Afghanistan,Asia,Southern Asia,L,43.844111,3.1621879115575315,0.6295081906861216,0.3268129362695339,0.0414927762342972,0.0021860968100472
PRK,"Korea, Dem. Rep.",Asia,Eastern Asia,L,26.571036,7.88456474034687,0.1077443769593552,0.5031322439655151,0.3611889594094747,0.0279344196656549
KHM,Cambodia,Asia,South-eastern Asia,LM,17.847982,7.084030507821687,0.1421252967502585,0.5388913707353084,0.2980687403403288,0.0209145921741042
AND,Andorra,Europe,Southern Europe,H,0.082904,61.40481690778974,0.0003714408886824,0.0023193097625338,0.0675530044177647,0.9297562449310188
CHI,Channel Islands,Europe,Northern Europe,H,0.168466,26.4573610889549,0.0024469043692766,0.0341023054483597,0.4751884343139706,0.488262355868393
FRO,Faeroe Islands,Europe,Northern Europe,H,0.055275,29.207550439818952,0.0018419508912455,0.0253177956818914,0.4082608026325808,0.5645794507942821
GIB,Gibraltar,Europe,Southern Europe,H,0.040126,44.55986182798689,0.00058462831781,0.0068944579347053,0.1647498615236357,0.827771052223849
IMN,Isle of Man,Europe,Northern Europe,H,0.084118,27.39544807624009,0.0022269061220083,0.0307038597955869,0.4517967673371118,0.5152724667452928
LIE,Liechtenstein,Europe,Western Europe,H,0.040712,26.15613678944961,0.0025278672575731,0.0352940902770498,0.4827850691291336,0.4793929733362433
MCO,Monaco,Europe,Western Europe,H,0.038341,58.56782395907618,0.000396390198811,0.0028495797081899,0.0785842510142605,0.9181697790787384
SMR,San Marino,Europe,Southern Europe,H,0.033968,83.82788215140897,0.0002720844088655,0.0008767717833043,0.0266307773381611,0.9722203664696688
ASM,American Samoa,Oceania,Polynesia,H,0.046029,31.13219733344887,0.0022976950178902,0.0262795830804691,0.3661797646219742,0.6052429572796665
PYF,French Polynesia,Oceania,Polynesia,H,0.2824649999999999,38.70970132707372,0.0013005511004334,0.0141144353382607,0.2422289812567883,0.7423560323045174
GUM,Guam,Oceania,Micronesia,H,0.168999,36.7256846380236,0.0014445292943739,0.0164640156229882,0.2699352215478031,0.7121562335348347
NCL,New Caledonia,Oceania,Melanesia,H,0.295333,31.69535276138743,0.0021931458187057,0.024979478206822,0.3552500709981844,0.6175773049762878
NZL,New Zealand,Oceania,Australia and New Zealand,H,5.322803,45.35142433608006,0.0009293397898566,0.009034423224406,0.1707324982748655,0.8193037387108717
MNP,Northern Mariana Islands,Oceania,Micronesia,H,0.043541,44.01631197558256,0.0009792406329137,0.009702187879973,0.1823703839467108,0.8069481875404024
PLW,Palau,Oceania,Micronesia,H,0.017663,13.298785866075104,0.0262021038204543,0.2312419146864604,0.6263555328510877,0.1162004486419975
"""
from matplotlib.patches import FancyBboxPatch
ROWS = list(csv.DictReader(CSV.splitlines())); REGIONS = ["Americas", "Asia", "Europe", "Oceania", "Africa"]; COL = {"L": RED, "LM": ORANGE, "UM": GREEN, "H": NAVY}
SHORT = {"Somalia, Fed. Rep.": "Somalia", "Bahamas, The": "Bahamas", "Puerto Rico (U.S.)": "Puerto Rico", "Sint Maarten (Dutch part)": "Sint Maarten", "St. Kitts and Nevis": "St. Kitts & Nevis",
         "St. Martin (French part)": "St. Martin", "Turks and Caicos Islands": "Turks and Caicos", "Virgin Islands (U.S.)": "US Virgin Islands", "St. Vincent and the Grenadines": "St. Vincent & Gren.",
         "Antigua and Barbuda": "Antigua & Barbuda", "British Virgin Islands": "British Virgin Is.", "Brunei Darussalam": "Brunei", "Hong Kong SAR, China": "Hong Kong SAR", "Macao SAR, China": "Macao SAR",
         "Korea, Dem. Rep.": "Korea, DPR", "Faeroe Islands": "Faroe Islands", "Northern Mariana Islands": "N. Mariana Islands"}

def plot(fig):
    w, h = fig.get_size_inches() * DPI; ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, w); ax.set_ylim(h, 0); ax.axis("off")
    cols = {r: sorted((d for d in ROWS if d["region"] == r), key=lambda d: (list(COL).index(d["group"]), -float(d["pop"]))) for r in REGIONS}
    gap, top = 18, 78; W = (w - gap * (len(REGIONS) - 1)) / len(REGIONS); H = (h - top) / max(map(len, cols.values()))
    for j, r in enumerate(REGIONS):
        x = j * (W + gap); ax.text(x + W / 2, 30, f"{r} ({len(cols[r])})", ha="center", va="center_baseline", fontfamily=ARIAL, fontweight="bold", fontsize=46 * PX, color=INK)
        for i, d in enumerate(cols[r]):
            y = top + i * H
            ax.add_patch(FancyBboxPatch((x, y), W, H - 9, boxstyle="round,pad=0,rounding_size=7", facecolor=COL[d["group"]], edgecolor="none"))
            T(ax, x + W / 2, y + (H - 9) / 2, SHORT.get(d["economy"], d["economy"]), "white", 39 * PX, va="center_baseline")
    key(ax, [("Low income", RED, "s"), ("Lower-middle income", ORANGE, "s"), ("Upper-middle income", GREEN, "s"), ("High income", NAVY, "s")], up=36)

compose(plot, "The 46 economies whose living standards are imputed", "Economies with no household survey in the World Bank data, by region, 2025",
        "Source: World Bank Poverty and Inequality Platform and income classifications.\n"
        "Note: UN regions; the largest population comes first within each income group. The 46 economies hold about 205 million people: 94 million in low-income economies, 18 million in Cambodia, 19 million in upper-middle- and 74 million in high-income economies.\n"
        "movingfrontiers.substack.com/north-korea",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
