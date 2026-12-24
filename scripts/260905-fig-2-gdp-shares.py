# Figure 2: Share of world GDP in 2025, market exchange rates and purchasing power parity
#
# IMF, World Economic Outlook, April 2026; World Bank income classification for 2025.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2200, 150, 200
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
NAME = "260905-fig-2-gdp-shares"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def spread(vals, gap):
    """Move label positions apart until neighbours are at least `gap` apart, keeping their order (high to low)."""
    p = list(vals)
    for _ in range(600):
        moved = False
        for i in range(len(p) - 1):
            d = gap - (p[i] - p[i + 1])
            if d > 1e-9:
                p[i] += d / 2; p[i + 1] -= d / 2; moved = True
        if not moved:
            break
    return p

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
iso3,country,income_group_2025,share_world_gdp_ppp_pct,share_world_gdp_mer_pct,price_level_index_us100,ppp_uplift_factor,gdp_ppp_bn_intl_usd,gdp_mer_bn_usd
CHN,China,UMIC,19.61,16.609,47.588,2.101,41241.951,19626.247
USA,US,HIC,14.63,26.037,100.0,1.0,30767.075,30767.075
IND,India,LMIC,8.206,3.314,22.693,4.407,17257.883,3916.312
RUS,Russia,HIC,3.441,2.19,35.762,2.796,7236.601,2587.938
JPN,Japan,HIC,3.333,3.753,63.273,1.58,7009.525,4435.163
DEU,Germany,HIC,2.939,4.272,81.67,1.224,6181.073,5048.059
IDN,Indonesia,UMIC,2.4,1.223,28.641,3.492,5047.517,1445.642
BRA,Brazil,UMIC,2.372,1.929,45.702,2.188,4988.607,2279.918
FRA,France,HIC,2.17,2.851,73.828,1.355,4563.23,3368.925
GBR,UK,HIC,2.165,3.388,87.919,1.137,4553.105,4003.022
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
D = {r["country"]: (float(r["share_world_gdp_mer_pct"]), float(r["share_world_gdp_ppp_pct"])) for r in ROWS}
COL = {"China": RED, "US": NAVY}; NAME_OF = {"US": "United States", "UK": "United Kingdom"}

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax); ax.set_xlim(-0.52, 1.52); ax.set_ylim(-0.6, 27)
    others = [k for k in D if k not in COL]
    for k in D:
        c = COL.get(k, "#A8AEB9"); hi = k in COL
        ax.plot([0, 1], D[k], color=c, lw=6 if hi else 3, zorder=4 if hi else 2, solid_capstyle="round"); ax.plot([0, 1], D[k], "o", color=c, ms=16 if hi else 9, zorder=5 if hi else 3)
    for side in (0, 1):
        for k in COL:
            T(ax, side + (0.045 if side else -0.045), D[k][side], f"{NAME_OF.get(k, k)} {D[k][side]:.1f}", COL[k], S_HEAD, "left" if side else "right")
        o = sorted(others, key=lambda k: -D[k][side]); p = spread([D[k][side] for k in o], 1.45); lift = max(0, 0.15 - p[-1])
        for k, y in zip(o, p):
            x = side + (0.085 if side else -0.085); y += lift
            ax.plot([side + (0.02 if side else -0.02), x], [D[k][side], y], color="#A8AEB9", lw=1.4, zorder=1)
            T(ax, x + (0.01 if side else -0.01), y, f"{NAME_OF.get(k, k)} {D[k][side]:.1f}", "#6F7683", 40 * PX, "left" if side else "right", bold=False)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["Market\nexchange rates", "Purchasing\npower parity"], fontsize=S_LABEL, linespacing=1.1)

compose(plot, "The global GDP share at PPP and market prices", "Percent of world GDP, 2025",
        "Source: IMF, World Economic Outlook, April 2026.\n"
        "Note: PPP is purchasing power parity. The figure shows the ten largest economies at PPP.\n"
        "Read more: movingfrontiers.substack.com/when-did-china-become-the-worlds",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
