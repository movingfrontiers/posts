# Figure 10: How country income groups fill up
#
# Frozen vintage, nothing is read from disk or the network. World Bank OGHIST (July 2026) and WDI population; UN World Population
# Prospects 2024, medium variant, from 2026. Each economy belongs to one ribbon per panel, from its group at the start of the panel to its
# group at the end. A ribbon leaves the left bar at the population its members had in that year and arrives wider by their growth.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2910, 150, 200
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
NAME = "260810-fig-10-groups-fill"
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

from matplotlib.colors import LinearSegmentedColormap
CSV = """\
row_type,panel,year,group,origin,destination,economies,chart_label,labelled_on_chart,largest_member,population_bn,share_of_classified_pct,start_population_bn,growth_total_bn,growth_before_reclassification_bn,growth_after_reclassification_bn,end_population_bn,population_at_reclassification_bn,notes
bar,,2000,LIC,,,,,,,2.5316,41.2,,,,,,,
bar,,2000,MIC,,,,,,,2.7086,44.1,,,,,,,
bar,,2000,HIC,,,,,,,0.9045,14.7,,,,,,,
bar,,2025,LIC,,,,,,,0.7675,9.3,,,,,,,
bar,,2025,MIC,,,,,,,6.0242,73.3,,,,,,,
bar,,2025,HIC,,,,,,,1.4235,17.3,,,,,,,
bar,,2050,LIC,,,,,,,0.651,6.7,,,,,,,
bar,,2050,MIC,,,,,,,5.4029,56.0,,,,,,,
bar,,2050,HIC,,,,,,,3.5949,37.3,,,,,,,
ribbon,2000-2025,,,LIC,LIC,23,23 stay LIC,yes,Ethiopia,,,0.3623,0.3796,,,0.7419,,growth includes economies entering the classification
ribbon,2000-2025,,,LIC,MIC,40,INDIA + 39 -> MIC,yes,India,,,2.1693,0.9747,0.3457,0.6291,3.1441,2.515,
ribbon,2000-2025,,,MIC,LIC,1,SYRIA -> LIC,no,Syria,,,0.0166,0.009,0.0026,0.0064,0.0256,0.0192,
ribbon,2000-2025,,,MIC,MIC,61,61 stay MIC,yes,China,,,2.3409,0.5392,,,2.8801,,growth includes economies entering the classification
ribbon,2000-2025,,,MIC,HIC,28,RUSSIA + 27 -> HIC,yes,Russia,,,0.3511,0.0246,-0.0018,0.0264,0.3757,0.3493,
ribbon,2000-2025,,,HIC,HIC,52,52 stay HIC,yes,United States,,,0.9045,0.1433,,,1.0478,,growth includes economies entering the classification
ribbon,2025-2050,,,LIC,LIC,16,16 stay LIC,yes,Sudan,,,0.3932,0.2579,,,0.651,,
ribbon,2025-2050,,,LIC,MIC,9,ETHIOPIA + 8 -> MIC,yes,Ethiopia,,,0.3743,0.2772,0.0876,0.1896,0.6515,0.4619,
ribbon,2025-2050,,,MIC,MIC,69,69 stay MIC,yes,India,,,3.7712,0.9802,,,4.7514,,
ribbon,2025-2050,,,MIC,HIC,37,CHINA + 36 -> HIC,yes,China,,,2.253,-0.0962,0.0296,-0.1258,2.1568,2.2826,
ribbon,2025-2050,,,HIC,HIC,87,87 stay HIC,yes,United States,,,1.4235,0.0146,,,1.4381,,
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
ORDER = ["HIC", "MIC", "LIC"]; COL = {"LIC": RED, "MIC": ORANGE, "HIC": NAVY}
YEARS = [2000, 2025, 2050]; COLW = 0.17; GAP = 0.32          # width of a column and space between groups, billions
SIZE = {(int(r["year"]), r["group"]): float(r["population_bn"]) for r in ROWS if r["row_type"] == "bar"}
RIB = [dict(t0=int(r["panel"][:4]), o=r["origin"], d=r["destination"], n=int(r["economies"]), big=r["largest_member"], show=r["labelled_on_chart"] == "yes",
            start=float(r["start_population_bn"]), end=float(r["end_population_bn"]), growth=float(r["growth_total_bn"]),
            before=r["growth_before_reclassification_bn"], after=r["growth_after_reclassification_bn"]) for r in ROWS if r["row_type"] == "ribbon"]
BASE = {}
for y in YEARS:
    cur = 0.0
    for g in ORDER[::-1]:
        BASE[y, g] = cur; cur += SIZE[y, g] + GAP
TOP = BASE[2050, "HIC"] + SIZE[2050, "HIC"]
for y0 in YEARS[:2]:                                         # place each ribbon in the bars it leaves and reaches
    for g in ORDER:
        y = BASE[y0, g] + SIZE[y0, g]
        for r in sorted((r for r in RIB if r["t0"] == y0 and r["o"] == g), key=lambda r: ORDER.index(r["d"])):
            r["a1"], y = y, y - r["start"]; r["a0"] = y
        assert abs(y - BASE[y0, g]) < 2e-3, "the flows out of a bar add up to it"
        y = BASE[y0 + 25, g] + SIZE[y0 + 25, g]
        for r in sorted((r for r in RIB if r["t0"] == y0 and r["d"] == g), key=lambda r: ORDER.index(r["o"])):
            r["b1"], y = y, y - r["end"]; r["b0"] = y
        assert abs(y - BASE[y0 + 25, g]) < 2e-3, "the flows into a bar add up to it"

NUDGE = {(2000, "HIC", "HIC"): 0.10, (2000, "MIC", "HIC"): -0.06, (2025, "LIC", "MIC"): 0.12, (2025, "LIC", "LIC"): -0.10}      # labels moved clear of each other

def num(v):
    v = round(float(v), 2)
    return ("+ " if v >= 0 else "− ") + f"{abs(v):.2f}"

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax)
    s = np.linspace(0, 1, 120); ease = 3 * s ** 2 - 2 * s ** 3
    for r in RIB:
        k = YEARS.index(r["t0"]); x = k + COLW / 2 + (1 - COLW) * s
        lo = r["a0"] + (r["b0"] - r["a0"]) * ease; hi = r["a1"] + (r["b1"] - r["a1"]) * ease
        mid = r["a1"] + (r["b0"] + min(r["start"], r["end"]) - r["a1"]) * ease           # top of the starting population
        cm = LinearSegmentedColormap.from_list("g", [COL[r["o"]], COL[r["d"]]])
        z = 3 if r["o"] != r["d"] else 2
        ax.pcolormesh(np.vstack([x, x]), np.vstack([lo, mid]), np.vstack([s, s]), shading="gouraud", cmap=cm, zorder=z)
        ax.fill_between(x, mid, hi, color=COL[r["d"]], alpha=0.35, lw=0, zorder=z)
        if r["show"]:
            stay = r["o"] == r["d"]
            t = f"{r['n']} stay {r['d']}\n{r['start']:.2f} {num(r['growth'])}" if stay else \
                f"{r['big']} + {r['n'] - 1} to {r['d']}\n{r['start']:.2f} {num(r['before'])} before {num(r['after'])} after"
            T(ax, k + 0.5, (r["a0"] + r["a1"] + r["b0"] + r["b1"]) / 4 + NUDGE.get((r["t0"], r["o"], r["d"]), 0), t, INK, 38 * PX, linespacing=1.05,
              zorder=8, bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none", alpha=0.92))
    for (y, g), v in SIZE.items():
        k = YEARS.index(y)
        ax.add_patch(plt.Rectangle((k - COLW / 2, BASE[y, g]), COLW, v, facecolor=COL[g], edgecolor="white", lw=1.2, zorder=5))
        T(ax, k, BASE[y, g] + v / 2, f"{v:.2f}", "white", S_HEAD, zorder=6)
    ax.set_xlim(-COLW / 2, 2 + COLW / 2); ax.set_ylim(-0.12, TOP)
    ax.set_xticks(range(3)); ax.set_xticklabels(["2000\n ", "2025\n ", "2050\nprojected"])
    key(ax, [("Low income (LIC)", RED, "s"), ("Middle income (MIC)", ORANGE, "s"), ("High income (HIC)", NAVY, "s")], y=1.035)

compose(plot, "How country income groups fill up",
        "Billions of people: at the start (solid) and 25-year growth (pale)",
        "Source: World Bank OGHIST and WDI, July 2026 release; UN World Population Prospects 2024, from 2026.\n"
        "Note: Labels give the starting population and its growth; for groups that move, growth before and after reclassification. China's "
        "population shrinks after it arrives in high income. Syria moved from middle to low income.\n"
        "movingfrontiers.substack.com/retire-the-middle-income-trap",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
