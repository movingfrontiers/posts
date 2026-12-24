# Table 1c: Distribution of living standards by country, Asia, 2025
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

W, H, M, DPI = 2160, 4350, 150, 200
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
NAME = "260914-tab-1c-asia"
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
KAZ,Kazakhstan,Asia,Central Asia,UM,c,20.8438,0.001,0.1349,0.7442,0.1199,13.8984
KGZ,Kyrgyzstan,Asia,Central Asia,LM,c,7.3307,0.0642,0.6322,0.2951,0.0085,7.1328
TJK,Tajikistan,Asia,Central Asia,LM,c,10.7867,0.1204,0.4744,0.3782,0.0271,7.9202
TKM,Turkmenistan,Asia,Central Asia,UM,c,7.6188,0.0464,0.3539,0.48,0.1198,10.8758
UZB,Uzbekistan,Asia,Central Asia,LM,i,37.0534,0.0346,0.1218,0.64,0.2036,16.5391
CHN,China,Asia,Eastern Asia,UM,c,1405.7699,0.0004,0.1957,0.6113,0.1926,15.4739
HKG,"Hong Kong SAR, China",Asia,Eastern Asia,H,n,7.522,0.0004,0.0019,0.0441,0.9536,76.5604
JPN,Japan,Asia,Eastern Asia,H,i,123.2063,0.0135,0.0196,0.1601,0.8067,45.6472
PRK,"Korea, DPR",Asia,Eastern Asia,L,n,26.571,0.1077,0.5031,0.3612,0.0279,7.8846
KOR,"Korea, Rep.",Asia,Eastern Asia,H,i,51.6555,0.001,0.0039,0.0958,0.8992,58.9632
MAC,"Macao SAR, China",Asia,Eastern Asia,H,n,0.6777,0.0002,0.0006,0.015,0.9841,112.1139
MNG,Mongolia,Asia,Eastern Asia,UM,c,3.5667,0.0063,0.2042,0.6597,0.1298,14.1875
TWN,"Taiwan, China",Asia,Eastern Asia,H,i,23.3074,0.0004,0.0021,0.0884,0.9091,52.0923
BRN,Brunei Darussalam,Asia,South-eastern Asia,H,n,0.4663,0.0005,0.0049,0.1005,0.8941,56.2612
KHM,Cambodia,Asia,South-eastern Asia,LM,n,17.848,0.1421,0.5389,0.2981,0.0209,7.084
IDN,Indonesia,Asia,South-eastern Asia,UM,c,285.7213,0.1155,0.5998,0.2604,0.0243,6.6561
LAO,Lao PDR,Asia,South-eastern Asia,LM,c,7.873,0.1581,0.5928,0.2312,0.0178,6.265
MYS,Malaysia,Asia,South-eastern Asia,UM,i,35.9778,0.0004,0.0232,0.3453,0.6311,34.4578
MMR,Myanmar,Asia,South-eastern Asia,LM,c,54.8507,0.2959,0.5839,0.1152,0.005,4.8871
PHL,Philippines,Asia,South-eastern Asia,UM,c,116.787,0.1964,0.5626,0.2241,0.0169,6.0357
SGP,Singapore,Asia,South-eastern Asia,H,n,6.0724,0.0002,0.0003,0.0093,0.9901,132.6062
THA,Thailand,Asia,South-eastern Asia,UM,c,71.6199,0.001,0.1559,0.6433,0.1998,15.9279
TLS,Timor-Leste,Asia,South-eastern Asia,LM,c,1.4185,0.6824,0.2927,0.0238,0.0011,3.0449
VNM,Viet Nam,Asia,South-eastern Asia,UM,c,101.5985,0.024,0.1881,0.6265,0.1615,14.9074
AFG,Afghanistan,Asia,Southern Asia,L,n,43.8441,0.6295,0.3268,0.0415,0.0022,3.1622
BGD,Bangladesh,Asia,Southern Asia,LM,c,175.6869,0.1158,0.6201,0.25,0.0141,6.5999
BTN,Bhutan,Asia,Southern Asia,LM,c,0.7967,0.0011,0.0916,0.7047,0.2026,18.1082
IND,India,Asia,Southern Asia,LM,c,1463.8655,0.104,0.717,0.1741,0.0049,6.1416
IRN,Iran,Asia,Southern Asia,UM,c,92.4177,0.0542,0.37,0.5096,0.0663,10.2682
MDV,Maldives,Asia,Southern Asia,UM,c,0.5297,0.0004,0.0716,0.6817,0.2463,18.6916
NPL,Nepal,Asia,Southern Asia,LM,c,29.6181,0.0484,0.5142,0.4152,0.0222,8.5869
PAK,Pakistan,Asia,Southern Asia,LM,c,255.2195,0.3997,0.5015,0.0918,0.007,4.3308
LKA,Sri Lanka,Asia,Southern Asia,UM,c,22.0277,0.0857,0.527,0.3439,0.0434,7.7925
ARM,Armenia,Asia,Western Asia,UM,c,3.0131,0.0296,0.5085,0.4405,0.0213,8.8487
AZE,Azerbaijan,Asia,Western Asia,UM,c,10.264,0.0003,0.0279,0.8182,0.1536,16.6759
BHR,Bahrain,Asia,Western Asia,H,n,1.6222,0.0006,0.0056,0.1135,0.8803,53.6318
CYP,Cyprus,Asia,Western Asia,H,i,1.3708,0.0003,0.0011,0.0689,0.9297,54.5937
GEO,Georgia,Asia,Western Asia,UM,c,3.6987,0.0708,0.4285,0.456,0.0447,9.2169
IRQ,Iraq,Asia,Western Asia,UM,c,47.0208,0.0185,0.3777,0.5574,0.0465,10.4702
ISR,Israel,Asia,Western Asia,H,i,10.1105,0.0076,0.0536,0.2937,0.6452,36.2326
JOR,Jordan,Asia,Western Asia,UM,c,11.5207,0.0079,0.2581,0.6219,0.1121,12.6312
KWT,Kuwait,Asia,Western Asia,H,n,4.979,0.0013,0.0133,0.2304,0.755,39.6708
LBN,Lebanon,Asia,Western Asia,LM,c,5.8494,0.1356,0.4629,0.3794,0.0221,7.8851
OMN,Oman,Asia,Western Asia,H,n,5.4947,0.0026,0.0297,0.3907,0.577,29.9122
QAT,Qatar,Asia,Western Asia,H,i,2.9185,0.0001,0.0002,0.0848,0.9149,72.4278
SAU,Saudi Arabia,Asia,Western Asia,H,n,35.917,0.0007,0.0064,0.1275,0.8655,51.1993
SYR,Syria,Asia,Western Asia,L,c,25.6204,0.4231,0.5263,0.0506,0.0,4.1587
TUR,Türkiye,Asia,Western Asia,UM,i,85.7293,0.0027,0.0453,0.3936,0.5583,29.7152
ARE,United Arab Emirates,Asia,Western Asia,H,i,11.2435,0.0003,0.003,0.0322,0.9645,103.5145
PSE,West Bank and Gaza,Asia,Western Asia,LM,c,5.3819,0.0785,0.3861,0.4741,0.0614,9.8026
YEM,Yemen,Asia,Western Asia,L,c,41.7739,0.8284,0.1528,0.0173,0.0014,2.0487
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

compose(plot, "Asia: Distribution of living standards by country", "Percent of the population living at each standard, 2025",
        "Source: World Bank Poverty and Inequality Platform and income classifications.\n"
        "Note: Bold marks the economy's own income group: low (L), lower-middle (LM), upper-middle (UM) or high (H). The survey measures consumption (c) or income (i); n marks no survey (imputed). Standards are separated by the typicality lines of $3.80, $9.21 and $26.86 a day (2021 PPP). UN subregions.\n"
        "Read more: movingfrontiers.substack.com/world-bank-income-classification-living-standards",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
