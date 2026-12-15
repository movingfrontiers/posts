# Chart 8: reused from the China shock post, data inlined so that no other file is read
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
NAME, DATA = "chart-9-world-share-by-class", "chart-9-world-share-by-class"
EMBED = """year,Chemicals,Commodities,Electronics,"Garments, textiles and footwear",Machinery and other transport,Other manufactures,Road vehicles,All manufactures,All goods
1978,0.49,0.91,0.15,2.69,0.18,0.55,0.12,0.62,0.75
1979,0.64,0.96,0.18,3.09,0.21,0.58,0.12,0.72,0.84
1980,0.87,1.08,0.14,3.67,0.18,0.63,0.07,0.81,0.97
1981,1.06,1.28,0.21,4.62,0.3,0.96,0.28,1.06,1.19
1982,1.0,1.43,0.15,4.69,0.23,0.89,0.08,1.01,1.23
1983,0.97,1.49,0.12,5.07,0.25,0.8,0.06,1.02,1.25
1984,0.9,1.74,0.11,5.37,0.25,0.8,0.04,1.04,1.36
1985,0.96,2.25,0.13,5.39,0.17,0.82,0.04,1.03,1.55
1986,0.99,2.08,0.19,6.04,0.18,0.95,0.04,1.17,1.5
1987,1.04,2.11,0.49,6.69,0.3,1.34,0.08,1.46,1.69
1988,1.11,2.23,0.82,7.6,0.5,1.71,0.07,1.73,1.91
1989,1.21,2.07,1.47,9.31,0.81,2.13,0.11,2.2,2.2
1990,1.17,1.93,1.73,9.72,0.89,2.42,0.19,2.4,2.29
1991,1.32,2.16,1.98,12.26,1.16,3.33,0.23,3.09,2.87
1992,1.37,2.25,2.44,14.08,1.41,3.87,0.29,3.59,3.27
1993,1.62,2.37,3.26,17.67,1.89,4.78,0.33,4.51,3.99
1994,1.75,2.68,4.01,18.64,2.08,5.36,0.35,4.88,4.37
1995,1.99,2.35,4.49,18.5,2.59,6.14,0.49,5.2,4.54
1996,1.99,2.17,4.64,18.74,2.83,6.38,0.46,5.33,4.57
1997,2.11,2.42,5.27,19.34,3.24,7.11,0.54,5.8,5.01
1998,2.05,2.37,5.94,18.6,3.44,7.17,0.53,5.81,5.09
1999,2.08,2.38,6.43,19.97,3.9,8.03,0.59,6.3,5.49
2000,2.19,2.36,7.45,21.26,4.66,9.18,0.91,7.12,6.03
2001,2.32,2.4,9.14,22.08,4.91,9.53,0.91,7.63,6.45
2002,2.41,2.57,12.37,23.39,5.86,10.58,0.99,8.74,7.38
2003,2.6,2.56,15.54,24.5,6.39,11.2,1.17,9.63,8.01
2004,2.84,2.51,18.65,25.17,7.24,11.76,1.41,10.54,8.61
2005,3.33,2.35,21.59,28.96,8.19,12.69,1.73,11.86,9.36
2006,3.76,2.26,23.76,30.59,9.12,14.04,2.1,12.98,9.98
2007,4.3,2.27,24.87,32.32,10.72,15.62,2.53,13.9,10.66
2008,5.06,2.0,26.64,33.73,11.38,16.55,3.06,14.68,10.7
2009,4.67,2.09,29.54,36.29,12.42,16.53,3.27,15.8,11.84
2010,5.56,2.06,32.04,38.28,14.04,17.48,3.55,17.22,12.62
2011,6.06,1.96,34.25,37.54,14.27,17.13,3.87,17.28,12.23
2012,6.19,1.85,37.07,38.29,14.6,18.13,4.32,18.17,12.72
2013,6.37,1.94,37.17,37.13,14.97,18.61,4.24,18.32,12.96
2014,6.91,2.1,37.9,36.59,15.12,19.17,4.63,18.72,13.49
2015,7.3,2.63,38.02,36.5,16.17,20.96,4.61,19.62,15.11
2016,7.09,2.9,37.18,34.9,16.09,20.21,4.3,19.03,14.98
2017,7.44,2.7,35.55,34.2,16.09,19.99,4.49,19.07,14.74
2018,7.94,2.68,36.85,33.53,16.85,19.79,4.83,19.27,14.61
2019,7.75,2.8,36.34,33.0,17.17,20.07,4.87,19.22,14.71
2020,7.99,2.83,35.6,36.08,18.67,20.88,5.56,20.34,15.88
2021,9.64,2.54,36.0,32.42,20.18,21.34,7.47,20.92,15.7
2022,10.82,2.48,34.63,32.71,21.19,21.79,8.93,21.36,15.25
2023,9.98,2.67,35.42,32.17,20.16,20.92,9.87,20.66,15.26
2024,10.32,2.91,32.08,33.17,21.64,22.71,11.41,21.39,16.07
"""
# China's share of world exports by class of manufactures. From 1995: CEPII BACI, six-digit products grouped into classes.
# 1978 to 1994: mirror data (other economies' imports from China as a share of their imports from the world, SITC Rev.1),
# scaled to meet the later series in 1995.
D = list(csv.DictReader(io.StringIO(EMBED))); X = [int(r["year"]) for r in D]
G = [("Garments, textiles and footwear", "Garments and textiles", GOLD), ("Electronics", "Electronics", NAVY), ("Other manufactures", "Other manufactures", "#7A7A7A"),
     ("Machinery and other transport", "Machinery", RED), ("Road vehicles", "Road vehicles", "#8E1F12"), ("Chemicals", "Chemicals", SKY)]
def plot(fig):
    ax = fig.add_axes([0.07, 0.07, 0.66, 0.91]); style_axes(ax, yticks=True); bands(ax); it = []
    for k, n, col in G:
        y = [num(r[k]) for r in D]; line(ax, X, y, col, lw=4.8); it.append((y[-1], col, f"{n}  {y[-1]:.0f}"))
    ends(ax, X[-1], it, 2.3, size=S_LABEL)
    ax.set_xlim(1978, 2024.4); ax.set_ylim(0, 41); ax.set_yticks([0, 10, 20, 30, 40]); ax.set_xticks([1978, 1990, 2001, 2008, 2018, 2024])
compose(plot, "China added machines and kept garments", "China's share of world exports, percent",
        "Source: CEPII BACI from 1995; UN Comtrade mirror data for 1978 to 1994, spliced in 1995.\n" + READ, os.path.join(HERE, NAME + ".png"))
with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="") as f:
    f.write(EMBED)
