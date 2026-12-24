# Table 2: Pooled regression results, four specifications
#
# Pooled OLS with year fixed effects on the panel in this folder; dependent variable: net FDI inflows, percent of GDP, winsorised at the 1st
# and 99th percentiles. Standard errors clustered by country.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 3110, 150, 200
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
NAME = "260906-tab-2-regression"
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

SPEC = ["(1)\nBaseline\n1996 to 2024", "(2)\n+ War\n1996 to 2024", "(3)\n+ Conflict\n1996 to 2024", "(4)\nPost-war\n2010 to 2024"]
#        variable: (coefficient, standard error, stars) for each specification, None where it does not enter
COEF = [("Log GDP", (-0.304, 0.146, "**"), (-0.308, 0.147, "**"), (-0.331, 0.144, "**"), (-0.268, 0.211, "")),
        ("Log GDP per capita", (-0.430, 0.442, ""), (-0.424, 0.444, ""), (-0.367, 0.426, ""), (-0.661, 0.681, "")),
        ("GDP growth (%)", (0.105, 0.041, "**"), (0.105, 0.041, "**"), (0.102, 0.040, "**"), (0.057, 0.045, "")),
        ("Trade openness (% GDP)", (0.033, 0.009, "***"), (0.033, 0.009, "***"), (0.033, 0.009, "***"), (0.033, 0.014, "**")),
        ("Inflation, CPI (%)", (0.004, 0.004, ""), (0.004, 0.004, ""), (0.004, 0.004, ""), (0.001, 0.004, "")),
        ("Log market potential", (-0.020, 0.520, ""), (-0.030, 0.521, ""), (-0.038, 0.525, ""), (-1.334, 0.766, "*")),
        ("Government effectiveness", (0.699, 0.334, "**"), (0.703, 0.334, "**"), (0.743, 0.341, "**"), (0.686, 0.409, "*")),
        ("War-intensity conflict", None, (0.280, 0.374, ""), (0.356, 0.554, ""), None),
        ("Log battle deaths", None, None, (-0.046, 0.080, ""), None),
        ("Years since conflict", None, None, (-0.016, 0.020, ""), None),
        ("Sri Lanka\n(conditional FDI gap)", (-1.847, 0.204, "***"), (-1.930, 0.220, "***"), (-2.092, 0.331, "***"), (-1.058, 0.335, "***"))]
STAT = [("Observations", "3,097", "3,097", "3,097", "1,829"), ("Countries", "130", "130", "130", "128"), ("Sri Lanka observations", "21", "21", "21", "10"),
        ("R²", "0.148", "0.148", "0.149", "0.131"), ("Adjusted R²", "0.139", "0.138", "0.139", "0.120"), ("RMSE", "4.024", "4.024", "4.023", "3.904"),
        ("F (cluster-robust)", "24.98***", "22.56***", "19.84***", "14.30***"), ("Year fixed effects", "Yes", "Yes", "Yes", "Yes")]
SIG = {"**", "***"}

def cell(c): return "–" if c is None else f"{c[0]:.3f}{c[2]}\n({c[1]:.3f})".replace("-", "−")

def style(i, j, s):
    if i == len(COEF) - 1: return dict(color=RED, fontweight="bold")
    if i < len(COEF): return dict(fontweight="bold") if j and COEF[i][j] and COEF[i][j][2] in SIG else None
    return dict(color=GREY_TXT, fontsize=40 * PX)

def plot(fig):
    rows = [[c[0]] + [cell(v) for v in c[1:]] for c in COEF] + [list(s) for s in STAT]
    grid(fig, [33, 17, 17, 17, 17], "lrrrr", ["Variable"] + SPEC, rows, size=42, style=style, weights=[1.62] * len(COEF) + [0.9] * len(STAT), rules=(len(COEF) - 2, len(COEF) - 1))

compose(plot, "Pooled regression results, four specifications", "Dependent variable: net FDI inflows, percent of GDP",
        "Source: World Bank WDI and Worldwide Governance Indicators; CEPII GeoDist; UCDP/PRIO Armed Conflict Dataset v26.1.\n"
        "Note: Pooled OLS with year fixed effects; standard errors, clustered by country, in parentheses. FDI is winsorised at the 1st and 99th "
        "percentiles. The Sri Lanka coefficient is the shortfall against the cross-country benchmark, in percentage points of GDP. *** p < 0.01, ** p < "
        "0.05, * p < 0.10.\n"
        "Read more: movingfrontiers.substack.com/sri-lankas-opportunity",
        os.path.join(HERE, NAME + ".png"))
head = ["variable"] + [f"{k}_{s}" for k in ("coef", "se", "stars") for s in (1, 2, 3, 4)]
rows = [[c[0].split("\n")[0]] + [v[k] if v else "" for k in range(3) for v in c[1:]] for c in COEF]
write_csv(os.path.join(HERE, NAME + ".csv"), head, rows + [list(s) + [""] * 8 for s in STAT])
