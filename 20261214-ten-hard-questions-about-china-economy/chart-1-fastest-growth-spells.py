# Chart 1: fastest 47-year growth spells by economy, with China's official and discounted record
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
NAME = "chart-1-fastest-growth-spells"
# Fastest 47-year spell of growth in real GDP per capita for each economy, searched over a common
# period that starts in 1950 and ends in 2025 (average annual rate, percent).
# Other economies: Maddison Project Database 2023 (GDP per capita in 2011 international dollars at
# purchasing power parity), extended from 2022 to 2025 with real GDP growth and population from the
# IMF World Economic Outlook (October 2026). The sample is the 138 economies, other than China, with
# complete annual data from 1950 to 2025; the 14 fastest and the median are shown.
# China, official: real GDP growth at constant prices from the IMF World Economic Outlook (1980 to 2025)
# and the National Bureau of Statistics (1979), divided by population growth. China, cut by a third:
# the same calculation with official GDP growth reduced by one third in every year.
ROWS = [
    ("Equatorial Guinea", 1961, 2008, 8.16, "other"),
    ("China, official", 1978, 2025, 7.94, "china"),
    ("Oman", 1966, 2013, 7.38, "other"),
    ("Botswana", 1964, 2011, 6.81, "other"),
    ("Korea", 1950, 1997, 6.70, "other"),
    ("Libya", 1961, 2008, 6.34, "other"),
    ("Singapore", 1964, 2011, 6.11, "other"),
    ("Taiwan, China", 1960, 2007, 6.09, "other"),
    ("Malta", 1953, 2000, 5.33, "other"),
    ("Mongolia", 1972, 2019, 5.24, "other"),
    ("Japan", 1950, 1997, 5.19, "other"),
    ("China, cut by a third", 1978, 2025, 5.04, "china"),
    ("Eswatini", 1959, 2006, 4.73, "other"),
    ("Lao PDR", 1978, 2025, 4.68, "other"),
    ("Seychelles", 1970, 2017, 4.66, "other"),
    ("Hong Kong SAR", 1951, 1998, 4.62, "other"),
    ("Median, 138 economies", None, None, 2.62, "median"),
]
GREY = "#7A7A7A"

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    n = len(ROWS); y = np.arange(n)[::-1]
    for yi, (name, y0, y1, v, kind) in zip(y, ROWS):
        col = RED if kind == "china" else GREY if kind == "median" else NAVY
        ax.barh(yi, v, 0.7, color=col, zorder=3)
        ax.text(v + 0.12, yi, f"{v:.1f}", color=col, fontfamily=CALIBRI, fontweight="bold",
                fontsize=S_VALUE, va="center", ha="left")
        if y0:
            ax.text(0.15, yi, f"{y0}–{y1}", color="white", fontfamily=CALIBRI,
                    fontsize=S_TICK, va="center", ha="left", zorder=4)
    ax.set_yticks(y); ax.set_yticklabels([r[0] for r in ROWS], fontsize=S_LABEL)
    for t, r in zip(ax.get_yticklabels(), ROWS):
        if r[4] == "china": t.set_color(RED); t.set_fontweight("bold")
        if r[4] == "median": t.set_color(GREY)
    ax.set_xlim(0, 9.2); ax.set_ylim(-0.6, n - 0.4); ax.set_xticks(range(0, 9, 2))

compose(plot, "China's record survives a large discount",
        "Real GDP per capita, fastest 47-year growth spell since 1950, percent a year",
        "Source: Maddison Project Database 2023; IMF, World Economic Outlook; National Bureau of Statistics of China.\n"
        "Note: GDP per capita at constant prices: 2011 international dollars at purchasing power parity in the Maddison "
        "series, constant yuan in China's official series. The 14 fastest of 138 economies with data from 1950, extended "
        "from 2022 to 2025 with IMF growth rates. The lower China bar cuts official GDP growth by a third in every year.\n"
        "Read more: movingfrontiers.substack.com/ten-questions-china-economy",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["economy", "start", "end", "growth in real GDP per capita (% a year)", "type"],
          [[r[0], r[1] or "", r[2] or "", r[3], r[4]] for r in ROWS])
