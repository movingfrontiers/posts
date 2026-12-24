# Figure 3: "Developed" and "developing" in the news, 2016 to 2026
#
# Media Cloud story index, January 2016 to July 2026, retrieved August 2026: twelve-month rolling shares, twelve outlets pooled.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2010, 150, 200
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
NAME = "260802-fig-3-terms-trend"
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

CSV = """\
month,stories_per_1000_developing_country_12m,stories_per_1000_developed_country_12m,stories_per_1000_high_income_country_12m
2017-01,1.932,1.175,0.152
2017-02,1.923,1.148,0.145
2017-03,1.89,1.133,0.143
2017-04,1.874,1.146,0.143
2017-05,1.836,1.139,0.134
2017-06,1.82,1.135,0.123
2017-07,1.861,1.16,0.114
2017-08,1.934,1.182,0.109
2017-09,1.914,1.178,0.109
2017-10,1.872,1.16,0.112
2017-11,1.827,1.16,0.118
2017-12,1.809,1.187,0.118
2018-01,1.845,1.202,0.123
2018-02,1.818,1.202,0.13
2018-03,1.818,1.198,0.13
2018-04,1.834,1.195,0.136
2018-05,1.883,1.225,0.141
2018-06,1.849,1.231,0.156
2018-07,1.791,1.209,0.156
2018-08,1.737,1.227,0.163
2018-09,1.758,1.24,0.17
2018-10,1.775,1.231,0.177
2018-11,1.818,1.2,0.183
2018-12,1.82,1.171,0.19
2019-01,1.865,1.202,0.199
2019-02,1.878,1.218,0.208
2019-03,1.887,1.216,0.217
2019-04,1.885,1.198,0.215
2019-05,1.843,1.175,0.215
2019-06,1.852,1.184,0.221
2019-07,1.874,1.173,0.239
2019-08,1.836,1.157,0.239
2019-09,1.8,1.148,0.239
2019-10,1.764,1.155,0.23
2019-11,1.697,1.137,0.224
2019-12,1.623,1.113,0.221
2020-01,1.552,1.088,0.215
2020-02,1.52,1.09,0.212
2020-03,1.507,1.128,0.203
2020-04,1.558,1.209,0.203
2020-05,1.672,1.256,0.199
2020-06,1.731,1.24,0.179
2020-07,1.753,1.249,0.172
2020-08,1.802,1.294,0.179
2020-09,1.829,1.319,0.186
2020-10,1.869,1.343,0.199
2020-11,1.937,1.361,0.212
2020-12,2.051,1.363,0.224
2021-01,2.17,1.37,0.242
2021-02,2.295,1.39,0.289
2021-03,2.407,1.39,0.327
2021-04,2.429,1.37,0.345
2021-05,2.438,1.384,0.374
2021-06,2.496,1.424,0.398
2021-07,2.541,1.426,0.414
2021-08,2.577,1.424,0.432
2021-09,2.662,1.451,0.461
2021-10,2.799,1.513,0.497
2021-11,3.061,1.657,0.528
2021-12,3.119,1.746,0.56
2022-01,3.012,1.746,0.564
2022-02,2.897,1.704,0.535
2022-03,2.788,1.67,0.519
2022-04,2.718,1.628,0.528
2022-05,2.638,1.576,0.524
2022-06,2.593,1.543,0.504
2022-07,2.561,1.498,0.474
2022-08,2.503,1.46,0.441
2022-09,2.405,1.422,0.396
2022-10,2.246,1.339,0.342
2022-11,2.089,1.26,0.3
2022-12,2.033,1.2,0.248
2023-01,2.033,1.191,0.224
2023-02,2.073,1.18,0.206
2023-03,2.082,1.189,0.199
2023-04,2.046,1.18,0.183
2023-05,2.028,1.166,0.172
2023-06,1.988,1.135,0.168
2023-07,2.035,1.153,0.177
2023-08,2.114,1.162,0.174
2023-09,2.196,1.175,0.17
2023-10,2.187,1.157,0.168
2023-11,2.109,1.113,0.177
2023-12,2.165,1.182,0.19
2024-01,2.181,1.213,0.192
2024-02,2.143,1.247,0.192
2024-03,2.111,1.238,0.194
2024-04,2.071,1.236,0.188
2024-05,2.042,1.238,0.194
2024-06,1.984,1.24,0.203
2024-07,1.876,1.213,0.208
2024-08,1.731,1.182,0.212
2024-09,1.554,1.117,0.203
2024-10,1.491,1.097,0.197
2024-11,1.455,1.079,0.194
2024-12,1.337,0.983,0.181
2025-01,1.283,0.92,0.174
2025-02,1.267,0.864,0.165
2025-03,1.254,0.817,0.156
2025-04,1.249,0.795,0.156
2025-05,1.2,0.779,0.159
2025-06,1.155,0.761,0.161
2025-07,1.126,0.73,0.154
2025-08,1.09,0.692,0.15
2025-09,1.03,0.669,0.15
2025-10,0.956,0.624,0.154
2025-11,0.889,0.573,0.147
2025-12,0.875,0.566,0.147
2026-01,0.839,0.551,0.147
2026-02,0.795,0.539,0.143
2026-03,0.763,0.517,0.141
2026-04,0.734,0.479,0.127
2026-05,0.701,0.452,0.116
2026-06,0.665,0.427,0.107
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
SERIES = [("stories_per_1000_developing_country_12m", "Developing\ncountry", RED), ("stories_per_1000_developed_country_12m", "Developed\ncountry", SKY),
          ("stories_per_1000_high_income_country_12m", "High-income\ncountry", NAVY)]
X = [int(r["month"][:4]) + (int(r["month"][5:7]) - 0.5) / 12 for r in ROWS]

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    for x, lab in ((2016 + 3.5 / 12, "WDI drops the\ndistinction, 2016"), (2020 + 2.5 / 12, "COVID-19")):
        ax.plot([x, x], [0, 3.3], color=INK, lw=2.6, dashes=(1, 1.6), zorder=1)
        ax.text(x + 0.12, 3.3, lab, color=LABEL, fontfamily=ARIAL, fontsize=S_TICK, ha="left", va="top", linespacing=1.15)
    ends = [float(ROWS[-1][c]) for c, _, _ in SERIES]
    pos = spread(ends, 0.38); lift = max(0, 0.22 - pos[-1])            # keep the lowest label clear of the axis
    for (c, lab, col), p in zip(SERIES, pos):
        v = [float(r[c]) for r in ROWS]
        ax.plot(X, v, color=col, lw=5.5, solid_capstyle="round", zorder=3)
        ax.plot(X[-1], v[-1], "o", color=col, ms=13, zorder=4)
        T(ax, X[-1] + 0.2, p + lift, lab, col, ha="left", linespacing=1.0)
    ax.set_xlim(2016, 2028.6); ax.set_ylim(0, 3.35)
    ax.set_xticks(range(2016, 2027, 2)); ax.set_yticks([0, 1, 2, 3])

compose(plot, "\"Developed\" and \"developing\" still rule the news", "Stories per 1,000 published, twelve outlets, rolling twelve months",
        "Source: Media Cloud story index, January 2016 to July 2026.\n"
        "Note: Dotted lines mark the April 2016 World Development Indicators, which dropped the developed and developing distinction, and the "
        "start of the pandemic in March 2020.\n"
        "Read more: movingfrontiers.substack.com/all-countries-are-developing-countries",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), list(ROWS[0]), [list(r.values()) for r in ROWS])
