# Figure 1: The World Bank's country income classification on a linear and a logarithmic scale
#
# Frozen vintage, nothing is read from disk or the network.
#   Income groups (FY27) and thresholds: World Bank OGHIST, 1 July 2026.
#   GNI per capita 2025 (Atlas method, current US$) and population 2025: World Bank WDI, July 2026 release.
# Row order matters: the seeded sideways positions map to it. Bermuda's income is its 2024 value, the latest reported.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2600, 150, 200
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
NAME = "260802-fig-1-linear-log"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

import matplotlib.patheffects as pe
from matplotlib.colors import to_rgba
CSV = """\
economy,gni_per_capita_usd_atlas_2025,population_millions_2025,income_group_fy27,shown_in_linear_panel
Bermuda,139370,0.065,High income,False
Liechtenstein,116380,0.041,High income,False
Switzerland,110330,9.092,High income,False
Norway,97310,5.611,High income,False
Luxembourg,95720,0.687,High income,False
Iceland,89220,0.392,High income,True
United States,88810,341.785,High income,True
Ireland,87360,5.484,High income,True
Isle of Man,87030,0.084,High income,True
Cayman Islands,81920,0.076,High income,True
Singapore,81760,6.111,High income,True
Denmark,77190,6.009,High income,True
Qatar,74330,2.972,High income,True
Faeroe Islands,73120,0.055,High income,True
"Macao SAR, China",69920,0.686,High income,True
Netherlands,68530,18.088,High income,True
Australia,64120,27.614,High income,True
Sweden,63010,10.597,High income,True
"Hong Kong SAR, China",62500,7.499,High income,True
Austria,60360,9.208,High income,True
Germany,60200,83.491,High income,True
Belgium,59500,11.942,High income,True
Canada,56420,41.652,High income,True
Israel,56180,10.123,High income,True
Finland,55250,5.646,High income,True
United Kingdom,54550,69.487,High income,True
San Marino,53910,0.034,High income,True
Andorra,53230,0.083,High income,True
United Arab Emirates,51550,11.513,High income,True
France,48630,68.72,High income,True
New Zealand,46630,5.325,High income,True
Italy,42080,58.916,High income,True
Malta,41440,0.58,High income,True
Kuwait,41110,4.865,High income,True
Sint Maarten (Dutch part),38950,0.044,High income,True
Japan,38340,123.367,High income,True
"Korea, Rep.",37880,51.685,High income,True
Spain,37120,49.355,High income,True
"Bahamas, The",37020,0.403,High income,True
Turks and Caicos Islands,36760,0.047,High income,True
Cyprus,36110,1.371,High income,True
Saudi Arabia,36070,36.974,High income,True
Slovenia,35520,2.131,High income,True
Aruba,35200,0.109,High income,True
Greenland,34800,0.057,High income,True
Brunei Darussalam,34790,0.466,High income,True
Czechia,32960,10.887,High income,True
Estonia,32310,1.366,High income,True
Lithuania,30500,2.889,High income,True
New Caledonia,30070,0.295,High income,True
Portugal,29930,10.805,High income,True
Bahrain,28790,1.6,High income,True
Guyana,28470,0.836,High income,True
Puerto Rico (U.S.),27320,3.185,High income,True
Barbados,27080,0.283,High income,True
Slovak Republic,26410,5.414,High income,True
Poland,25520,36.436,High income,True
Greece,25360,10.414,High income,True
Croatia,25360,3.876,High income,True
Latvia,24980,1.848,High income,True
St. Kitts and Nevis,24530,0.047,High income,True
French Polynesia,24100,0.282,High income,True
Uruguay,24020,3.385,High income,True
Hungary,23850,9.514,High income,True
Antigua and Barbuda,23790,0.094,High income,True
Curaçao,22570,0.156,High income,True
Nauru,20690,0.012,High income,True
Romania,20190,19.02,High income,True
Palau,19890,0.018,High income,True
Oman,19520,5.495,High income,True
Seychelles,19200,0.123,High income,True
Panama,19140,4.571,High income,True
Trinidad and Tobago,18550,1.368,High income,True
Costa Rica,17930,5.153,High income,True
Bulgaria,17780,6.433,High income,True
Chile,16960,19.86,High income,True
Türkiye,16300,85.879,Upper middle income,True
Russian Federation,15960,143.513,High income,True
Argentina,14650,45.851,Upper middle income,True
China,14230,1406.585,Upper middle income,True
Montenegro,14150,0.623,Upper middle income,True
Mauritius,14040,1.244,Upper middle income,True
Kazakhstan,13740,20.844,Upper middle income,True
Mexico,13730,131.947,Upper middle income,True
Serbia,13480,6.549,Upper middle income,True
St. Lucia,13410,0.18,Upper middle income,True
Maldives,12950,0.53,Upper middle income,True
Malaysia,12380,35.978,Upper middle income,True
Albania,12060,2.35,Upper middle income,True
St. Vincent and the Grenadines,12000,0.1,Upper middle income,True
Grenada,11660,0.117,Upper middle income,True
Dominica,10690,0.066,Upper middle income,True
Dominican Republic,10620,11.52,Upper middle income,True
Brazil,10550,212.812,Upper middle income,True
Bosnia and Herzegovina,9940,3.14,Upper middle income,True
Tuvalu,9780,0.009,Upper middle income,True
Marshall Islands,9710,0.036,Upper middle income,True
North Macedonia,9490,1.821,Upper middle income,True
Belarus,9160,9.086,Upper middle income,True
Armenia,9020,3.087,Upper middle income,True
Cuba,9010,10.937,Upper middle income,True
Georgia,8990,3.936,Upper middle income,True
Peru,8430,34.577,Upper middle income,True
Gabon,8090,2.593,Upper middle income,True
Moldova,8050,2.361,Upper middle income,True
Colombia,7900,53.426,Upper middle income,True
Jamaica,7790,2.837,Upper middle income,True
Kosovo,7760,1.577,Upper middle income,True
Thailand,7690,71.62,Upper middle income,True
Belize,7530,0.423,Upper middle income,True
Botswana,7390,2.562,Upper middle income,True
Azerbaijan,7360,10.247,Upper middle income,True
Libya,7250,7.459,Upper middle income,True
Ecuador,6890,18.29,Upper middle income,True
Tonga,6840,0.104,Upper middle income,True
Paraguay,6750,7.013,Upper middle income,True
Guatemala,6360,18.688,Upper middle income,True
Turkmenistan,6340,7.619,Upper middle income,True
South Africa,6270,64.747,Upper middle income,True
Fiji,6230,0.933,Upper middle income,True
Mongolia,6210,3.569,Upper middle income,True
Suriname,6140,0.64,Upper middle income,True
Equatorial Guinea,5890,1.938,Upper middle income,True
Algeria,5850,47.435,Upper middle income,True
Iraq,5690,47.021,Upper middle income,True
Samoa,5640,0.219,Upper middle income,True
Cabo Verde,5590,0.527,Upper middle income,True
Ukraine,5510,38.98,Upper middle income,True
El Salvador,5410,6.366,Upper middle income,True
Jordan,5260,11.521,Upper middle income,True
Indonesia,5120,285.721,Upper middle income,True
Viet Nam,4970,101.599,Upper middle income,True
Philippines,4850,116.787,Upper middle income,True
"Micronesia, Fed. Sts.",4760,0.114,Upper middle income,True
Sri Lanka,4670,21.756,Upper middle income,True
"Iran, Islamic Rep.",4650,92.418,Upper middle income,True
Bolivia,4420,12.582,Lower middle income,True
Vanuatu,4410,0.335,Lower middle income,True
Morocco,4360,38.431,Lower middle income,True
Namibia,4340,3.093,Lower middle income,True
Bhutan,4310,0.797,Lower middle income,True
Tunisia,4300,12.349,Lower middle income,True
Djibouti,3960,1.184,Lower middle income,True
Kiribati,3930,0.136,Lower middle income,True
"Venezuela, RB",3860,28.517,Lower middle income,True
São Tomé and Príncipe,3800,0.24,Lower middle income,True
Eswatini,3730,1.256,Lower middle income,True
Uzbekistan,3670,37.053,Lower middle income,True
Lebanon,3560,5.849,Lower middle income,True
Honduras,3270,11.006,Lower middle income,True
"Egypt, Arab Rep.",3260,118.366,Lower middle income,True
West Bank and Gaza,3250,5.414,Lower middle income,True
Papua New Guinea,2890,10.763,Lower middle income,True
Angola,2860,39.04,Lower middle income,True
Nicaragua,2850,7.008,Lower middle income,True
Bangladesh,2840,175.687,Lower middle income,True
Kyrgyz Republic,2800,7.343,Lower middle income,True
Côte d'Ivoire,2780,32.712,Lower middle income,True
India,2760,1463.866,Lower middle income,True
Cambodia,2750,17.848,Lower middle income,True
Zimbabwe,2660,16.951,Lower middle income,True
Ghana,2630,35.064,Lower middle income,True
"Congo, Rep.",2280,6.484,Lower middle income,True
Mauritania,2210,5.315,Lower middle income,True
Kenya,2200,57.532,Lower middle income,True
Lao PDR,2150,7.873,Lower middle income,True
Tajikistan,2080,10.787,Lower middle income,True
Solomon Islands,2020,0.839,Lower middle income,True
Haiti,2010,11.906,Lower middle income,True
Comoros,1950,0.883,Lower middle income,True
Cameroon,1860,29.879,Lower middle income,True
Senegal,1780,18.932,Lower middle income,True
Guinea,1730,15.1,Lower middle income,True
Benin,1600,14.814,Lower middle income,True
Nepal,1570,29.618,Lower middle income,True
Timor-Leste,1510,1.419,Lower middle income,True
Pakistan,1500,255.22,Lower middle income,True
Nigeria,1360,237.528,Lower middle income,True
Togo,1350,8.592,Lower middle income,True
Myanmar,1320,54.851,Lower middle income,True
Lesotho,1280,2.363,Lower middle income,True
Tanzania,1270,70.546,Lower middle income,True
Zambia,1200,21.914,Lower middle income,True
Rwanda,1150,14.569,Low income,True
Uganda,1120,51.385,Low income,True
Mali,1120,25.199,Low income,True
Ethiopia,1110,135.472,Low income,True
Guinea-Bissau,1090,2.25,Low income,True
South Sudan,1050,12.189,Low income,True
Burkina Faso,980,24.075,Low income,True
Chad,970,21.004,Low income,True
"Gambia, The",930,2.822,Low income,True
Sudan,900,51.662,Low income,True
Sierra Leone,830,8.82,Low income,True
Liberia,830,5.731,Low income,True
Niger,750,27.918,Low income,True
"Yemen, Rep.",740,41.774,Low income,True
"Congo, Dem. Rep.",720,112.832,Low income,True
Syrian Arab Republic,720,25.62,Low income,True
Eritrea,650,3.607,Low income,True
"Somalia, Fed. Rep.",640,19.655,Low income,True
Malawi,600,22.216,Low income,True
Mozambique,570,35.632,Low income,True
Central African Republic,560,5.513,Low income,True
Madagascar,560,32.741,Low income,True
Afghanistan,390,43.844,Low income,True
Burundi,240,14.39,Low income,True
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
GRP = {"Low income": "L", "Lower middle income": "LM", "Upper middle income": "UM", "High income": "H"}
GNI = np.array([float(r["gni_per_capita_usd_atlas_2025"]) for r in ROWS])
POP = np.array([float(r["population_millions_2025"]) for r in ROWS])
CLS = [GRP[r["income_group_fy27"]] for r in ROWS]
NAMES = [r["economy"] for r in ROWS]
COL = {"L": RED, "LM": ORANGE, "UM": GREEN, "H": NAVY}
BAND_NAME = {"L": "LOW", "LM": "LOWER\nMIDDLE", "UM": "UPPER\nMIDDLE", "H": "HIGH"}
TH = (1175, 4635, 14375); TOP = {"linear": 90000, "log": 140000}; LO_LOG = 200
CODE = {"China": "CHN", "India": "IND", "United States": "USA", "Indonesia": "IDN", "Nigeria": "NGA", "Pakistan": "PAK",
        "Brazil": "BRA", "Japan": "JPN", "Congo, Dem. Rep.": "COD"}
assert len(ROWS) == 207 and sorted(n for n, g in zip(NAMES, GNI) if g > TOP["linear"]) == \
    ["Bermuda", "Liechtenstein", "Luxembourg", "Norway", "Switzerland"], "the note names the economies above the left panel"

# Sideways position inside a panel carries no information. Each economy has a preferred place across the panel (seeded, or
# pinned for the labelled ones), and settle() moves it to the nearest place where it touches nothing else.
rng = np.random.default_rng(7)
PREF = rng.uniform(0.04, 0.96, len(ROWS))
PIN = {"China": 0.62, "India": 0.40, "United States": 0.55, "Indonesia": 0.74, "Nigeria": 0.62, "Pakistan": 0.30, "Brazil": 0.28,
       "Japan": 0.30, "Congo, Dem. Rep.": 0.45}
for k, v in PIN.items():
    PREF[NAMES.index(k)] = v
TIERS, GAP = (1.40, 1.20, 1.06), 4          # spacing: centre distance over the sum of radii, tried in turn; least gap in pixels

def area(pop_m):
    return max(pop_m, 1.0) * 3.6             # square points, proportional to population; under 1 million drawn as 1 million

def settle(yp, rp, pref, lo, hi):
    """Largest first, each bubble takes the free place nearest its preferred one; where none is free, the one with least overlap."""
    out = np.array(pref, float); done = []
    for i in np.argsort(-rp, kind="stable"):
        cand = np.arange(lo + rp[i], hi - rp[i] + 0.5, 2.0)
        if not done:
            k = int(np.argmin(np.abs(cand - pref[i])))
        else:
            px, py, pr = np.array(done).T
            dist = np.hypot(cand[:, None] - px[None, :], yp[i] - py[None, :]); rsum = rp[i] + pr[None, :]
            ratio, clear = (dist / rsum).min(axis=1), (dist - rsum).min(axis=1)
            for t in TIERS:
                free = np.flatnonzero((ratio >= t) & (clear >= GAP))
                if len(free): break
            k = free[np.argmin(np.abs(cand[free] - pref[i]))] if len(free) else int(np.argmax(ratio))
        out[i] = cand[k]; done.append((cand[k], yp[i], rp[i]))
    return out

def panel(fig, ax, scale, title, left):
    show = GNI <= TOP[scale]; gni, pop = GNI[show], POP[show]
    cls = [c for c, s in zip(CLS, show) if s]; names = [n for n, s in zip(NAMES, show) if s]
    box = ax.get_window_extent(); wpx = box.width; bw = 150          # width of the coloured band, in pixels
    ax.set_xlim(0, wpx)
    if scale == "log": ax.set_yscale("log")
    zero = LO_LOG if scale == "log" else 0
    ax.set_ylim(zero, TOP[scale] * (1.10 if scale == "log" else 1.02))
    tr = ax.transData; inv = tr.inverted()
    yp = tr.transform(np.c_[np.ones(len(gni)), gni])[:, 1] - box.y0
    rp = np.array([np.sqrt(area(p)) / 2 for p in pop]) * DPI / 72.0
    lo, hi = (bw + 24, wpx - 4) if left else (4, wpx - bw - 24)
    xp = settle(yp, rp, lo + PREF[show] * (hi - lo), lo, hi)
    for i in np.argsort(-rp, kind="stable"):
        ax.scatter(xp[i], gni[i], s=area(pop[i]), facecolors=to_rgba(COL[cls[i]], 0.72), edgecolors="none", zorder=3, clip_on=False)
        if names[i] in CODE:
            ax.text(xp[i], gni[i], CODE[names[i]], color=INK, ha="center", va="center", zorder=7, fontfamily=CALIBRI, fontsize=36 * PX,
                    path_effects=[pe.withStroke(linewidth=3, foreground="white")])
    edges = [zero, TH[0], TH[1], TH[2], ax.get_ylim()[1]]
    x0 = 0 if left else wpx - bw
    for k, g in enumerate(("L", "LM", "UM", "H")):
        p0 = tr.transform((0, edges[k]))[1] + (4 if k else 0); p1 = tr.transform((0, edges[k + 1]))[1] - (4 if k < 3 else 0)
        y0, y1 = inv.transform((0, p0))[1], inv.transform((0, p1))[1]
        ax.fill_between([x0, x0 + bw], y0, y1, color=COL[g], lw=0, zorder=2)
        if p1 - p0 > 100 or g == "H":                                # the band doubles as the key, where it has room
            T(ax, x0 + bw / 2, inv.transform((0, (p0 + p1) / 2))[1], BAND_NAME[g], "white", 41 * PX, linespacing=0.92, zorder=4)
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_xticks([]); ax.minorticks_off()
    ax.set_yticks(list(TH) + [TOP[scale]]); ax.set_yticklabels([f"${t:,}" for t in list(TH) + [TOP[scale]]], fontsize=S_TICK, color=INK)
    ax.tick_params(axis="y", length=0, pad=14)
    if not left: ax.yaxis.tick_right(); ax.tick_params(axis="y", length=0, pad=14)
    ax.text(0 if left else 1, 1.012, title, transform=ax.transAxes, color=INK, fontfamily=ARIAL, fontweight="bold",
            fontsize=46 * PX, ha="left" if left else "right", va="bottom", linespacing=1.2)

def plot(fig):
    panel(fig, fig.add_axes([0.10, 0, 0.385, 0.94]), "linear", "Linear scale: equal\nheights are equal dollars", True)
    panel(fig, fig.add_axes([0.515, 0, 0.385, 0.94]), "log", "Log scale: equal\nheights are equal ratios", False)

compose(plot, "The world classified by income group",
        "GNI per capita in 2025 against the income thresholds, sized by population",
        "Source: World Bank income classifications and World Development Indicators.\n"
        "Note: Atlas method, current US dollars. The left panel stops at $90,000, which leaves out Bermuda, Liechtenstein, Switzerland, "
        "Norway and Luxembourg. Argentina and Türkiye are still classified as upper-middle income. Economies under 1 million people are "
        "drawn as 1 million.\n"
        "movingfrontiers.substack.com/all-countries-are-developing-countries",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), list(ROWS[0]), [list(r.values()) for r in ROWS])
