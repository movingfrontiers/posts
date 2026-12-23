# Table 7: Lines and label fit when the GNI thresholds are translated into daily welfare, 2025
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

W, H, M, DPI = 2160, 2160, 150, 200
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
NAME = "260914-tab-7-translation"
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
variant,n_line1,n_line2,n_line3,line_L_LM,line_LM_UM,line_UM_H,label_fits,poorer,richer
"mean welfare, window x1.25",13,23,17,4.94,10.99,27.33,0.5558,0.3112,0.133
"mean welfare, window x1.5",22,38,27,5.02,11.82,27.32,0.5453,0.3298,0.1249
"mean welfare, window x2*",35,60,50,4.74,11.01,26.19,0.5621,0.2981,0.1397
"mean welfare, window x3",50,87,81,4.41,10.99,26.44,0.5771,0.2811,0.1418
"mean welfare, window x4",64,104,101,4.32,11.04,27.32,0.5832,0.2786,0.1382
"median welfare, window x1.25",13,23,17,3.74,8.53,20.75,0.5858,0.1907,0.2235
"median welfare, window x1.5",22,38,27,3.98,8.54,20.75,0.5776,0.2021,0.2203
"median welfare, window x2",35,60,50,3.65,8.41,20.81,0.5889,0.184,0.2271
"median welfare, window x3",50,87,81,3.41,8.29,20.88,0.5959,0.1713,0.2329
"median welfare, window x4",64,104,101,3.3,8.42,20.93,0.5996,0.1695,0.231
"typicality, for comparison",0,0,0,3.8,9.21,26.86,0.6104,0.2186,0.171
"""
ROWS = list(csv.DictReader(CSV.splitlines())); usd = lambda r, *c: [f"{float(r[k]):.2f}" for k in c]; pct = lambda r, *c: [f"{100 * float(r[k]):.1f}" for k in c]
LN, SH = ("line_L_LM", "line_LM_UM", "line_UM_H"), ("label_fits", "poorer", "richer")

def plot(fig):
    rows = []
    for r in ROWS:
        t = r["variant"]; n = [r["n_line1"], r["n_line2"], r["n_line3"]] if r["n_line1"] != "0" else ["–"] * 3
        rows.append([t.replace(" welfare, window x", ", ").replace("*", " (baseline)").capitalize() if "window" in t else "Typicality lines", *n, *usd(r, *LN), *pct(r, *SH)])
    def style(i, j, s): return dict(color=NAVY, fontweight="bold") if i == len(rows) - 1 else dict(fontweight="bold") if "baseline" in rows[i][0] else None
    grid(fig, [31, 8, 10, 9, 10, 11, 11, 9, 12, 12], "lrrrrrrrrr", ["Welfare measure\nand window", "L/LM", "LM/UM", "UM/H", "L/LM", "LM/UM", "UM/H", "Fits", "Poorer", "Richer"], rows, size=41, hsize=39, pad=9, style=style, rules=(9,),
         spans=[(1, 3, "Economies"), (4, 6, "Lines, dollars a day"), (7, 9, "Percent of people")])

compose(plot, "Converting the thresholds instead: every step is a choice", "Lines and label fit when GNI thresholds are translated into welfare, 2025",
        "Source: World Bank Poverty and Inequality Platform and income classifications.\n"
        "Note: L, LM, UM and H are low, lower-middle, upper-middle and high income. A line is the threshold times the median ratio of welfare to GNI per capita among the survey economies whose GNI lies within the window: a factor of 1.25 to 4 on either side. Economies is the number that set each line.\n"
        "Read more: movingfrontiers.substack.com/world-bank-income-classification-living-standards",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
