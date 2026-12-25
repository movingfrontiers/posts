# 261205-fig-1-one-ladder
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
GREEN, ORANGE = "#00897B", "#F9A825"          # upper-middle and lower-middle income
INK, GREY_TXT, LABEL, BAND = "#111111", "#555555", "#333333", "#E6EAF2"
T_TITLE, T_UNIT, T_SOFT = (17, 17, 17), (34, 34, 34), (95, 95, 95)
FD = "/usr/share/fonts/truetype/"
F_REG, F_BOLD = FD + "liberation/LiberationSans-Regular.ttf", FD + "liberation/LiberationSans-Bold.ttf"
F_CAL, F_CALB = FD + "crosextra/Carlito-Regular.ttf", FD + "crosextra/Carlito-Bold.ttf"
for f in (F_REG, F_BOLD, F_CAL, F_CALB):
    fm.fontManager.addfont(f)
ARIAL, CALIBRI = "Liberation Sans", "Carlito"
S_TICK, S_LABEL, S_VALUE, S_HEAD = 42 * PX, 46 * PX, 47 * PX, 54 * PX
plt.rcParams.update({"font.family": ARIAL, "font.size": S_TICK, "axes.unicode_minus": False})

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
    for _ in range(6):
        fig = plt.figure(figsize=(fw_in, fh_in), dpi=DPI)
        plot_fn(fig)
        fig.savefig(tmp, dpi=DPI, facecolor="white", bbox_inches="tight", pad_inches=0.05); plt.close(fig)
        im = Image.open(tmp).convert("RGB"); b = _ink(im)
        iw, ih = b[2] - b[0], b[3] - b[1]
        if abs(iw - cw) <= 2 and 0 <= th - ih <= 8:
            break
        fw_in += (cw - iw) / DPI; fh_in += (th - 3 - ih) / DPI
    b = (b[0], b[1], min(b[2], b[0] + cw), b[3])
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
NAME = "261205-fig-1-one-ladder"
W, H = 2160, 2700                      # portrait canvas, four wide by five high
import io
import matplotlib.patheffects as pe
from matplotlib.colors import to_rgba
# 207 classified economies: GNI per capita 2025 (Atlas method, current US$) and population 2025,
# World Bank WDI, July 2026 release; income group FY27, World Bank OGHIST, 1 July 2026.
# Row order matters: the seeded preferred heights map to it. Bermuda's income is its 2024 value, the latest reported.
RAW = """\
economy,gni_per_capita_usd_atlas_2025,population_millions_2025,income_group_fy27
Bermuda,139370,0.065,High income
Liechtenstein,116380,0.041,High income
Switzerland,110330,9.092,High income
Norway,97310,5.611,High income
Luxembourg,95720,0.687,High income
Iceland,89220,0.392,High income
United States,88810,341.785,High income
Ireland,87360,5.484,High income
Isle of Man,87030,0.084,High income
Cayman Islands,81920,0.076,High income
Singapore,81760,6.111,High income
Denmark,77190,6.009,High income
Qatar,74330,2.972,High income
Faeroe Islands,73120,0.055,High income
"Macao SAR, China",69920,0.686,High income
Netherlands,68530,18.088,High income
Australia,64120,27.614,High income
Sweden,63010,10.597,High income
"Hong Kong SAR, China",62500,7.499,High income
Austria,60360,9.208,High income
Germany,60200,83.491,High income
Belgium,59500,11.942,High income
Canada,56420,41.652,High income
Israel,56180,10.123,High income
Finland,55250,5.646,High income
United Kingdom,54550,69.487,High income
San Marino,53910,0.034,High income
Andorra,53230,0.083,High income
United Arab Emirates,51550,11.513,High income
France,48630,68.72,High income
New Zealand,46630,5.325,High income
Italy,42080,58.916,High income
Malta,41440,0.58,High income
Kuwait,41110,4.865,High income
Sint Maarten (Dutch part),38950,0.044,High income
Japan,38340,123.367,High income
"Korea, Rep.",37880,51.685,High income
Spain,37120,49.355,High income
"Bahamas, The",37020,0.403,High income
Turks and Caicos Islands,36760,0.047,High income
Cyprus,36110,1.371,High income
Saudi Arabia,36070,36.974,High income
Slovenia,35520,2.131,High income
Aruba,35200,0.109,High income
Greenland,34800,0.057,High income
Brunei Darussalam,34790,0.466,High income
Czechia,32960,10.887,High income
Estonia,32310,1.366,High income
Lithuania,30500,2.889,High income
New Caledonia,30070,0.295,High income
Portugal,29930,10.805,High income
Bahrain,28790,1.6,High income
Guyana,28470,0.836,High income
Puerto Rico (U.S.),27320,3.185,High income
Barbados,27080,0.283,High income
Slovak Republic,26410,5.414,High income
Poland,25520,36.436,High income
Greece,25360,10.414,High income
Croatia,25360,3.876,High income
Latvia,24980,1.848,High income
St. Kitts and Nevis,24530,0.047,High income
French Polynesia,24100,0.282,High income
Uruguay,24020,3.385,High income
Hungary,23850,9.514,High income
Antigua and Barbuda,23790,0.094,High income
Curaçao,22570,0.156,High income
Nauru,20690,0.012,High income
Romania,20190,19.02,High income
Palau,19890,0.018,High income
Oman,19520,5.495,High income
Seychelles,19200,0.123,High income
Panama,19140,4.571,High income
Trinidad and Tobago,18550,1.368,High income
Costa Rica,17930,5.153,High income
Bulgaria,17780,6.433,High income
Chile,16960,19.86,High income
Türkiye,16300,85.879,Upper middle income
Russian Federation,15960,143.513,High income
Argentina,14650,45.851,Upper middle income
China,14230,1406.585,Upper middle income
Montenegro,14150,0.623,Upper middle income
Mauritius,14040,1.244,Upper middle income
Kazakhstan,13740,20.844,Upper middle income
Mexico,13730,131.947,Upper middle income
Serbia,13480,6.549,Upper middle income
St. Lucia,13410,0.18,Upper middle income
Maldives,12950,0.53,Upper middle income
Malaysia,12380,35.978,Upper middle income
Albania,12060,2.35,Upper middle income
St. Vincent and the Grenadines,12000,0.1,Upper middle income
Grenada,11660,0.117,Upper middle income
Dominica,10690,0.066,Upper middle income
Dominican Republic,10620,11.52,Upper middle income
Brazil,10550,212.812,Upper middle income
Bosnia and Herzegovina,9940,3.14,Upper middle income
Tuvalu,9780,0.009,Upper middle income
Marshall Islands,9710,0.036,Upper middle income
North Macedonia,9490,1.821,Upper middle income
Belarus,9160,9.086,Upper middle income
Armenia,9020,3.087,Upper middle income
Cuba,9010,10.937,Upper middle income
Georgia,8990,3.936,Upper middle income
Peru,8430,34.577,Upper middle income
Gabon,8090,2.593,Upper middle income
Moldova,8050,2.361,Upper middle income
Colombia,7900,53.426,Upper middle income
Jamaica,7790,2.837,Upper middle income
Kosovo,7760,1.577,Upper middle income
Thailand,7690,71.62,Upper middle income
Belize,7530,0.423,Upper middle income
Botswana,7390,2.562,Upper middle income
Azerbaijan,7360,10.247,Upper middle income
Libya,7250,7.459,Upper middle income
Ecuador,6890,18.29,Upper middle income
Tonga,6840,0.104,Upper middle income
Paraguay,6750,7.013,Upper middle income
Guatemala,6360,18.688,Upper middle income
Turkmenistan,6340,7.619,Upper middle income
South Africa,6270,64.747,Upper middle income
Fiji,6230,0.933,Upper middle income
Mongolia,6210,3.569,Upper middle income
Suriname,6140,0.64,Upper middle income
Equatorial Guinea,5890,1.938,Upper middle income
Algeria,5850,47.435,Upper middle income
Iraq,5690,47.021,Upper middle income
Samoa,5640,0.219,Upper middle income
Cabo Verde,5590,0.527,Upper middle income
Ukraine,5510,38.98,Upper middle income
El Salvador,5410,6.366,Upper middle income
Jordan,5260,11.521,Upper middle income
Indonesia,5120,285.721,Upper middle income
Viet Nam,4970,101.599,Upper middle income
Philippines,4850,116.787,Upper middle income
"Micronesia, Fed. Sts.",4760,0.114,Upper middle income
Sri Lanka,4670,21.756,Upper middle income
"Iran, Islamic Rep.",4650,92.418,Upper middle income
Bolivia,4420,12.582,Lower middle income
Vanuatu,4410,0.335,Lower middle income
Morocco,4360,38.431,Lower middle income
Namibia,4340,3.093,Lower middle income
Bhutan,4310,0.797,Lower middle income
Tunisia,4300,12.349,Lower middle income
Djibouti,3960,1.184,Lower middle income
Kiribati,3930,0.136,Lower middle income
"Venezuela, RB",3860,28.517,Lower middle income
São Tomé and Príncipe,3800,0.24,Lower middle income
Eswatini,3730,1.256,Lower middle income
Uzbekistan,3670,37.053,Lower middle income
Lebanon,3560,5.849,Lower middle income
Honduras,3270,11.006,Lower middle income
"Egypt, Arab Rep.",3260,118.366,Lower middle income
West Bank and Gaza,3250,5.414,Lower middle income
Papua New Guinea,2890,10.763,Lower middle income
Angola,2860,39.04,Lower middle income
Nicaragua,2850,7.008,Lower middle income
Bangladesh,2840,175.687,Lower middle income
Kyrgyz Republic,2800,7.343,Lower middle income
Côte d'Ivoire,2780,32.712,Lower middle income
India,2760,1463.866,Lower middle income
Cambodia,2750,17.848,Lower middle income
Zimbabwe,2660,16.951,Lower middle income
Ghana,2630,35.064,Lower middle income
"Congo, Rep.",2280,6.484,Lower middle income
Mauritania,2210,5.315,Lower middle income
Kenya,2200,57.532,Lower middle income
Lao PDR,2150,7.873,Lower middle income
Tajikistan,2080,10.787,Lower middle income
Solomon Islands,2020,0.839,Lower middle income
Haiti,2010,11.906,Lower middle income
Comoros,1950,0.883,Lower middle income
Cameroon,1860,29.879,Lower middle income
Senegal,1780,18.932,Lower middle income
Guinea,1730,15.1,Lower middle income
Benin,1600,14.814,Lower middle income
Nepal,1570,29.618,Lower middle income
Timor-Leste,1510,1.419,Lower middle income
Pakistan,1500,255.22,Lower middle income
Nigeria,1360,237.528,Lower middle income
Togo,1350,8.592,Lower middle income
Myanmar,1320,54.851,Lower middle income
Lesotho,1280,2.363,Lower middle income
Tanzania,1270,70.546,Lower middle income
Zambia,1200,21.914,Lower middle income
Rwanda,1150,14.569,Low income
Uganda,1120,51.385,Low income
Mali,1120,25.199,Low income
Ethiopia,1110,135.472,Low income
Guinea-Bissau,1090,2.25,Low income
South Sudan,1050,12.189,Low income
Burkina Faso,980,24.075,Low income
Chad,970,21.004,Low income
"Gambia, The",930,2.822,Low income
Sudan,900,51.662,Low income
Sierra Leone,830,8.82,Low income
Liberia,830,5.731,Low income
Niger,750,27.918,Low income
"Yemen, Rep.",740,41.774,Low income
"Congo, Dem. Rep.",720,112.832,Low income
Syrian Arab Republic,720,25.62,Low income
Eritrea,650,3.607,Low income
"Somalia, Fed. Rep.",640,19.655,Low income
Malawi,600,22.216,Low income
Mozambique,570,35.632,Low income
Central African Republic,560,5.513,Low income
Madagascar,560,32.741,Low income
Afghanistan,390,43.844,Low income
Burundi,240,14.39,Low income
"""

ROWS = list(csv.DictReader(io.StringIO(RAW)))
GRP = {"Low income": "L", "Lower middle income": "LM", "Upper middle income": "UM", "High income": "H"}
for r in ROWS:
    r["gni"] = float(r["gni_per_capita_usd_atlas_2025"]); r["pop"] = float(r["population_millions_2025"])
    r["cls"] = GRP[r["income_group_fy27"]]
BY = {r["economy"]: r for r in ROWS}
COL = {"L": RED, "LM": ORANGE, "UM": GREEN, "H": NAVY}
TH = (1175, 4635, 14375); TOP = 140000; LO_LOG = 200
S_PER_MILLION, FACE_ALPHA, MIN_POP = 3.6, 0.72, 1.0    # the bubble scale and transparency of chart 2; MIN_POP keeps the smallest visible
CODE_PX = 34                                           # label size as in chart 2
TIERS, GAP = (1.40, 1.20, 1.06), 4                     # spacing between bubbles: centre distance over the sum of radii, tried in turn; least gap in pixels
BAND_PX = 100                          # height of the coloured band under each strip, in pixels
BAND_NAME = {"L": "LOW", "LM": "LOWER\nMIDDLE", "UM": "UPPER\nMIDDLE", "H": "HIGH"}
XMAX = {"linear": 146000, "log": 155000}          # a little room beyond Bermuda, the maximum
# every economy named in the post is labelled, in both panels
CODE = {"China": "CHN", "India": "IND", "United States": "USA", "Indonesia": "IDN", "Nigeria": "NGA", "Pakistan": "PAK",
        "Brazil": "BRA", "Japan": "JPN", "Congo, Dem. Rep.": "COD", "Bermuda": "BMU", "Burundi": "BDI",
        "Kenya": "KEN", "Russian Federation": "RUS", "Bangladesh": "BGD", "Malaysia": "MYS", "Nepal": "NPL", "Norway": "NOR"}
LABELLED = {"linear": tuple(CODE), "log": tuple(CODE)}

# ---- the figures quoted in the post must follow from the embedded data ----
G = {k: BY[k]["gni"] for k in CODE}
assert round(G["Bermuda"] / G["Burundi"]) == 581, "580 times from Burundi to Bermuda"
assert round(G["United States"] / G["China"], 1) == 6.2 and round(G["China"] / G["Kenya"], 1) == 6.5, "about six times each"
assert round(G["China"] - G["Kenya"], -3) == 12000 and round(G["United States"] - G["China"], -3) == 75000
assert max(r["gni"] for r in ROWS) <= TOP and TH[2] / G["Bermuda"] < 0.11, "below the line is about a tenth of the range"
for lo_, mid, hi_ in (("Congo, Dem. Rep.", "India", "Brazil"), ("Nepal", "Malaysia", "Norway"),
                      ("Bangladesh", "Russian Federation", "United States")):
    assert abs(np.log(G[mid] / G[lo_]) / np.log(G[hi_] / G[mid]) - 1) < 0.03, (mid, "is not halfway")

def area(pop_m):
    """Bubble area in square points, proportional to population as in chart 2."""
    return max(pop_m, MIN_POP) * S_PER_MILLION

# Height inside a strip carries no information. Each economy has a preferred height, as a share of the free
# height of its strip (seeded, or pinned for the labelled ones), and settle() moves it to the nearest height
# where it touches nothing else.
rng = np.random.default_rng(7)
for r in ROWS: r["yj"] = rng.uniform(0.04, 0.96)
PINY = {"China": 0.25, "India": 0.52, "United States": 0.52, "Indonesia": 0.80, "Nigeria": 0.70, "Pakistan": 0.18,
        "Brazil": 0.67, "Japan": 0.27, "Congo, Dem. Rep.": 0.83, "Bermuda": 0.81, "Burundi": 0.94, "Kenya": 0.07,
        "Russian Federation": 0.78, "Bangladesh": 0.90, "Malaysia": 0.89, "Nepal": 0.29, "Norway": 0.65}
for k, v in PINY.items(): BY[k]["yj"] = v
# Bubbles smaller than their code: the code sits beside them (-1 left, 1 right), they keep their preferred height
# and the other bubbles keep clear of the label.
ANCHORS = {"Bermuda": -1, "Burundi": -1, "Norway": -1, "Malaysia": 1, "Nepal": -1, "Kenya": -1}

def settle(xp, rp, pref, lo, hi, first, rects, step=2.0):
    """Anchors first, then largest first: each bubble takes the free height nearest its preferred one, with the
    spacing of chart 2 where there is room and a tighter one where there is not. Where the strip is too crowded
    even for that, it takes the height with the least overlap. All in pixels."""
    out = np.array(pref, float); done = [(xp[i], out[i], rp[i]) for i in first]
    for i in [k for k in np.argsort(-rp, kind="stable") if k not in first]:
        cand = np.arange(lo + rp[i], hi - rp[i] + 0.5, step)
        if not len(cand): cand = np.array([(lo + hi) / 2])
        px, py, pr = np.array(done).T
        dist = np.hypot(xp[i] - px[None, :], cand[:, None] - py[None, :]); rsum = rp[i] + pr[None, :]
        ratio = (dist / rsum).min(axis=1); clear = (dist - rsum).min(axis=1)
        for x0, x1, y0, y1 in rects:
            dx = max(x0 - xp[i], 0, xp[i] - x1); dy = np.maximum(np.maximum(y0 - cand, 0), cand - y1)
            box = np.hypot(dx, dy) - rp[i]; clear = np.minimum(clear, box); ratio = np.where(box < GAP, 0, ratio)
        for t in TIERS:
            free = np.flatnonzero((ratio >= t) & (clear >= GAP))
            if len(free): break
        k = free[np.argmin(np.abs(cand[free] - pref[i]))] if len(free) else int(np.argmax(ratio))
        out[i] = cand[k]; done.append((xp[i], cand[k], rp[i]))
    return out

def usd(v): return f"${v:,.0f}"

def text_on(colour):
    """White or black text, whichever contrasts more with the bubble as drawn (its colour at FACE_ALPHA over white)."""
    rgb = [FACE_ALPHA * c + (1 - FACE_ALPHA) for c in to_rgba(colour)[:3]]
    lum = sum(w * (c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4) for w, c in zip((0.2126, 0.7152, 0.0722), rgb))
    return "white" if (1.05 / (lum + 0.05)) > ((lum + 0.05) / 0.05) else INK

def strip(fig, ax, scale, title):
    box = ax.get_window_extent(); wpx, hpx = box.width, box.height
    rp = np.array([np.sqrt(area(r["pop"])) / 2 for r in ROWS]) * DPI / 72.0             # radii in pixels: a marker is as wide as the root of its size
    gni = np.array([r["gni"] for r in ROWS]); names = [r["economy"] for r in ROWS]
    if scale == "linear":                          # start left of zero so that no bubble is cut off at the edge
        hi = XMAX["linear"]; f = (rp + 3) / wpx; lo = float(((gni - f * hi) / (1 - f)).min()); zero = 0
    else:
        lo, hi = LO_LOG, XMAX["log"]; zero = lo; ax.set_xscale("log")
    ax.set_xlim(lo, hi); ax.set_ylim(0, hpx)       # the vertical axis is in pixels, with the band at the bottom
    tr = ax.transData; inv = tr.inverted(); rend = fig.canvas.get_renderer()
    xp = tr.transform(np.c_[gni, np.zeros(len(gni))])[:, 0]
    y0, y1 = BAND_PX + 16, hpx - 4                 # the free height, between the band and the top of the strip
    pref = y0 + np.array([r["yj"] for r in ROWS]) * (y1 - y0)
    def beside(i, text, side, **kw):
        """A label next to its bubble. Returns its box in pixels, which the bubbles then keep clear of."""
        t = ax.annotate(text, (gni[i], pref[i]), xytext=(side * (rp[i] + 7) * 72 / DPI, 0),
                        textcoords="offset points", ha="left" if side > 0 else "right", va="center",
                        fontfamily=CALIBRI, zorder=7, **kw)
        bb = t.get_window_extent(rend)
        return (bb.x0 - 4, bb.x1 + 4, bb.y0 - box.y0 + 6, bb.y1 - box.y0 - 6)
    first = [names.index(n) for n in ANCHORS]; rects = []
    for n, side in ANCHORS.items():
        rects.append(beside(names.index(n), CODE[n], side, color=INK, fontsize=CODE_PX * PX))
    yp = settle(xp, rp, pref, y0, y1, first, rects)
    for i in np.argsort(-rp, kind="stable"):
        r = ROWS[i]
        ax.scatter(gni[i], yp[i], s=area(r["pop"]), facecolors=to_rgba(COL[r["cls"]], FACE_ALPHA),
                   edgecolors="none", zorder=3)
    for n in LABELLED[scale]:                      # codes sit at the centre of their bubble, as in chart 2
        if n in ANCHORS: continue
        i = names.index(n)
        ax.text(gni[i], yp[i], CODE[n], color=text_on(COL[ROWS[i]["cls"]]), ha="center", va="center", zorder=7,
                fontfamily=CALIBRI, fontsize=CODE_PX * PX)
    ticks = [TH[0], TH[1], TH[2], TOP] if scale == "log" else [0, TH[2], TOP]
    edges = [zero, TH[0], TH[1], TH[2], hi]
    for k, g in enumerate(["L", "LM", "UM", "H"]):
        p0 = tr.transform((edges[k], 0))[0] + (4 if k else 0); p1 = tr.transform((edges[k + 1], 0))[0] - (4 if k < 3 else 0)
        x0, x1 = inv.transform((p0, 0))[0], inv.transform((p1, 0))[0]
        ax.fill_between([x0, x1], 0, BAND_PX, color=COL[g], lw=0, zorder=2)
        if scale == "log" or g == "H":                   # the band doubles as the key; the linear one has room for HIGH only
            mid = np.sqrt(x0 * x1) if scale == "log" else (x0 + x1) / 2
            ax.text(mid, BAND_PX / 2, BAND_NAME[g], color="white", fontfamily=CALIBRI, fontweight="bold",
                    fontsize=41 * PX, ha="center", va="center", linespacing=0.92, zorder=4)
    ax.set_yticks([]); ax.minorticks_off()
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_xticks(ticks); ax.set_xticklabels([usd(t) for t in ticks], fontsize=S_TICK, color=INK)
    ax.tick_params(axis="x", length=0, pad=14)
    ax.get_xticklabels()[-1].set_ha("right")
    ax.text(0, 1.02, title, transform=ax.transAxes, color=INK, fontfamily=ARIAL, fontweight="bold",
            fontsize=46 * PX, ha="left", va="bottom")

def plot(fig):
    axA = fig.add_axes([0, 0.505, 1, 0.445]); strip(fig, axA, "linear", "Linear scale: equal widths are equal dollars")
    axB = fig.add_axes([0, 0.04, 1, 0.36]); strip(fig, axB, "log", "Log scale: equal widths are equal ratios")

compose(plot, "Two views of global income dispersion",
        "GNI per capita in 2025 against the income thresholds, sized by population",
        "Source: World Bank WDI. Current US dollars (Atlas method).\n"
        "Note: Bubble area shows population (1 million minimum). Bermuda: 2024.\n"
        "movingfrontiers.substack.com/p/one-ladder-not-two-worlds",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"),
          ["economy", "GNI per capita 2025 (Atlas US$)", "population 2025 (million)", "income group FY27",
           "label"],
          [[r["economy"], r["gni"], r["pop"], r["income_group_fy27"], CODE.get(r["economy"], "")] for r in ROWS])
