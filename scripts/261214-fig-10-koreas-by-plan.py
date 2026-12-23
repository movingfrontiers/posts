# Chart 9: China keeps adding Koreas
# China's increase in GDP over each five-year period, expressed in multiples of Korea's GDP.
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
NAME = "261214-fig-10-koreas-by-plan"
# GDP, billions of current US dollars. IMF, World Economic Outlook, October 2026 (DataMapper NGDPD).
# 2000-2025 actual, 2026-2030 IMF projections.
CHN = {2000: 1223.77, 2001: 1355.048, 2002: 1489.832, 2003: 1683.911, 2004: 1984.197, 2005: 2318.292, 2006: 2792.072, 2007: 3605.73, 2008: 4669.735, 2009: 5189.893, 2010: 6193.268, 2011: 7674.918, 2012: 8673.435, 2013: 9747.148, 2014: 10675.635, 2015: 11279.165, 2016: 11459.78, 2017: 12550.474, 2018: 14144.681, 2019: 14581.031, 2020: 15003.3, 2021: 18194.575, 2022: 18346.879, 2023: 18367.061, 2024: 18928.994, 2025: 19626.191, 2026: 21546.403, 2027: 22939.132, 2028: 24234.521, 2029: 25657.941, 2030: 27081.473}
KOR = {2000: 597.802, 2001: 567.655, 2002: 649.747, 2003: 728.497, 2004: 822.583, 2005: 971.54, 2006: 1094.545, 2007: 1220.756, 2008: 1093.487, 2009: 982.854, 2010: 1192.722, 2011: 1307.239, 2012: 1335.344, 2013: 1434.67, 2014: 1556.252, 2015: 1539.212, 2016: 1578.816, 2017: 1710.197, 2018: 1824.251, 2019: 1751.046, 2020: 1744.455, 2021: 1943.893, 2022: 1802.76, 2023: 1843.95, 2024: 1880.777, 2025: 1881.748, 2026: 2245.847, 2027: 2539.463, 2028: 2681.311, 2029: 2805.778, 2030: 2930.688}
PER = [(2001, 2005), (2006, 2010), (2011, 2015), (2016, 2020), (2021, 2025), (2026, 2030)]
INC = [CHN[b] - CHN[a - 1] for a, b in PER]                  # China's increase over the period
VAL = [inc / KOR[b] for inc, (a, b) in zip(INC, PER)]         # in Koreas of the period's final year

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax)
    V = dict(fontfamily=CALIBRI, fontweight="bold", ha="center", va="bottom")
    cols = [NAVY if b <= 2025 else SKY for a, b in PER]
    ax.bar(range(len(PER)), VAL, 0.62, color=cols, zorder=2)
    for i, v in enumerate(VAL):
        ax.text(i, v + 0.05, f"{v:.1f}", color=cols[i], fontsize=S_HEAD, **V)
    ax.text(len(PER) - 1, VAL[-1] + 0.42, "IMF\nprojection", color=SKY, fontsize=S_VALUE, linespacing=1.05, **V)
    ax.set_xlim(-0.55, len(PER) - 0.45); ax.set_ylim(0, 3.75)
    ax.set_xticks(range(len(PER))); ax.set_xticklabels([f"{a}-{str(b)[2:]}" for a, b in PER])

compose(plot, "China keeps adding Koreas",
        "Increase in China's GDP over five years, in multiples of Korea's GDP",
        "Source: IMF, World Economic Outlook, October 2026.\nNote: Current US dollars. Each increase is divided by Korea's GDP in the final year of the period.\nRead more: movingfrontiers.substack.com/ten-questions-china-economy",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"),
          ["period", "China GDP increase (US$ bn)", "Korea GDP in final year (US$ bn)", "Koreas added", "status"],
          [[f"{a} to {b}", round(inc, 1), KOR[b], round(v, 2), "actual" if b <= 2025 else "IMF projection"]
           for (a, b), inc, v in zip(PER, INC, VAL)])
