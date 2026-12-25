# Table 1d: Distribution of living standards by country, Europe, 2025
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

W, H, M, DPI = 2160, 3770, 150, 200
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
NAME = "260914-tab-1d-europe"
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
BLR,Belarus,Europe,Eastern Europe,UM,c,9.0746,0.0004,0.0143,0.651,0.3343,22.6017
BGR,Bulgaria,Europe,Eastern Europe,H,i,6.3985,0.0116,0.0323,0.3022,0.6539,33.5829
CZE,Czechia,Europe,Eastern Europe,H,i,10.7611,0.0004,0.0084,0.1607,0.8305,40.4262
HUN,Hungary,Europe,Eastern Europe,H,i,9.5011,0.0104,0.0324,0.4568,0.5004,27.0862
MDA,Moldova,Europe,Eastern Europe,UM,c,2.3651,0.0038,0.2177,0.7141,0.0644,12.5671
POL,Poland,Europe,Eastern Europe,H,i,36.1224,0.0031,0.0082,0.1727,0.8161,41.5987
ROU,Romania,Europe,Eastern Europe,H,i,18.948,0.0092,0.0447,0.3005,0.6456,32.0713
RUS,Russia,Europe,Eastern Europe,H,i,142.7554,0.0013,0.0092,0.2962,0.6933,35.8444
SVK,Slovakia,Europe,Eastern Europe,H,i,5.3842,0.0058,0.0466,0.5068,0.4408,25.2028
UKR,Ukraine,Europe,Eastern Europe,UM,c,38.9804,0.0013,0.1518,0.7657,0.0812,13.9513
CHI,Channel Islands,Europe,Northern Europe,H,n,0.1685,0.0024,0.0341,0.4752,0.4883,26.4574
DNK,Denmark,Europe,Northern Europe,H,i,5.9961,0.0036,0.0024,0.0333,0.9607,63.2432
EST,Estonia,Europe,Northern Europe,H,i,1.353,0.0044,0.0114,0.2386,0.7456,36.5873
FRO,Faeroe Islands,Europe,Northern Europe,H,n,0.0553,0.0018,0.0253,0.4083,0.5646,29.2076
FIN,Finland,Europe,Northern Europe,H,i,5.6196,0.0023,0.0024,0.0558,0.9395,56.5703
ISL,Iceland,Europe,Northern Europe,H,i,0.3908,0.0013,0.0027,0.0345,0.9615,62.8371
IRL,Ireland,Europe,Northern Europe,H,i,5.4462,0.001,0.0016,0.0657,0.9317,54.9456
IMN,Isle of Man,Europe,Northern Europe,H,n,0.0841,0.0022,0.0307,0.4518,0.5153,27.3954
LVA,Latvia,Europe,Northern Europe,H,i,1.845,0.0058,0.0288,0.3036,0.6618,33.664
LTU,Lithuania,Europe,Northern Europe,H,i,2.8454,0.0117,0.0221,0.219,0.7473,39.469
NOR,Norway,Europe,Northern Europe,H,i,5.6091,0.0019,0.0018,0.0225,0.9738,78.9845
SWE,Sweden,Europe,Northern Europe,H,i,10.6117,0.0087,0.0071,0.0871,0.897,55.845
GBR,United Kingdom,Europe,Northern Europe,H,i,69.607,0.0038,0.0054,0.0934,0.8974,56.4513
ALB,Albania,Europe,Southern Europe,UM,c,2.3553,0.0045,0.1542,0.6858,0.1555,15.5355
AND,Andorra,Europe,Southern Europe,H,n,0.0829,0.0004,0.0023,0.0676,0.9298,61.4048
BIH,Bosnia and Herzegovina,Europe,Southern Europe,UM,c,3.1401,0.0034,0.1022,0.669,0.2254,17.9905
HRV,Croatia,Europe,Southern Europe,H,i,3.8403,0.0047,0.0158,0.2103,0.7692,40.0816
GIB,Gibraltar,Europe,Southern Europe,H,n,0.0401,0.0006,0.0069,0.1647,0.8278,44.5599
GRC,Greece,Europe,Southern Europe,H,i,10.3635,0.007,0.0295,0.3782,0.5853,30.145
ITA,Italy,Europe,Southern Europe,H,i,58.7285,0.0101,0.0123,0.151,0.8267,49.4596
XKX,Kosovo,Europe,Southern Europe,UM,i,1.5847,0.0997,0.2211,0.5294,0.1498,13.1621
MLT,Malta,Europe,Southern Europe,H,i,0.5737,0.0042,0.0068,0.073,0.916,58.9487
MNE,Montenegro,Europe,Southern Europe,UM,i,0.614,0.023,0.0669,0.4708,0.4393,24.6286
MKD,North Macedonia,Europe,Southern Europe,UM,i,1.815,0.0425,0.1313,0.5471,0.2791,19.0279
PRT,Portugal,Europe,Southern Europe,H,i,10.6744,0.0059,0.0205,0.2896,0.684,34.4308
SMR,San Marino,Europe,Southern Europe,H,n,0.034,0.0003,0.0009,0.0266,0.9722,83.8279
SRB,Serbia,Europe,Southern Europe,UM,i,6.5365,0.015,0.0792,0.5253,0.3805,22.9647
SVN,Slovenia,Europe,Southern Europe,H,i,2.1249,0.0003,0.001,0.0718,0.9269,50.3026
ESP,Spain,Europe,Southern Europe,H,i,48.8113,0.009,0.016,0.1522,0.8228,49.2023
AUT,Austria,Europe,Western Europe,H,i,9.1672,0.0058,0.005,0.0454,0.9438,70.6373
BEL,Belgium,Europe,Western Europe,H,i,11.8755,0.0009,0.0017,0.0452,0.9521,63.5489
FRA,France,Europe,Western Europe,H,i,68.6444,0.0011,0.0028,0.0943,0.9019,57.9667
DEU,Germany,Europe,Western Europe,H,i,82.8209,0.008,0.0108,0.0758,0.9054,63.2256
LIE,Liechtenstein,Europe,Western Europe,H,n,0.0407,0.0025,0.0353,0.4828,0.4794,26.1561
LUX,Luxembourg,Europe,Western Europe,H,i,0.6841,0.0008,0.0018,0.0351,0.9623,87.6476
MCO,Monaco,Europe,Western Europe,H,n,0.0383,0.0004,0.0028,0.0786,0.9182,58.5678
NLD,Netherlands,Europe,Western Europe,H,i,18.0956,0.0011,0.0021,0.0306,0.9663,73.4128
CHE,Switzerland,Europe,Western Europe,H,i,9.0451,0.0018,0.0013,0.0463,0.9506,72.9974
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

compose(plot, "Europe: Distribution of living standards by country", "Percent of the population living at each standard, 2025",
        "Source: World Bank Poverty and Inequality Platform and income classifications.\n"
        "Note: Bold marks the economy's own income group: low (L), lower-middle (LM), upper-middle (UM) or high (H). The survey measures consumption (c) or income (i); n marks no survey (imputed). Standards are separated by the typicality lines of $3.80, $9.21 and $26.86 a day (2021 PPP). UN subregions.\n"
        "Read more: movingfrontiers.substack.com/world-bank-income-classification-living-standards",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
