# Figure 6: The 2025 thresholds in dollars
#
# Frozen vintage, nothing is read from disk or the network. World Bank OGHIST thresholds (FY27) and WDI, 13 July 2026: for each income
# group the lowest, most populous and highest classified member with reported data.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2274, 150, 200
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
NAME = "260821-fig-6-lines-dollars"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
record_type,income_group,group_code,economy,gni_per_capita_atlas_usd,data_year,role,threshold_lower_usd,threshold_upper_usd,axis_scale,classification_year,source
threshold,Low income,L,,,,,0,1175,linear,2025,World Bank OGHIST thresholds (FY27); Schellekens 2026
threshold,Lower-middle income,LM,,,,,1176,4635,linear,2025,World Bank OGHIST thresholds (FY27); Schellekens 2026
threshold,Upper-middle income,UM,,,,,4636,14375,linear,2025,World Bank OGHIST thresholds (FY27); Schellekens 2026
threshold,High income,H,,,,,14375,no upper bound,linear,2025,World Bank OGHIST thresholds (FY27); Schellekens 2026
member,Low income,L,Burundi,240,2025,lowest,,,linear,2025,"World Bank WDI (13 July 2026), GNI per capita, Atlas method; Schellekens 2026"
member,Low income,L,Ethiopia,1110,2025,most populous,,,linear,2025,"World Bank WDI (13 July 2026), GNI per capita, Atlas method; Schellekens 2026"
member,Low income,L,Rwanda,1150,2025,highest,,,linear,2025,"World Bank WDI (13 July 2026), GNI per capita, Atlas method; Schellekens 2026"
member,Lower-middle income,LM,Zambia,1200,2025,lowest,,,linear,2025,"World Bank WDI (13 July 2026), GNI per capita, Atlas method; Schellekens 2026"
member,Lower-middle income,LM,India,2760,2025,most populous,,,linear,2025,"World Bank WDI (13 July 2026), GNI per capita, Atlas method; Schellekens 2026"
member,Lower-middle income,LM,Bolivia,4420,2025,highest,,,linear,2025,"World Bank WDI (13 July 2026), GNI per capita, Atlas method; Schellekens 2026"
member,Upper-middle income,UM,Iran,4650,2025,lowest,,,linear,2025,"World Bank WDI (13 July 2026), GNI per capita, Atlas method; Schellekens 2026"
member,Upper-middle income,UM,China,14230,2025,most populous and highest,,,linear,2025,"World Bank WDI (13 July 2026), GNI per capita, Atlas method; Schellekens 2026"
member,High income,H,Argentina,14650,2025,lowest,,,linear,2025,"World Bank WDI (13 July 2026), GNI per capita, Atlas method; Schellekens 2026"
member,High income,H,USA,88810,2025,most populous,,,linear,2025,"World Bank WDI (13 July 2026), GNI per capita, Atlas method; Schellekens 2026"
member,High income,H,Bermuda,139370,2024,highest,,,linear,2025,"World Bank WDI (13 July 2026), GNI per capita, Atlas method; Schellekens 2026"
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
GROUPS = [("H", "High income", NAVY, NAVY), ("UM", "Upper-middle income", GREEN, GREEN), ("LM", "Lower-middle income", ORANGE, "#B8860B"), ("L", "Low income", RED, RED)]
EDGE = {"L": (0, 1175), "LM": (1175, 4635), "UM": (4635, 14375), "H": (14375, 143500)}
MEM = {g: [(r["economy"], float(r["gni_per_capita_atlas_usd"])) for r in ROWS if r["record_type"] == "member" and r["group_code"] == g] for g, *_ in GROUPS}

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax)
    for k, (g, name, col, tc) in enumerate(GROUPS):
        y = 3 - k; lo, hi = EDGE[g]
        ax.barh(y, hi - lo, 0.52, left=lo, color=col, lw=0, zorder=3)
        if g == "H":                                          # the fading end: no upper bound
            for x, w in ((145000, 2600), (149500, 1900), (153700, 1200), (157500, 700)):
                ax.barh(y, w, 0.52, left=x, color=col, lw=0, zorder=3)
            T(ax, (lo + hi) / 2, y, name, "white", 62 * PX, va="center_baseline")
            for n, v in MEM[g]:
                ax.plot([v, v], [y + 0.26, y + 0.36], color=INK, lw=1.8)
                T(ax, v, y + 0.39, f"{n}\n${v:,.0f}", LABEL, 44 * PX, "left" if n == "Argentina" else "right" if n == "Bermuda" else "center", "bottom", linespacing=1.0)
        else:
            T(ax, hi + 1600, y + 0.13, name, tc, 62 * PX, "left", "center")
            T(ax, hi + 1600, y - 0.17, ", ".join(f"{n} ${v:,.0f}" for n, v in MEM[g]), LABEL, 44 * PX, "left", "center", bold=False)
    ax.set_xlim(0, 159000); ax.set_ylim(-0.6, 3.95); ax.set_xticks(range(0, 150001, 25000)); ax.set_xticklabels([f"{v:,}" for v in range(0, 150001, 25000)])

compose(plot, "The 2025 thresholds in dollars", "GNI per capita, US dollars (Atlas method), linear scale",
        "Source: World Bank OGHIST and WDI, July 2026 release.\n"
        "Note: The lines are at $1,175, $4,635 and $14,375. For each group the figure names the lowest, the most populous and the highest member with "
        "reported data; China is both the most populous and the highest in its group. Bermuda's value is for 2024.\n"
        "movingfrontiers.substack.com/the-world-turns-rich-this-year",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
