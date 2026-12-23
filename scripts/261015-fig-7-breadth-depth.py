# Figure 7: Rate of multidimensional poverty and average intensity of deprivation among the poor
#
# UNDP and OPHI, 2026 global Multidimensional Poverty Index statistical update (October 2026), Table 1, 108 countries. Intensity is
# the average share of weighted indicators in which a poor person is deprived.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2400, 150, 200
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
NAME = "261015-fig-7-breadth-depth"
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

CSV = """\
country,poor_pct,intensity_pct,poor_m,region_group
India,16.39,41.98,237.85,South Asia
Nigeria,48.7,55.15,113.32,Sub-Saharan Africa
Pakistan,38.33,51.72,96.32,South Asia
Ethiopia,68.74,53.33,90.77,Sub-Saharan Africa
DR Congo,67.58,50.91,73.84,Sub-Saharan Africa
China,3.89,41.36,55.14,Other
Tanzania,47.22,46.88,32.37,Sub-Saharan Africa
Uganda,57.17,49.16,28.59,Sub-Saharan Africa
Afghanistan,64.88,55.53,27.67,South Asia
Sudan,52.33,53.4,26.4,Sub-Saharan Africa
Bangladesh,14.94,44.52,25.93,South Asia
Madagascar,68.42,56.41,21.87,Sub-Saharan Africa
Niger,79.89,58.87,21.6,Sub-Saharan Africa
Mozambique,60.67,55.11,21.01,Sub-Saharan Africa
Myanmar,38.32,45.89,20.88,Other
Angola,49.29,54.18,18.67,Sub-Saharan Africa
Chad,84.17,61.42,17.09,Sub-Saharan Africa
Mali,64.4,55.21,15.76,Sub-Saharan Africa
Yemen,37.42,50.2,15.19,Other
Burkina Faso,64.47,53.18,15.18,Sub-Saharan Africa
Kenya,25.35,44.71,14.31,Sub-Saharan Africa
Côte d'Ivoire,42.77,49.15,13.66,Sub-Saharan Africa
Cameroon,43.59,53.24,12.7,Sub-Saharan Africa
Malawi,51.95,46.56,11.25,Sub-Saharan Africa
Burundi,75.1,54.44,10.55,Sub-Saharan Africa
Indonesia,3.62,38.71,10.26,Other
Guinea,66.21,56.37,9.77,Sub-Saharan Africa
Zambia,43.08,47.41,9.18,Sub-Saharan Africa
Ghana,24.8,45.48,8.54,Sub-Saharan Africa
Senegal,45.08,50.18,8.34,Sub-Saharan Africa
Brazil,3.84,42.55,8.14,Other
Benin,55.92,51.77,8.09,Sub-Saharan Africa
Rwanda,48.82,47.31,6.96,Sub-Saharan Africa
Papua New Guinea,56.63,46.49,5.99,Other
Mexico,4.52,38.56,5.92,Other
Guatemala,28.88,46.23,5.32,Other
Sierra Leone,59.22,49.46,5.12,Sub-Saharan Africa
Haiti,41.27,48.36,4.86,Other
Philippines,3.89,40.62,4.5,Other
Zimbabwe,25.8,42.61,4.29,Sub-Saharan Africa
Central African Rep.,80.41,57.37,4.29,Sub-Saharan Africa
Nepal,13.88,40.15,4.12,South Asia
South Africa,6.26,39.78,4.0,Sub-Saharan Africa
Iraq,8.64,37.86,3.98,Other
Togo,37.61,47.75,3.58,Sub-Saharan Africa
Mauritania,58.45,55.95,3.02,Sub-Saharan Africa
Liberia,52.32,49.56,2.94,Sub-Saharan Africa
Cambodia,16.64,42.28,2.94,Other
Colombia,4.85,40.56,2.56,Other
Morocco,6.36,41.98,2.42,Other
Peru,5.87,38.97,2.01,Other
Vietnam,1.92,40.28,1.94,Other
Egypt,1.52,37.0,1.77,Other
Congo,24.27,46.02,1.54,Sub-Saharan Africa
Guinea-Bissau,64.4,52.91,1.42,Sub-Saharan Africa
Lao PDR,17.82,46.28,1.38,Other
Honduras,11.97,42.72,1.3,Other
Gambia,41.71,47.48,1.15,Sub-Saharan Africa
Bolivia,5.85,39.63,0.73,Other
Timor-Leste,48.25,45.91,0.68,Other
Sri Lanka,2.92,38.29,0.67,South Asia
Algeria,1.38,39.17,0.65,Other
Uzbekistan,1.73,35.29,0.63,Other
Lesotho,25.04,42.36,0.59,Sub-Saharan Africa
El Salvador,7.86,41.3,0.5,Other
Botswana,17.22,42.18,0.43,Sub-Saharan Africa
Tajikistan,3.81,37.54,0.4,Other
Ecuador,2.09,37.96,0.38,Other
Thailand,0.49,37.01,0.35,Other
Paraguay,4.5,41.88,0.31,Other
Dominican Republic,2.27,38.76,0.26,Other
Mongolia,7.26,38.75,0.25,Other
Gabon,8.65,42.39,0.22,Sub-Saharan Africa
Argentina,0.43,33.99,0.2,Other
Comoros,19.22,43.86,0.17,Sub-Saharan Africa
Libya,2.0,37.13,0.15,Other
Tunisia,0.98,35.21,0.12,Other
Eswatini,7.9,41.33,0.1,Sub-Saharan Africa
Vanuatu,27.76,42.06,0.09,Other
Jordan,0.78,35.33,0.09,Other
Jamaica,2.78,38.95,0.08,Other
Cuba,0.71,38.06,0.08,Other
Bhutan,9.79,39.42,0.08,South Asia
Kyrgyzstan,0.97,35.19,0.07,Other
Kazakhstan,0.2,34.87,0.04,Other
"Palestine, State of",0.57,34.97,0.03,Other
Costa Rica,0.54,37.12,0.03,Other
Sao Tome and Principe,11.71,40.92,0.03,Sub-Saharan Africa
Kiribati,19.8,40.48,0.03,Other
Albania,0.7,39.06,0.02,Other
Azerbaijan,0.18,37.18,0.02,Other
Suriname,2.85,39.36,0.02,Other
Belize,4.3,39.76,0.02,Other
Turkmenistan,0.23,33.33,0.02,Other
Guyana,1.82,39.29,0.02,Other
Fiji,1.51,38.1,0.01,Other
Samoa,6.29,39.12,0.01,Other
Georgia,0.34,36.59,0.01,Other
Trinidad and Tobago,0.53,38.8,0.01,Other
Montenegro,1.24,39.64,0.01,Other
Serbia,0.11,38.1,0.01,Other
North Macedonia,0.37,38.24,0.01,Other
Armenia,0.19,36.21,0.01,Other
Maldives,0.77,34.38,0.0,South Asia
Seychelles,0.87,34.23,0.0,Sub-Saharan Africa
Tonga,0.87,38.14,0.0,Other
Naoero,6.81,39.77,0.0,Other
Tuvalu,2.11,38.24,0.0,Other
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
from matplotlib.colors import to_rgba
COL = {"Sub-Saharan Africa": RED, "South Asia": NAVY, "Other": GOLD}; K = 12.5                         # square points per million poor people
#          label positions: rate, intensity, alignment
AT = {"India": (24.5, 40.4, "left"), "Nigeria": (48.7, 57.6, "center"), "Pakistan": (34.5, 53.4, "right"), "Ethiopia": (73.6, 53.4, "left"), "DR Congo": (73.0, 50.3, "left"), "China": (3.9, 43.9, "center"), "Afghanistan": (64.9, 58.3, "center"), "Bangladesh": (13.9, 46.4, "center"), "Chad": (82.0, 62.6, "right"),
      "Niger": (77.6, 59.9, "right")}

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True); ax.set_xlim(-0.8, 90); ax.set_ylim(32, 65)
    for r in sorted(ROWS, key=lambda r: -float(r["poor_m"])): ax.scatter(float(r["poor_pct"]), float(r["intensity_pct"]), s=max(float(r["poor_m"]), 0.8) * K, facecolors=to_rgba(COL[r["region_group"]], 0.55), edgecolors="white", linewidths=0.8, zorder=3)
    for n, (x, y, ha) in AT.items(): T(ax, x, y, n, INK, S_VALUE, ha, zorder=5)
    for m, x in ((200, 63), (50, 74), (10, 82)): ax.scatter(x, 39.4, s=m * K, facecolors="none", edgecolors=GREY_TXT, linewidths=2, zorder=4); T(ax, x, 35.2, f"{m}", GREY_TXT, 42 * PX, bold=False)
    T(ax, 72, 43.4, "Millions of poor people", GREY_TXT, 42 * PX, bold=False); ax.set_yticks(range(35, 66, 5)); ax.set_xticks(range(0, 81, 20))
    AX = dict(fontfamily=ARIAL, fontweight="bold", fontsize=46 * PX, color=INK); ax.set_xlabel("Percent of the population that is poor", labelpad=16, **AX); ax.set_ylabel("Average intensity among the poor, percent", labelpad=14, **AX)
    key(ax, [("Sub-Saharan Africa", RED, "o"), ("South Asia", NAVY, "o"), ("Other regions", GOLD, "o")], y=1.025)

compose(plot, "Where multidimensional poverty is the deepest it is also the broadest", "Rate and intensity of multidimensional poverty, 108 countries, 2026",
        "Source: UNDP and OPHI, global Multidimensional Poverty Index 2026.\n"
        "Note: Intensity is the average share of weighted indicators in which a poor person is deprived: a third is the threshold for being poor, a half for severe poverty. Labels mark the eight countries with the most poor people and the two with the highest intensity.\n"
        "Read more: movingfrontiers.substack.com/global-poverty-is-rising-again",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
