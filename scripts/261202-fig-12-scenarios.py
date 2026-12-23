# 261202-fig-12-scenarios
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
NAME = "261202-fig-12-scenarios"
import matplotlib.patheffects as pe
# Malaysia, GNI per capita, Atlas method, current US$, 1990 to 2025: World Bank WDI, July 2026 release.
GNI = {1990: 2420, 1991: 2590, 1992: 2900, 1993: 3260, 1994: 3630, 1995: 4080, 1996: 4540, 1997: 4660, 1998: 3670,
       1999: 3420, 2000: 3490, 2001: 3570, 2002: 3810, 2003: 4170, 2004: 4720, 2005: 5240, 2006: 5790, 2007: 6560,
       2008: 7420, 2009: 7500, 2010: 8130, 2011: 8890, 2012: 9980, 2013: 10590, 2014: 10840, 2015: 10350, 2016: 9800,
       2017: 9560, 2018: 10200, 2019: 10750, 2020: 10110, 2021: 10520, 2022: 11620, 2023: 11700, 2024: 11650, 2025: 12380}
# High-income threshold: an economy is high income when its GNI per capita exceeds this value. World Bank OGHIST, 1 July 2026.
THR = {1990: 7620, 1991: 7910, 1992: 8355, 1993: 8625, 1994: 8955, 1995: 9385, 1996: 9645, 1997: 9655, 1998: 9360,
       1999: 9265, 2000: 9265, 2001: 9205, 2002: 9075, 2003: 9385, 2004: 10065, 2005: 10725, 2006: 11115, 2007: 11455,
       2008: 11905, 2009: 12195, 2010: 12275, 2011: 12475, 2012: 12615, 2013: 12745, 2014: 12735, 2015: 12475,
       2016: 12235, 2017: 12055, 2018: 12375, 2019: 12535, 2020: 12695, 2021: 13205, 2022: 13845, 2023: 14005,
       2024: 13935, 2025: 14375}
# Annual rise assumed for the threshold beyond 2025: the median annual increase of the three World Bank income
# thresholds over 2016 to 2025. The high-income threshold alone gives 1.285 percent, which would move the
# slower path's crossing from 2039 to 2040; the faster path crosses in 2031 either way.
DRIFT = 0.01244
LAST, END = 2025, 2040
RATES = [GNI[y] / GNI[y - 1] - 1 for y in range(LAST - 9, LAST + 1)]
R5, R10 = float(np.median(RATES[-5:])), float(np.median(RATES))      # median growth of the last five and ten years

def thr(y): return THR[y] if y <= LAST else THR[LAST] * (1 + DRIFT) ** (y - LAST)
def path(rate): return {y: GNI[LAST] * (1 + rate) ** (y - LAST) for y in range(LAST, END + 1)}
def crossing(p): return next(y for y in range(LAST + 1, END + 1) if p[y] > thr(y))
P5, P10 = path(R5), path(R10); HIT5, HIT10 = crossing(P5), crossing(P10)

assert round(100 * R5, 1) == 4.1 and round(100 * R10, 1) == 2.4, "the two growth rates quoted in the post"
assert (HIT5, HIT10) == (2031, 2039), "the crossing years quoted in the post"
assert round(100 * GNI[LAST] / THR[LAST]) == 86, "Malaysia stands at 86 percent of the threshold"

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True); ax.set_yscale("log")
    halo = [pe.withStroke(linewidth=5, foreground="white")]
    PALE = "#E08878"
    ax.axvspan(LAST, END, color=BAND, lw=0, zorder=0)
    ax.text(LAST + 0.6, 2650, "Extrapolation", color=GREY_TXT, fontfamily=CALIBRI, fontsize=40 * PX, ha="left", va="center")
    hist = list(range(1990, LAST + 1)); fut = list(range(LAST, END + 1))
    ax.plot(hist, [thr(y) for y in hist], color=INK, lw=2.8, zorder=3)
    ax.plot(fut, [thr(y) for y in fut], color=INK, lw=2.8, dashes=(1, 1.6), zorder=3)
    ax.text(1990.5, 11900, "High-income threshold", color=INK, fontfamily=CALIBRI, fontweight="bold",
            fontsize=S_VALUE, ha="left", va="bottom")
    ax.plot(hist, [GNI[y] for y in hist], color=RED, lw=4.4, solid_capstyle="round", zorder=5)
    ax.text(1996.2, GNI[1995] * 0.80, "Malaysia", color=RED, fontfamily=CALIBRI, fontweight="bold", fontsize=S_HEAD,
            ha="left", va="top")
    for p, col, hit, rate, word, dy in ((P10, PALE, HIT10, R10, "ten", 0.93), (P5, RED, HIT5, R5, "five", 1.0)):
        ax.plot(fut, [p[y] for y in fut], color=col, lw=3.6, dashes=(3, 1.6), zorder=4)
        ax.plot(hit, p[hit], "o", ms=17, mfc="white", mec=col, mew=3.4, zorder=6)
        up = col == RED                                  # the first crossing is labelled above, the second below
        ax.text(hit - (0.6 if up else 1.3), p[hit] * (1.07 if up else 0.905), f"{hit}", color=col if up else "#C96A58",
                fontfamily=CALIBRI, fontweight="bold", fontsize=S_HEAD, ha="right", va="bottom" if up else "top", zorder=7)
        ax.text(END + 0.7, p[END] * dy, f"{100 * rate:.1f}% a year\n{word}-year median",
                color=col if col == RED else "#C96A58", fontfamily=CALIBRI, fontweight="bold", fontsize=42 * PX,
                ha="left", va="center", linespacing=1.05)
    ax.plot(LAST, GNI[LAST], "o", ms=13, color=RED, zorder=6)
    ax.text(LAST + 0.9, GNI[LAST] * 0.86, f"${GNI[LAST]:,} in {LAST},\n86 percent of\nthe threshold", color=RED,
            fontfamily=CALIBRI, fontweight="bold", fontsize=42 * PX, ha="left", va="top", linespacing=1.05)
    ax.set_xlim(1989.5, 2051.5); ax.set_ylim(2300, 25500)
    ticks = [2500, 5000, 10000, 20000]
    ax.set_yticks(ticks); ax.set_yticklabels([f"${t:,}" for t in ticks]); ax.minorticks_off()
    ax.set_xticks(range(1990, 2041, 10)); ax.spines["bottom"].set_bounds(1989.5, 2040)

compose(plot, "Malaysia's journey to high income",
        "GNI per capita, Atlas method, current US$, log scale",
        "Source: World Bank OGHIST, WDI and author's calculations.\n"
        "Note: This is a mechanical extrapolation of past growth patterns. The threshold beyond 2025 rises at 1.244 "
        "percent a year, the median annual increase of the income thresholds over the past decade.\n"
        "Read more: movingfrontiers.substack.com/seeing-malaysia-differently",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"),
          ["year", "GNI per capita (Atlas US$)", "path at five-year median growth", "path at ten-year median growth",
           "high-income threshold (US$)", "threshold status"],
          [[y, GNI.get(y, ""), round(P5[y], 1) if y >= LAST else "", round(P10[y], 1) if y >= LAST else "",
            round(thr(y), 1), "official" if y <= LAST else "projected"] for y in range(1990, END + 1)])
