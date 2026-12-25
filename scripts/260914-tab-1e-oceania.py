# Table 1e: Distribution of living standards by country, Oceania, 2025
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

W, H, M, DPI = 2160, 2480, 150, 200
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
NAME = "260914-tab-1e-oceania"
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
AUS,Australia,Oceania,Australia and New Zealand,H,i,27.4463,0.0094,0.0051,0.0612,0.9243,63.843
NZL,New Zealand,Oceania,Australia and New Zealand,H,n,5.3228,0.0009,0.009,0.1707,0.8193,45.3514
FJI,Fiji,Oceania,Melanesia,UM,c,0.9332,0.0904,0.5468,0.3474,0.0154,7.6975
NCL,New Caledonia,Oceania,Melanesia,H,n,0.2953,0.0022,0.025,0.3553,0.6176,31.6954
PNG,Papua New Guinea,Oceania,Melanesia,LM,c,10.7628,0.5535,0.3572,0.0846,0.0047,3.4086
SLB,Solomon Islands,Oceania,Melanesia,LM,c,0.8386,0.6369,0.3087,0.0513,0.0031,3.0763
VUT,Vanuatu,Oceania,Melanesia,LM,c,0.3352,0.3567,0.5264,0.1138,0.0032,4.8078
GUM,Guam,Oceania,Micronesia,H,n,0.169,0.0014,0.0165,0.2699,0.7122,36.7257
KIR,Kiribati,Oceania,Micronesia,LM,c,0.1365,0.0264,0.5734,0.3922,0.0079,8.2979
MHL,Marshall Islands,Oceania,Micronesia,UM,c,0.0363,0.0342,0.3078,0.552,0.106,11.6423
FSM,"Micronesia, Fed. Sts.",Oceania,Micronesia,UM,c,0.1137,0.353,0.4519,0.1849,0.0102,4.8725
NRU,Nauru,Oceania,Micronesia,H,c,0.012,0.1114,0.5318,0.3355,0.0214,7.2768
MNP,Northern Mariana Islands,Oceania,Micronesia,H,n,0.0435,0.001,0.0097,0.1824,0.8069,44.0163
PLW,Palau,Oceania,Micronesia,H,n,0.0177,0.0262,0.2312,0.6264,0.1162,13.2988
ASM,American Samoa,Oceania,Polynesia,H,n,0.046,0.0023,0.0263,0.3662,0.6052,31.1322
PYF,French Polynesia,Oceania,Polynesia,H,n,0.2825,0.0013,0.0141,0.2422,0.7424,38.7097
WSM,Samoa,Oceania,Polynesia,UM,c,0.2193,0.0506,0.4058,0.4632,0.0803,9.8205
TON,Tonga,Oceania,Polynesia,UM,c,0.1037,0.0091,0.2575,0.6741,0.0593,12.2272
TUV,Tuvalu,Oceania,Polynesia,UM,c,0.0095,0.046,0.3747,0.4968,0.0825,10.522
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

compose(plot, "Oceania: Distribution of living standards by country", "Percent of the population living at each standard, 2025",
        "Source: World Bank Poverty and Inequality Platform and income classifications.\n"
        "Note: Bold marks the economy's own income group: low (L), lower-middle (LM), upper-middle (UM) or high (H). The survey measures consumption (c) or income (i); n marks no survey (imputed). Standards are separated by the typicality lines of $3.80, $9.21 and $26.86 a day (2021 PPP). UN subregions.\n"
        "Read more: movingfrontiers.substack.com/world-bank-income-classification-living-standards",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
