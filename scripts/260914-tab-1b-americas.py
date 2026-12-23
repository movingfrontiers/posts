# Table 1b: Distribution of living standards by country, Americas, 2025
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

W, H, M, DPI = 2160, 3660, 150, 200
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
NAME = "260914-tab-1b-americas"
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
ATG,Antigua and Barbuda,Americas,Caribbean,H,n,0.0942,0.0289,0.1225,0.4567,0.3919,21.6159
ABW,Aruba,Americas,Caribbean,H,n,0.108,0.0124,0.0575,0.3252,0.6049,33.1626
BHS,"Bahamas, The",Americas,Caribbean,H,n,0.403,0.0175,0.079,0.3852,0.5182,27.8472
BRB,Barbados,Americas,Caribbean,H,c,0.2826,0.0221,0.1548,0.6305,0.1926,16.3228
BMU,Bermuda,Americas,Caribbean,H,n,0.0646,0.0004,0.0031,0.0693,0.9271,64.6509
VGB,British Virgin Islands,Americas,Caribbean,H,n,0.0397,0.0187,0.0825,0.39,0.5088,27.3348
CYM,Cayman Islands,Americas,Caribbean,H,n,0.0758,0.003,0.0146,0.1157,0.8667,68.2194
CUB,Cuba,Americas,Caribbean,UM,n,10.9372,0.0351,0.1422,0.4716,0.3511,19.7844
CUW,Curaçao,Americas,Caribbean,H,n,0.156,0.0101,0.0468,0.2841,0.6589,37.2845
DMA,Dominica,Americas,Caribbean,UM,n,0.0659,0.1012,0.3016,0.4516,0.1456,11.1949
DOM,Dominican Republic,Americas,Caribbean,UM,i,11.5205,0.0157,0.1475,0.5606,0.2762,17.8463
GRD,Grenada,Americas,Caribbean,UM,c,0.1173,0.0128,0.1979,0.5498,0.2396,14.6804
HTI,Haiti,Americas,Caribbean,LM,c,11.9061,0.6217,0.3166,0.0571,0.0045,3.0699
JAM,Jamaica,Americas,Caribbean,UM,c,2.8371,0.026,0.2157,0.5358,0.2225,15.3625
PRI,Puerto Rico (U.S.),Americas,Caribbean,H,n,3.191,0.0077,0.0366,0.2432,0.7125,42.08
SXM,Sint Maarten (Dutch part),Americas,Caribbean,H,n,0.0439,0.011,0.0506,0.2984,0.6401,35.778
KNA,St. Kitts and Nevis,Americas,Caribbean,H,n,0.0469,0.0318,0.1328,0.4669,0.3685,20.5761
LCA,St. Lucia,Americas,Caribbean,UM,c,0.1801,0.0011,0.0756,0.4377,0.4856,25.7579
MAF,St. Martin (French part),Americas,Caribbean,H,n,0.0249,0.0075,0.0353,0.2343,0.7229,43.3022
VCT,St. Vincent and the Grenadines,Americas,Caribbean,UM,n,0.0999,0.0902,0.2825,0.4652,0.1622,11.921
TTO,Trinidad and Tobago,Americas,Caribbean,H,i,1.3714,0.0003,0.0701,0.3785,0.551,29.4796
TCA,Turks and Caicos Islands,Americas,Caribbean,H,n,0.0469,0.007,0.0329,0.2227,0.7374,44.9138
VIR,Virgin Islands (U.S.),Americas,Caribbean,H,n,0.1035,0.0075,0.0352,0.234,0.7233,43.3384
BLZ,Belize,Americas,Central America,UM,c,0.4229,0.0212,0.1857,0.5524,0.2408,16.0836
CRI,Costa Rica,Americas,Central America,H,i,5.153,0.0126,0.1095,0.4457,0.4322,23.3877
SLV,El Salvador,Americas,Central America,UM,i,6.3655,0.0635,0.2651,0.5308,0.1406,12.447
GTM,Guatemala,Americas,Central America,UM,i,18.6879,0.1347,0.3607,0.4047,0.0999,9.3029
HND,Honduras,Americas,Central America,LM,i,11.0058,0.2029,0.3365,0.3731,0.0875,8.5203
MEX,Mexico,Americas,Central America,UM,i,131.9469,0.0311,0.2275,0.5477,0.1937,14.3157
NIC,Nicaragua,Americas,Central America,LM,i,7.0075,0.0832,0.3625,0.4526,0.1017,10.34
PAN,Panama,Americas,Central America,H,i,4.5712,0.0537,0.1682,0.4251,0.353,19.072
CAN,Canada,Americas,Northern America,H,i,41.6348,0.0028,0.0043,0.0647,0.9282,63.1782
GRL,Greenland,Americas,Northern America,H,n,0.0569,0.0016,0.0219,0.3759,0.6006,30.6385
USA,United States,Americas,Northern America,H,i,341.8079,0.0111,0.0081,0.0813,0.8994,73.2346
ARG,Argentina,Americas,South America,UM,i,45.8514,0.0177,0.1544,0.4823,0.3456,19.7912
BOL,Bolivia,Americas,South America,LM,i,12.5818,0.0368,0.1714,0.5446,0.2472,16.7031
BRA,Brazil,Americas,South America,UM,i,212.8124,0.0491,0.1844,0.4745,0.2921,17.2554
CHL,Chile,Americas,South America,H,i,19.8599,0.0058,0.0518,0.484,0.4585,25.0357
COL,Colombia,Americas,South America,UM,i,53.4256,0.1219,0.287,0.4006,0.1905,11.473
ECU,Ecuador,Americas,South America,UM,i,18.2899,0.0737,0.2743,0.4688,0.1832,12.7165
GUY,Guyana,Americas,South America,H,i,0.836,0.0264,0.0129,0.0795,0.8813,75.4712
PRY,Paraguay,Americas,South America,UM,i,7.0131,0.0328,0.2034,0.5447,0.2191,15.3923
PER,Peru,Americas,South America,UM,i,34.5767,0.082,0.326,0.4936,0.0984,10.8718
SUR,Suriname,Americas,South America,UM,c,0.6398,0.0335,0.1995,0.58,0.1869,14.7777
URY,Uruguay,Americas,South America,H,i,3.3847,0.0035,0.0677,0.4139,0.5148,27.5499
VEN,Venezuela,Americas,South America,LM,i,28.5169,0.0638,0.2238,0.4883,0.2241,14.4734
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

compose(plot, "Americas: Distribution of living standards by country", "Percent of the population living at each standard, 2025",
        "Source: World Bank Poverty and Inequality Platform and income classifications.\n"
        "Note: Bold marks the economy's own income group: low (L), lower-middle (LM), upper-middle (UM) or high (H). The survey measures consumption (c) or income (i); n marks no survey (imputed). Standards are separated by the typicality lines of $3.80, $9.21 and $26.86 a day (2021 PPP). UN subregions.\n"
        "Read more: movingfrontiers.substack.com/world-bank-income-classification-living-standards",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
