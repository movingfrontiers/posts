# Chart 7: reused from the China shock post, data inlined so that no other file is read
# ---- house style (inlined) -------------------------------------------------
import io, csv, os, sys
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
import json
READ = "Read more: movingfrontiers.substack.com/ten-questions-china-economy"
SRC = "Source: CEPII BACI (HS six-digit products)."
REDS = ["#F6D9D3", "#EBAA9F", "#DE7566", RED]
NAVS = ["#D3D8E8", "#9BA6CC", "#5568A6", NAVY]
BINS = [5, 10, 20, 30]
BINLAB = ["under 5", "5 to 10", "10 to 20", "20 to 30", "over 30"]
RED5 = ["#FBEDEA", "#F3C6BE", "#E79585", "#D85F4C", "#A82C1C"]
NAV5 = ["#ECEFF6", "#C2C9E0", "#8D9AC6", "#4F62A3", NAVY]
NODATA, CHINA = "#E3E3E3", "#8A8A8A"

def rows(name):
    with open(os.path.join(HERE, name + ".csv"), encoding="utf-8") as f:
        return list(csv.DictReader(f))

def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float("nan")

def lab(ax, x, y, text, col, ha="left", va="center", bold=True, size=None, **kw):
    return ax.text(x, y, text, color=col, fontfamily=CALIBRI, fontweight="bold" if bold else "normal",
                   fontsize=size or S_VALUE, ha=ha, va=va, linespacing=1.05, **kw)

def line(ax, x, y, col, lw=5.5, ms=13, label=None, dy=0, size=None):
    ax.plot(x, y, color=col, lw=lw, solid_capstyle="round", zorder=3)
    ax.plot(x[-1], y[-1], "o", color=col, ms=ms, zorder=6, clip_on=False)
    if label is not None:
        ax.annotate(label, (x[-1], y[-1]), xytext=(14, dy), textcoords="offset points", color=col,
                    fontfamily=CALIBRI, fontweight="bold", fontsize=size or S_VALUE, va="center", annotation_clip=False)

# ---- Robinson projection and a plain world map from Natural Earth (1:110m) --------------------
_RX = [1, .9986, .9954, .99, .9822, .973, .96, .9427, .9216, .8962, .8679, .835, .7986, .7597, .7186, .6732, .6213, .5722, .5322]
_RY = [0, .062, .124, .186, .248, .31, .372, .434, .4958, .5571, .6176, .6769, .7346, .7903, .8435, .8936, .9394, .9761, 1]
def robinson(lon, lat):
    lon, lat = np.asarray(lon, float), np.asarray(lat, float)
    a = np.abs(lat); k = np.arange(0, 91, 5)
    return 0.8487 * np.interp(a, k, _RX) * np.radians(lon), 1.3523 * np.interp(a, k, _RY) * np.sign(lat)

FIX = {"SOL": "SOM", "CYN": "CYP", "KOS": "XKX", "SDS": "SSD", "PSX": "PSE", "TWN": "CHN"}
def world():
    with open(os.path.join(HERE, "ne110.geojson"), encoding="utf-8") as f:
        g = json.load(f)
    out = []
    for ft in g["features"]:
        iso = ft["properties"]["ADM0_A3"]; iso = FIX.get(iso, iso)
        if iso == "ATA":
            continue
        geom = ft["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        for p in polys:
            xy = np.array(p[0]); out.append((iso, np.column_stack(robinson(xy[:, 0], xy[:, 1]))))
    return out

def draw_map(ax, shapes, colour):
    from matplotlib.patches import Polygon
    for iso, xy in shapes:
        c = CHINA if iso == "CHN" else colour(iso)
        ax.add_patch(Polygon(xy, closed=True, fc=c, ec="white", lw=0.5))
    ax.set_xlim(-2.45, 2.72); ax.set_ylim(-1.05, 1.34); ax.set_aspect("equal"); ax.axis("off")

def binof(v):
    return sum(v >= b for b in BINS)

def swatches(ax, cols, labels, x0, y, dx, w=0.035, h=0.5, size=None):
    from matplotlib.patches import Rectangle
    for i, (c, t) in enumerate(zip(cols, labels)):
        ax.add_patch(Rectangle((x0 + i * dx, y - h / 2), w, h, fc=c, ec="none", transform=ax.transAxes, clip_on=False))
        ax.text(x0 + i * dx + w + 0.008, y, t, transform=ax.transAxes, va="center", ha="left", color=LABEL,
                fontfamily=CALIBRI, fontsize=size or S_LABEL)

S1, S2 = (2001, 2008), (2018, 2024)          # Shock 1.0 and Shock 2.0 (dating follows the Federal Reserve note of May 2026)
def bands(ax, end=None, labels=True, ytxt=0.965, size=None):
    for (a, b), t in ((S1, "Shock 1.0"), ((S2[0], end or S2[1]), "Shock 2.0")):
        ax.axvspan(a, b, color=BAND, zorder=0, lw=0)
        if labels:
            ax.text((a + b) / 2, ytxt, t, transform=ax.get_xaxis_transform(), ha="center", va="top", color=GREY_TXT,
                    fontfamily=CALIBRI, fontweight="bold", fontsize=size or S_TICK * 0.82, zorder=5)

def yname(ax, y, text, **kw):
    ax.text(-0.03, y, text, transform=ax.get_yaxis_transform(), ha="right", va="center", color=LABEL, fontfamily=CALIBRI, fontsize=kw.get("size", S_LABEL))

def ends(ax, x, items, gap, size=None, fmt="{:.0f}", dx=14):
    """End-of-line labels that do not collide: items = [(value, colour, text)]."""
    items = sorted(items, key=lambda e: e[0]); pos = [e[0] for e in items]
    for k in range(1, len(pos)):
        pos[k] = max(pos[k], pos[k - 1] + gap)
    for (v, col, text), p in zip(items, pos):
        ax.annotate(text, (x, p), xytext=(dx, 0), textcoords="offset points", color=col, fontfamily=CALIBRI, fontweight="bold",
                    fontsize=size or S_VALUE, va="center", annotation_clip=False)
NAME, DATA = "chart-8-export-similarity", "chart-8-export-similarity"
EMBED = """iso,name,income,region,1995,1996,1997,1998,1999,2000,2001,2002,2003,2004,2005,2006,2007,2008,2009,2010,2011,2012,2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,gdppc_1995,gdppc_2001,gdppc_2024
BGD,Bangladesh,Lower middle income,South Asia,16.34,17.41,16.97,16.92,15.53,16.04,16.21,14.77,14.32,13.52,14.32,13.06,13.91,12.76,13.59,12.82,12.2,11.65,11.45,10.76,11.33,11.03,10.94,10.5,9.64,8.82,8.7,8.72,8.62,8.4,309.46,394.66,2593.42
DEU,Germany,High income,Europe and Central Asia,26.3,26.45,26.77,26.79,27.5,29.12,29.84,30.1,30.43,31.97,33.09,34.24,35.66,35.99,35.12,35.33,36.16,36.47,36.76,37.31,37.52,37.9,38.59,39.59,40.18,40.87,42.54,43.49,44.31,44.75,31747.24,23878.36,56103.73
JPN,Japan,High income,East Asia and Pacific,25.38,26.64,27.81,28.99,29.94,31.52,31.62,31.86,32.09,33.52,34.82,36.1,34.97,35.89,35.8,35.41,35.6,35.79,35.64,36.2,36.75,36.93,36.66,37.65,38.22,37.51,39.57,40.91,42.02,42.72,44947.48,34910.17,33797.1
KOR,Korea,High income,East Asia and Pacific,31.32,30.29,31.07,31.4,32.98,35.24,35.91,38.05,37.12,37.49,37.68,38.1,38.24,37.52,38.26,38.45,37.74,38.78,40.12,40.3,40.6,41.24,38.58,39.39,40.86,40.19,40.76,41.72,43.81,43.37,13001.72,11981.48,36238.64
PAK,Pakistan,Lower middle income,Middle East and North Africa,16.64,16.02,16.46,15.73,15.56,15.8,15.8,15.7,16.44,15.57,16.22,15.57,15.24,14.62,16.07,14.68,14.43,13.87,14.09,14.1,14.29,14.66,13.73,13.39,14.45,13.12,12.44,12.68,12.43,12.23,450.55,609.94,1479.48
USA,United States,High income,North America,26.76,27.1,28.87,29.62,29.88,31.55,31.88,31.92,32.25,33.18,34.07,34.05,34.41,33.97,33.85,33.52,33.64,34.58,34.58,35.07,35.27,35.6,35.19,35.17,35.46,35.48,34.94,34.67,36.3,37.79,28690.88,37133.62,86169.66
VNM,Viet Nam,Upper middle income,East Asia and Pacific,27.46,30.43,31.28,30.42,29.71,30.14,30.52,32.7,32.44,29.92,30.48,31.74,33.42,33.68,35.59,38.5,40.72,43.43,46.39,46.8,47.3,49.63,50.21,50.19,50.29,51.26,51.97,52.1,53.97,52.38,287.8,419.21,4716.66
"""
# Export similarity index with China: the sum over all HS six-digit products of the smaller of the two economies' export shares.
# 0 means no product in common; 100 means identical export baskets. See also de Soyres and co-authors (FEDS Notes, 29 May 2026).
D = {r["iso"]: r for r in list(csv.DictReader(io.StringIO(EMBED)))}; X = list(range(1995, 2025))
PICK = [("VNM", GOLD), ("DEU", RED), ("KOR", SKY), ("JPN", NAVY), ("USA", "#7A7A7A"), ("PAK", "#9C6B3F"), ("BGD", "#2E8B57")]
def plot(fig):
    ax = fig.add_axes([0.08, 0.07, 0.7, 0.91]); style_axes(ax, yticks=True); bands(ax); it = []
    for iso, col in PICK:
        y = [num(D[iso][str(t)]) for t in X]; line(ax, X, y, col, lw=4.8); it.append((y[-1], col, f"{D[iso]['name']}  {y[-1]:.0f}"))
    ends(ax, X[-1], it, 2.6, size=S_LABEL)
    ax.set_xlim(1995, 2024.3); ax.set_ylim(0, 58); ax.set_yticks([0, 10, 20, 30, 40, 50]); ax.set_xticks([1995, 2001, 2008, 2018, 2024])
compose(plot, "China's exports look like Germany's", "Export similarity with China, index from 0 to 100",
        SRC + "\nNote: Export similarity index of Finger and Kreinin (1979) = 100 x the sum, across about 5,000 products, of the smaller of the product's share in each economy's exports. 0 means no product in common; 100 means identical export baskets. See also de Soyres and co-authors (FEDS Notes, 29 May 2026).\n" + READ, os.path.join(HERE, NAME + ".png"))
with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="") as f:
    f.write(EMBED)
