# Table 4: Typicality lines and label fit after scaling up the top decile of every economy, 2025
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

W, H, M, DPI = 2160, 1620, 150, 200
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
NAME = "260914-tab-4-missing-rich"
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
correction,mean_uplift,line_L_LM,line_LM_UM,line_UM_H,label_fits,poorer,richer,richer_millions
none (baseline),0.0,3.8,9.21,26.86,0.6104,0.2186,0.171,1404.0
top decile up to x1.25,0.0423,3.79,9.1,26.74,0.6092,0.2157,0.1752,1438.0
top decile up to x1.5,0.0847,3.78,9.04,26.64,0.6083,0.214,0.1778,1460.0
top decile up to x2,0.1694,3.77,8.98,26.51,0.6072,0.212,0.1808,1485.0
top decile up to x3,0.3387,3.77,8.93,26.35,0.6058,0.2103,0.1838,1509.0
"""
ROWS = list(csv.DictReader(CSV.splitlines())); usd = lambda r, *c: [f"{float(r[k]):.2f}" for k in c]; pct = lambda r, *c: [f"{100 * float(r[k]):.1f}" for k in c]
LN, SH = ("line_L_LM", "line_LM_UM", "line_UM_H"), ("label_fits", "poorer", "richer")

def plot(fig):
    rows = [["None (baseline)" if r["correction"].startswith("none") else "Up to " + r["correction"].split("x")[-1] + " times", "–" if float(r["mean_uplift"]) == 0 else f"+{100 * float(r['mean_uplift']):.0f}%", *usd(r, *LN), *pct(r, *SH), f"{float(r['richer_millions']):,.0f}"] for r in ROWS]
    grid(fig, [27, 11, 10, 11, 11, 9, 11, 11, 13], "lrrrrrrrr", ["Top decile\nscaled", "Group\nmeans", "L/LM", "LM/UM", "UM/H", "Fits", "Poorer", "Richer", "Richer,\nmillion"], rows, size=41, hsize=39, pad=10,
         spans=[(2, 4, "Lines, dollars a day"), (5, 7, "Percent of people")], style=lambda i, j, s: dict(fontweight="bold") if i == 0 else None)

compose(plot, "Correcting for the missing rich adds to the richer-than-label count", "Typicality lines and fit of the income label, 2025",
        "Source: World Bank Poverty and Inequality Platform and income classifications.\n"
        "Note: L, LM, UM and H are low, lower-middle, upper-middle and high income. Welfare is scaled up by a factor that rises from one at the 90th percentile to the value shown at the 100th. The gap between surveys and national accounts attributed to the missing rich is about 10 to 20 percent.\n"
        "Read more: movingfrontiers.substack.com/world-bank-income-classification-living-standards",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
