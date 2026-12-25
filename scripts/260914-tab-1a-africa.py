# Table 1a: Distribution of living standards by country, Africa, 2025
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

W, H, M, DPI = 2160, 4160, 150, 200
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
NAME = "260914-tab-1a-africa"
def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

def grid(fig, widths, aligns, header, rows, size=43, hsize=42, style=None, weights=None, rules=(), stripes=True, pad=14, spans=()):
    """A table drawn in pixels. Column widths are shares of the text width and the rows share the height; a rule of one thickness runs
    under the header, under the rows listed in rules and at the foot. style(i, j, text) returns text properties that override the default;
    spans holds (first column, last column, text) for a line of joint headings above the header."""
    w, h = fig.get_size_inches() * DPI
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, w); ax.set_ylim(h, 0); ax.axis("off")
    x = np.concatenate([[0], np.cumsum(widths)]) / sum(widths) * w
    lines = max(str(c).count("\n") for c in header) + 1; over = hsize * 1.18 + 26 if spans else 0; top = over + hsize * 1.18 * lines + 34
    wt = np.array(weights or [1] * len(rows), float); edge = top + np.concatenate([[0], np.cumsum(wt)]) / wt.sum() * (h - top - 4)
    def cell(j, y, s, **k):
        X, ha = {"l": (x[j] + pad, "left"), "r": (x[j + 1] - pad, "right"), "c": ((x[j] + x[j + 1]) / 2, "center")}[aligns[j]]
        ax.text(X, y, s, **{**dict(ha=ha, va="center_baseline" if "\n" not in str(s) else "center", fontfamily=ARIAL, fontsize=size * PX, color=INK,
                                   linespacing=1.12, zorder=3), **k})
    for j, s in enumerate(header):
        cell(j, (over + top) / 2, s, fontweight="bold", fontsize=hsize * PX)
    for a, b, s in spans:
        ax.text((x[a] + x[b + 1]) / 2 + pad / 2, over / 2 - 6, s, ha="center", va="center_baseline", fontfamily=ARIAL, fontsize=hsize * PX, color=GREY_TXT)
        ax.plot([x[a] + pad * 1.5, x[b + 1] - pad / 2], [over - 4] * 2, color=GREY_TXT, lw=1, solid_capstyle="butt")
    for i, r in enumerate(rows):
        if stripes and i % 2 == 0:
            ax.add_patch(plt.Rectangle((0, edge[i]), w, edge[i + 1] - edge[i], facecolor=BAND, edgecolor="none", zorder=0))
        for j, s in enumerate(r):
            if s not in ("", None):
                cell(j, (edge[i] + edge[i + 1]) / 2, s, **((style(i, j, s) or {}) if style else {}))
    for y in [top, h - 2] + [edge[i + 1] for i in rules]:
        ax.plot([0, w], [y, y], color=INK, lw=1.6, zorder=4, solid_capstyle="butt")
    return ax, x, edge

CSV = """\
code,economy,un_region,un_subregion,group,survey,pop_m,std_L,std_LM,std_UM,std_H,median_usd_day
BDI,Burundi,Africa,Eastern Africa,L,c,14.39,0.8308,0.1485,0.0195,0.0012,2.0528
COM,Comoros,Africa,Eastern Africa,LM,c,0.8828,0.1258,0.6125,0.251,0.0107,6.5471
DJI,Djibouti,Africa,Eastern Africa,LM,c,1.1841,0.2776,0.4861,0.2139,0.0224,5.7406
ERI,Eritrea,Africa,Eastern Africa,L,n,3.607,0.3633,0.4673,0.1544,0.015,4.7871
ETH,Ethiopia,Africa,Eastern Africa,L,c,135.472,0.4691,0.4607,0.0686,0.0016,3.9599
KEN,Kenya,Africa,Eastern Africa,LM,c,57.5325,0.5779,0.3329,0.0853,0.0039,3.3737
MDG,Madagascar,Africa,Eastern Africa,L,c,32.7407,0.7908,0.1802,0.0278,0.0011,2.3153
MWI,Malawi,Africa,Eastern Africa,L,c,22.2161,0.8494,0.1302,0.0191,0.0012,1.8791
MUS,Mauritius,Africa,Eastern Africa,UM,c,1.2434,0.0134,0.2019,0.6305,0.1543,14.298
MOZ,Mozambique,Africa,Eastern Africa,L,c,35.6317,0.872,0.0953,0.029,0.0036,1.4889
RWA,Rwanda,Africa,Eastern Africa,L,c,14.5693,0.5251,0.3831,0.0797,0.0121,3.6653
SYC,Seychelles,Africa,Eastern Africa,H,i,0.1236,0.01,0.0875,0.5412,0.3614,21.742
SOM,"Somalia, Fed. Rep.",Africa,Eastern Africa,L,n,19.6547,0.7529,0.2111,0.0332,0.0028,2.4131
SSD,South Sudan,Africa,Eastern Africa,L,c,12.1888,0.915,0.0764,0.0078,0.0008,1.2598
TZA,Tanzania,Africa,Eastern Africa,LM,c,70.5459,0.6051,0.3132,0.0739,0.0078,3.2212
UGA,Uganda,Africa,Eastern Africa,L,c,51.3849,0.6817,0.2574,0.0567,0.0042,2.7833
ZMB,Zambia,Africa,Eastern Africa,LM,c,21.9139,0.7747,0.1725,0.0493,0.0035,1.7559
ZWE,Zimbabwe,Africa,Eastern Africa,LM,c,16.9508,0.5769,0.2942,0.1089,0.02,3.2295
AGO,Angola,Africa,Middle Africa,LM,c,39.04,0.5292,0.33,0.1261,0.0147,3.5614
CMR,Cameroon,Africa,Middle Africa,LM,c,29.8793,0.361,0.4109,0.2093,0.0189,5.0909
CAF,Central African Republic,Africa,Middle Africa,L,c,5.5133,0.8101,0.1586,0.03,0.0014,1.9001
TCD,Chad,Africa,Middle Africa,L,c,21.0037,0.5413,0.3744,0.0807,0.0036,3.6341
COG,"Congo, Rep.",Africa,Middle Africa,LM,c,6.4844,0.6234,0.2915,0.0739,0.0112,2.9274
COD,DR Congo,Africa,Middle Africa,L,c,112.8325,0.883,0.0956,0.0194,0.002,1.4961
GNQ,Equatorial Guinea,Africa,Middle Africa,UM,c,1.9384,0.1962,0.4769,0.298,0.0289,6.736
GAB,Gabon,Africa,Middle Africa,UM,c,2.5931,0.0801,0.3587,0.4764,0.0848,10.238
STP,São Tomé and Príncipe,Africa,Middle Africa,LM,c,0.2403,0.2375,0.5161,0.2164,0.0301,5.9843
DZA,Algeria,Africa,Northern Africa,UM,c,47.4353,0.0005,0.4015,0.5618,0.0362,10.3149
EGY,Egypt,Africa,Northern Africa,LM,c,118.366,0.0365,0.6119,0.3341,0.0175,7.8652
LBY,Libya,Africa,Northern Africa,UM,n,7.4586,0.0394,0.3062,0.575,0.0795,11.4957
MAR,Morocco,Africa,Northern Africa,LM,c,38.4308,0.0547,0.4177,0.4455,0.0821,9.6055
SDN,Sudan,Africa,Northern Africa,L,c,51.6621,0.5721,0.3741,0.05,0.0039,3.4198
TUN,Tunisia,Africa,Northern Africa,LM,c,12.3486,0.0149,0.2336,0.6436,0.1078,13.3896
BWA,Botswana,Africa,Southern Africa,UM,c,2.5621,0.2865,0.3575,0.2613,0.0947,6.2769
SWZ,Eswatini,Africa,Southern Africa,LM,c,1.2562,0.5106,0.2855,0.1635,0.0404,3.7021
LSO,Lesotho,Africa,Southern Africa,LM,c,2.3633,0.5498,0.3386,0.1051,0.0065,3.3509
NAM,Namibia,Africa,Southern Africa,LM,c,3.0928,0.3065,0.3327,0.2531,0.1078,6.3181
ZAF,South Africa,Africa,Southern Africa,UM,c,64.7473,0.2629,0.3728,0.2568,0.1075,6.5223
BEN,Benin,Africa,Western Africa,LM,c,14.8145,0.3633,0.5065,0.1242,0.006,4.6056
BFA,Burkina Faso,Africa,Western Africa,L,c,24.0746,0.5625,0.3584,0.0731,0.006,3.4833
CPV,Cabo Verde,Africa,Western Africa,UM,c,0.5273,0.1452,0.4383,0.3509,0.0656,7.8525
CIV,Côte d'Ivoire,Africa,Western Africa,LM,c,32.7115,0.2931,0.5263,0.1696,0.011,5.1628
GMB,"Gambia, The",Africa,Western Africa,L,c,2.8221,0.2802,0.5018,0.2023,0.0157,5.3966
GHA,Ghana,Africa,Western Africa,LM,c,35.0643,0.437,0.4068,0.1448,0.0115,4.2825
GIN,Guinea,Africa,Western Africa,LM,c,15.0997,0.156,0.6002,0.2395,0.0043,6.4197
GNB,Guinea-Bissau,Africa,Western Africa,L,c,2.2495,0.5241,0.4014,0.0729,0.0016,3.6741
LBR,Liberia,Africa,Western Africa,L,c,5.7312,0.4714,0.4363,0.0895,0.0027,3.9305
MLI,Mali,Africa,Western Africa,L,c,25.1988,0.4986,0.4011,0.0956,0.0047,3.818
MRT,Mauritania,Africa,Western Africa,LM,c,5.3151,0.1698,0.5638,0.2566,0.0098,6.4431
NER,Niger,Africa,Western Africa,L,c,27.9178,0.7103,0.2521,0.0352,0.0024,2.8892
NGA,Nigeria,Africa,Western Africa,LM,c,237.5278,0.5593,0.3859,0.0534,0.0015,3.4834
SEN,Senegal,Africa,Western Africa,LM,c,18.932,0.269,0.5383,0.1784,0.0142,5.3572
SLE,Sierra Leone,Africa,Western Africa,L,c,8.8198,0.5205,0.3959,0.0768,0.0067,3.6967
TGO,Togo,Africa,Western Africa,LM,c,9.7216,0.435,0.4401,0.1168,0.0081,4.1893
"""
FIRST, LAST = "Northern Africa", "Northern America"                 # subregions that open or close their table; the others keep the order of the data
ROWS = sorted(csv.DictReader(CSV.splitlines()), key=lambda r: (r["un_subregion"] == LAST) - (r["un_subregion"] == FIRST)); OWN = {"L": 4, "LM": 5, "UM": 6, "H": 7}
TABLE, PLACE = [], []                                             # rows of the table; None or the income group of each row
for r in ROWS:
    if r["un_subregion"] not in [t[0] for t, p in zip(TABLE, PLACE) if p is None]:
        TABLE.append([r["un_subregion"]] + [""] * 7); PLACE.append(None)
    TABLE.append([r["economy"], r["group"], r["survey"], f"{float(r['pop_m']):,.1f}"] + [f"{100 * float(r[c]):.0f}" for c in ("std_L", "std_LM", "std_UM", "std_H")]); PLACE.append(r["group"])

def style(i, j, s):
    if PLACE[i] is None: return dict(color=NAVY, fontweight="bold")
    if j == OWN[PLACE[i]]: return dict(fontweight="bold")

def plot(fig):
    head = ["Economy", "Group", "Survey", "Population\n(million)", "Low", "Lower-\nmiddle", "Upper-\nmiddle", "High"]
    ax, x, edge = grid(fig, [34, 10, 10, 15, 9, 11, 11, 9], "lccrrrrr", head, TABLE, size=40, hsize=40, style=style, stripes=False)
    for i, p in enumerate(PLACE):
        if p is None: ax.add_patch(plt.Rectangle((0, edge[i]), x[-1], edge[i + 1] - edge[i], facecolor=BAND, edgecolor="none", zorder=0))

compose(plot, "Africa: Distribution of living standards by country", "Percent of the population living at each standard, 2025",
        "Source: World Bank Poverty and Inequality Platform and income classifications.\n"
        "Note: Bold marks the economy's own income group: low (L), lower-middle (LM), upper-middle (UM) or high (H). The survey measures consumption (c) or income (i); n marks no survey (imputed). Standards are separated by the typicality lines of $3.80, $9.21 and $26.86 a day (2021 PPP). UN subregions.\n"
        "Read more: movingfrontiers.substack.com/world-bank-income-classification-living-standards",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
