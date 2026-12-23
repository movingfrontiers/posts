# Figure 4: Rank of each economy among the five largest, 1820 to 2022
#
# Maddison Project Database 2023 (Bolt and van Zanden): real GDP, billions of 2011 international dollars, snapshots every ten years. Sparse
# benchmark years are interpolated in logs.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 1800, 150, 200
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
NAME = "260905-fig-4-top-five"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
year,rank,iso3,economy,gdp_bn_2011_intl_usd
1820,1,CHN,China,336.0
1820,2,IND,India,196.6
1820,3,GBR,United Kingdom,70.2
1820,4,FRA,France,56.5
1820,5,ITA,Italy,50.9
1830,1,CHN,China,346.0
1830,2,IND,India,205.4
1830,3,GBR,United Kingdom,85.7
1830,4,FRA,France,63.2
1830,5,DEU,Germany,57.3
1840,1,CHN,China,349.8
1840,2,IND,India,213.8
1840,3,GBR,United Kingdom,107.5
1840,4,FRA,France,79.4
1840,5,DEU,Germany,67.4
1850,1,CHN,China,353.5
1850,2,IND,India,223.3
1850,3,GBR,United Kingdom,117.7
1850,4,FRA,France,92.5
1850,5,USA,United States,85.6
1860,1,CHN,China,345.8
1860,2,IND,India,220.1
1860,3,GBR,United Kingdom,146.9
1860,4,USA,United States,140.2
1860,5,FRA,France,112.5
1870,1,CHN,China,338.3
1870,2,IND,India,215.0
1870,3,USA,United States,193.3
1870,4,GBR,United Kingdom,183.0
1870,5,SUN,USSR,141.5
1880,1,CHN,China,341.2
1880,2,USA,United States,315.7
1880,3,IND,India,228.1
1880,4,GBR,United Kingdom,207.6
1880,5,SUN,USSR,147.0
1890,1,USA,United States,421.9
1890,2,CHN,China,366.3
1890,3,IND,India,260.3
1890,4,GBR,United Kingdom,256.6
1890,5,DEU,Germany,184.2
1900,1,USA,United States,614.0
1900,2,CHN,China,388.8
1900,3,GBR,United Kingdom,312.5
1900,4,IND,India,271.7
1900,5,DEU,Germany,258.8
1910,1,USA,United States,894.0
1910,2,CHN,China,387.2
1910,3,GBR,United Kingdom,346.7
1910,4,IND,India,335.6
1910,5,DEU,Germany,335.6
1920,1,USA,United States,1085.2
1920,2,CHN,China,455.1
1920,3,GBR,United Kingdom,328.5
1920,4,IND,India,309.3
1920,5,DEU,Germany,271.4
1930,1,USA,United States,1322.6
1930,2,CHN,China,494.9
1930,3,DEU,Germany,412.2
1930,4,SUN,USSR,402.1
1930,5,GBR,United Kingdom,397.8
1940,1,USA,United States,1592.3
1940,2,SUN,USSR,669.6
1940,3,DEU,Germany,601.4
1940,4,GBR,United Kingdom,527.0
1940,5,CHN,China,501.0
1950,1,USA,United States,2320.6
1950,2,SUN,USSR,813.3
1950,3,GBR,United Kingdom,554.5
1950,4,CHN,China,436.9
1950,5,DEU,Germany,423.0
1960,1,USA,United States,3262.4
1960,2,SUN,USSR,1344.2
1960,3,DEU,Germany,890.2
1960,4,GBR,United Kingdom,721.7
1960,5,CHN,China,705.1
1970,1,USA,United States,4912.6
1970,2,SUN,USSR,2154.7
1970,3,JPN,Japan,1615.7
1970,4,DEU,Germany,1343.9
1970,5,CHN,China,1144.0
1980,1,USA,United States,6743.2
1980,2,SUN,USSR,2724.4
1980,3,JPN,Japan,2500.1
1980,4,CHN,China,1893.8
1980,5,DEU,Germany,1761.5
1990,1,USA,United States,9250.4
1990,2,JPN,Japan,3699.8
1990,3,CHN,China,3385.1
1990,4,SUN,USSR,3168.8
1990,5,DEU,Germany,2015.5
2000,1,USA,United States,12947.4
2000,2,CHN,China,5952.7
2000,3,JPN,Japan,4209.7
2000,4,IND,India,2804.5
2000,5,DEU,Germany,2718.6
2010,1,USA,United States,15239.6
2010,2,CHN,China,12858.8
2010,3,IND,India,5361.4
2010,4,JPN,Japan,4480.3
2010,5,DEU,Germany,3301.1
2020,1,CHN,China,24151.8
2020,2,USA,United States,18027.4
2020,3,IND,India,8945.3
2020,4,JPN,Japan,4626.7
2020,5,DEU,Germany,3742.7
2022,1,CHN,China,26966.0
2022,2,USA,United States,19493.2
2022,3,IND,India,10476.2
2022,4,JPN,Japan,4774.5
2022,5,DEU,Germany,3909.6
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
YEARS = sorted({int(r["year"]) for r in ROWS}); RANK = {(r["economy"], int(r["year"])): int(r["rank"]) for r in ROWS}
ORDER = ["China", "United States", "India", "USSR", "Japan", "United Kingdom", "Germany", "France", "Italy"]
assert set(ORDER) == {r["economy"] for r in ROWS}
FILL = {1: (NAVY, "white"), 2: ("#3D5C9E", "white"), 3: ("#7F9FCF", INK), 4: ("#B4C6E2", INK), 5: ("#DDE5F1", INK)}
REDS = {1: (RED, "white"), 2: ("#DC6B5D", "white"), 3: ("#E79A8F", INK), 4: ("#F0BFB8", INK), 5: ("#F8E0DC", INK)}

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True); n = len(ORDER)
    for (e, y), k in RANK.items():
        c, ink = (REDS if e == "China" else FILL)[k]; i, j = YEARS.index(y), n - 1 - ORDER.index(e)
        ax.add_patch(plt.Rectangle((i - 0.46, j - 0.42), 0.92, 0.84, facecolor=c, edgecolor="none")); T(ax, i, j, k, ink, 44 * PX, va="center_baseline")
    ax.set_xlim(-0.55, len(YEARS) - 0.45); ax.set_ylim(-0.6, n - 0.5); ax.set_yticks(range(n)); ax.set_yticklabels(ORDER[::-1], fontsize=S_LABEL)
    ax.get_yticklabels()[-1].set_color(RED); ax.get_yticklabels()[-1].set_fontweight("bold")
    show = [y for y in YEARS if y in (1820, 1850, 1880, 1910, 1940, 1970, 2000, 2022)]; ax.set_xticks([YEARS.index(y) for y in show]); ax.set_xticklabels(show)

compose(plot, "Two centuries of the Top Five", "Rank of each economy among the five largest, 1820 to 2022",
        "Source: Maddison Project Database 2023.\n"
        "Note: Snapshots every ten years of GDP in constant 2011 international dollars. Sparse benchmark years are interpolated.\n"
        "Read more: movingfrontiers.substack.com/when-did-china-become-the-worlds",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
