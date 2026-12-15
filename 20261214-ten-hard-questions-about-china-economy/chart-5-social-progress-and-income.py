# Chart 4: Social progress and income, seven economies
# Social Progress Index against GDP per capita, 2011 to 2025, for China and six comparators.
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
NAME = "chart-5-social-progress-and-income"
# {economy: {year: (Social Progress Index score, GDP per capita in international dollars)}}
# Social Progress Imperative, 2026 Global Social Progress Index.
D = {'BRA': {2011: (68.01, 18062.2), 2012: (68.95, 18627.8), 2013: (69.24, 18832.2), 2014: (69.01, 19241.5), 2015: (69.27, 19183.2), 2016: (69.71, 18357.1), 2017: (69.4, 17620.9), 2018: (69.69, 17724.5), 2019: (69.38, 17917.7), 2020: (68.85, 18018.6), 2021: (69.52, 17327.5), 2022: (69.5, 18075.7), 2023: (70.02, 18554.0), 2024: (72.13, 19079.8), 2025: (72.74, 19647.9)}, 'CHN': {2011: (59.94, 10476.3), 2012: (61.22, 11405.0), 2013: (61.83, 12217.9), 2014: (62.42, 13080.8), 2015: (62.91, 13968.6), 2016: (63.75, 14856.8), 2017: (64.22, 15772.8), 2018: (64.88, 16758.0), 2019: (65.71, 17806.8), 2020: (66.88, 18820.5), 2021: (68.22, 19215.2), 2022: (69.11, 20843.3), 2023: (68.69, 21499.4), 2024: (68.68, 22687.1), 2025: (68.82, 23845.6)}, 'IDN': {2011: (59.95, 8848.2), 2012: (61.3, 9275.0), 2013: (61.87, 9708.6), 2014: (61.73, 10121.8), 2015: (62.18, 10504.4), 2016: (62.92, 10893.7), 2017: (63.59, 11319.7), 2018: (64.6, 11772.6), 2019: (65.11, 12262.2), 2020: (65.85, 12757.8), 2021: (65.83, 12388.5), 2022: (66.28, 12757.1), 2023: (66.62, 13334.3), 2024: (67.42, 13890.0), 2025: (68.11, 14470.4)}, 'IND': {2011: (51.3, 5059.3), 2012: (51.83, 5249.5), 2013: (52.3, 5460.4), 2014: (52.73, 5732.2), 2015: (53.44, 6079.8), 2016: (53.91, 6488.1), 2017: (54.41, 6940.6), 2018: (55.35, 7326.6), 2019: (56.03, 7714.3), 2020: (56.39, 7930.1), 2021: (57.26, 7399.5), 2022: (58.12, 8050.0), 2023: (57.65, 8594.4), 2024: (58.31, 9301.8), 2025: (58.79, 9817.1)}, 'JPN': {2011: (84.88, 40881.8), 2012: (85.48, 40967.3), 2013: (85.56, 41596.9), 2014: (85.99, 42492.2), 2015: (86.08, 42674.7), 2016: (86.11, 43386.7), 2017: (86.36, 43736.1), 2018: (86.64, 44505.3), 2019: (86.7, 44848.5), 2020: (86.72, 44730.9), 2021: (86.89, 42992.5), 2022: (86.91, 44355.3), 2023: (86.95, 44972.3), 2024: (86.99, 45858.7), 2025: (87.23, 46097.4)}, 'KOR': {2011: (82.12, 37611.0), 2012: (82.46, 38698.5), 2013: (82.57, 39420.4), 2014: (82.29, 40483.3), 2015: (82.39, 41518.1), 2016: (82.57, 42459.9), 2017: (82.74, 43538.0), 2018: (83.68, 44787.6), 2019: (84.06, 45890.4), 2020: (84.56, 46757.3), 2021: (85.38, 46361.6), 2022: (85.71, 48419.6), 2023: (85.39, 49777.9), 2024: (85.08, 50414.2), 2025: (85.14, 50414.2)}, 'USA': {2011: (84.17, 59789.4), 2012: (84.32, 60245.5), 2013: (84.34, 61134.5), 2014: (83.95, 61958.7), 2015: (84.04, 63018.8), 2016: (83.97, 64359.5), 2017: (84.02, 65017.7), 2018: (83.59, 66155.6), 2019: (83.56, 67719.8), 2020: (83.46, 69112.6), 2021: (83.35, 67342.1), 2022: (82.37, 71307.4), 2023: (81.72, 72679.3), 2024: (81.35, 74158.7), 2025: (81.76, 75491.6)}}
#        code   label             colour     label position at the 2025 dot: (dx factor, dy, ha, va)
SER = [("JPN", "Japan",          NAVY,      (1.0, 1.6, "center", "bottom")),
       ("KOR", "Korea",          SKY,       (0.86, -4.2, "center", "top")),
       ("USA", "United States",  "#7A7A7A", (1.0, -1.7, "center", "top")),
       ("BRA", "Brazil",         "#2E8B57", (1.07, 0.0, "left", "center")),
       ("CHN", "China",          RED,       (1.07, 0.0, "left", "center")),
       ("IDN", "Indonesia",      "#9C6B3F", (0.94, 1.5, "right", "center")),
       ("IND", "India",          GOLD,      (1.05, -1.3, "left", "top"))]

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True); ax.set_xscale("log")
    for iso, name, col, (fx, dy, ha, va) in SER:
        ys = sorted(D[iso]); s = [D[iso][y][0] for y in ys]; g = [D[iso][y][1] for y in ys]
        main = iso == "CHN"
        ax.plot(g, s, color=col, lw=5.5 if main else 4.2, solid_capstyle="round", zorder=4 if main else 3)
        ax.plot(g[0], s[0], "o", color=col, ms=13, zorder=5, mfc="white", mew=3.5)
        ax.plot(g[-1], s[-1], "o", color=col, ms=13, zorder=5)
        ax.text(g[-1] * fx, s[-1] + dy, f"{name} {s[-1]:.0f}", color=col, fontfamily=CALIBRI, fontweight="bold",
                fontsize=S_VALUE, ha=ha, va=va)
    ax.set_xlim(4300, 150000); ax.set_ylim(48, 92)
    ax.set_xticks([5000, 10000, 20000, 40000, 80000]); ax.set_xticklabels(["5,000", "10,000", "20,000", "40,000", "80,000"])
    ax.minorticks_off(); ax.set_yticks(range(50, 91, 10))

compose(plot, "China's social progress is up nine points",
        "Social Progress Index and GDP per capita (log scale), 2011 to 2025",
        "Source: Social Progress Imperative, 2026 Global Social Progress Index.\nNote: The index runs from 0 to 100. Open dots mark 2011 and solid dots 2025. GDP per capita is in international dollars.\nRead more: movingfrontiers.substack.com/ten-questions-china-economy",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["economy", "year", "Social Progress Index", "GDP per capita (international $)"],
          [[name, y, D[iso][y][0], D[iso][y][1]] for iso, name, col, _ in SER for y in sorted(D[iso])])
