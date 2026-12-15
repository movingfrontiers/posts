# Chart 2: China at the door of high income
# GNI per capita (Atlas method) as a percentage of the World Bank high-income threshold of the same year.
# Self-sufficient: house style and data are inlined, no other files are read.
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
    if unit:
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
NAME = "chart-2-high-income-threshold"
# World Bank high-income threshold, GNI per capita in current US dollars (Atlas method), by calendar year of the income data.
# Source: World Bank historical classification thresholds (OGHIST) and the FY27 classification of July 2026.
THR = {1989: 6000.0, 1990: 7620.0, 1991: 7910.0, 1992: 8355.0, 1993: 8625.0, 1994: 8955.0, 1995: 9385.0, 1996: 9645.0, 1997: 9655.0, 1998: 9360.0, 1999: 9265.0, 2000: 9265.0, 2001: 9205.0, 2002: 9075.0, 2003: 9385.0, 2004: 10065.0, 2005: 10725.0, 2006: 11115.0, 2007: 11455.0, 2008: 11905.0, 2009: 12195.0, 2010: 12275.0, 2011: 12475.0, 2012: 12615.0, 2013: 12745.0, 2014: 12735.0, 2015: 12475.0, 2016: 12235.0, 2017: 12055.0, 2018: 12375.0, 2019: 12535.0, 2020: 12695.0, 2021: 13205.0, 2022: 13845.0, 2023: 14005.0, 2024: 13935.0, 2025: 14375.0}
# GNI per capita, Atlas method, current US dollars. World Development Indicators, update of 13 July 2026.
GNI = {'CHN': {1997: 760.0, 1998: 800.0, 1999: 860.0, 2000: 950.0, 2001: 1020.0, 2002: 1130.0, 2003: 1300.0, 2004: 1530.0, 2005: 1790.0, 2006: 2090.0, 2007: 2550.0, 2008: 3140.0, 2009: 3740.0, 2010: 4410.0, 2011: 5130.0, 2012: 6010.0, 2013: 6860.0, 2014: 7600.0, 2015: 8040.0, 2016: 8360.0, 2017: 8830.0, 2018: 9720.0, 2019: 10510.0, 2020: 10740.0, 2021: 12220.0, 2022: 13170.0, 2023: 13750.0, 2024: 13660.0, 2025: 14230.0}, 'MEX': {1990: 2820.0, 1991: 3280.0, 1992: 3810.0, 1993: 4640.0, 1994: 5540.0, 1995: 5110.0, 1996: 4900.0, 1997: 4930.0, 1998: 5340.0, 1999: 5850.0, 2000: 6570.0, 2001: 7100.0, 2002: 7490.0, 2003: 7780.0, 2004: 8240.0, 2005: 8490.0, 2006: 9140.0, 2007: 9720.0, 2008: 10260.0, 2009: 9230.0, 2010: 9470.0, 2011: 9760.0, 2012: 10500.0, 2013: 10710.0, 2014: 10950.0, 2015: 10580.0, 2016: 9740.0, 2017: 9270.0, 2018: 9560.0, 2019: 9860.0, 2020: 8920.0, 2021: 9880.0, 2022: 10730.0, 2023: 11990.0, 2024: 12760.0, 2025: 13730.0}, 'MYS': {1992: 2900.0, 1993: 3260.0, 1994: 3630.0, 1995: 4080.0, 1996: 4540.0, 1997: 4660.0, 1998: 3670.0, 1999: 3420.0, 2000: 3490.0, 2001: 3570.0, 2002: 3810.0, 2003: 4170.0, 2004: 4720.0, 2005: 5240.0, 2006: 5790.0, 2007: 6560.0, 2008: 7420.0, 2009: 7500.0, 2010: 8130.0, 2011: 8890.0, 2012: 9980.0, 2013: 10590.0, 2014: 10840.0, 2015: 10350.0, 2016: 9800.0, 2017: 9560.0, 2018: 10200.0, 2019: 10750.0, 2020: 10110.0, 2021: 10520.0, 2022: 11620.0, 2023: 11700.0, 2024: 11650.0, 2025: 12380.0}, 'BRA': {1989: 2630.0, 1990: 2470.0, 1991: 2510.0, 1992: 2330.0, 1993: 2310.0, 1994: 2620.0, 1995: 3440.0, 1996: 4420.0, 1997: 5110.0, 1998: 4980.0, 1999: 4230.0, 2000: 3950.0, 2001: 3370.0, 2002: 3120.0, 2003: 3010.0, 2004: 3370.0, 2005: 4030.0, 2006: 4890.0, 2007: 6240.0, 2008: 7680.0, 2009: 8400.0, 2010: 9750.0, 2011: 11210.0, 2012: 12460.0, 2013: 12950.0, 2014: 12280.0, 2015: 10330.0, 2016: 9050.0, 2017: 8830.0, 2018: 9320.0, 2019: 9410.0, 2020: 8080.0, 2021: 8060.0, 2022: 8440.0, 2023: 9310.0, 2024: 9930.0, 2025: 10550.0}}
SER = [("CHN", "China", RED), ("MEX", "Mexico", SKY), ("MYS", "Malaysia", NAVY), ("BRA", "Brazil", GOLD)]
UMIC_CHN = 2010                                   # year China became upper-middle-income

def pct(iso):
    ys = sorted(GNI[iso]); return ys, [100 * GNI[iso][y] / THR[y] for y in ys]

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    V = dict(fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE, linespacing=1.05)
    ax.plot([1989, 2025], [100, 100], color=INK, lw=2.6, dashes=(1, 1.6), zorder=1)
    ax.text(1989, 102.5, "High-income threshold", color=GREY_TXT, fontsize=S_TICK, ha="left", va="bottom")
    ends = []
    for iso, name, col in SER:
        x, y = pct(iso)
        ax.plot(x, y, color=col, lw=5.5 if iso == "CHN" else 4.8, solid_capstyle="round", zorder=4 if iso == "CHN" else 3)
        ax.plot(x[-1], y[-1], "o", color=col, ms=13, zorder=5)
        ends.append([y[-1], col, f"{name} {y[-1]:.0f}"])
    ends.sort(key=lambda e: e[0]); pos = [e[0] for e in ends]
    for k in range(1, len(pos)):
        pos[k] = max(pos[k], pos[k - 1] + 6.5)
    for (v, col, text), p in zip(ends, pos):
        ax.text(2026.2, p, text, color=col, ha="left", va="center", **V)
    x, y = pct("CHN"); k = x.index(UMIC_CHN)
    ax.plot(x[k], y[k], "o", color=RED, ms=13, zorder=5, mfc="white", mew=3.5)
    ax.text(x[k] + 1.0, y[k] - 3.5, f"Upper-middle-income\nfrom {UMIC_CHN}", color=RED, ha="left", va="top", **V)
    ax.set_xlim(1988, 2036); ax.set_ylim(0, 112)
    ax.set_xticks(range(1990, 2026, 5)); ax.set_yticks(range(0, 101, 25))

compose(plot, "China is at the door of high income",
        "GNI per capita as a percentage of the World Bank high-income threshold",
        "Source: World Bank, World Development Indicators (GNI per capita, Atlas method) and income classification thresholds, July 2026.\nNote: Lines for Brazil, Mexico and Malaysia start in the year each became upper-middle-income. China's starts in 1997.\nRead more: movingfrontiers.substack.com/ten-questions-china-economy",
        os.path.join(HERE, NAME + ".png"))
rows = []
for iso, name, col in SER:
    x, y = pct(iso); rows += [[yy, name, GNI[iso][yy], THR[yy], round(v, 1)] for yy, v in zip(x, y)]
write_csv(os.path.join(HERE, NAME + ".csv"),
          ["year", "economy", "GNI per capita (Atlas, US$)", "high-income threshold (US$)", "percent of threshold"], rows)
