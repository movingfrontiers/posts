# Chart 3: Four perspectives on China and the United States
# China as a percentage of the United States on GDP and GDP per capita, each at purchasing power parity and
# at market exchange rates. Self-sufficient: house style and data are inlined, no other files are read.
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
NAME = "chart-4-four-perspectives"
# IMF, World Economic Outlook, October 2026 (DataMapper PPPGDP, NGDPD, PPPPC, NGDPDPC).
# GDP in billions, GDP per capita in units; PPP series in current international dollars, market-rate series in
# current US dollars. 1980-2025 actual, 2026-2031 IMF projections.
YEARS = list(range(1980, 2032))
CHN_PPPGDP = [272.666, 313.686, 363.046, 418.006, 498.923, 584.191, 648.993, 742.889, 855.225, 926.09, 998.104, 1137.147, 1329.114, 1550.224, 1790.78, 2029.733, 2272.927, 2527.583, 2758.784, 3014.854, 3347.448, 3707.58, 4112.135, 4617.736, 5221.553, 6001.198, 6969.729, 8171.751, 9131.953, 10056.106, 11255.877, 12573.851, 13813.093, 15139.826, 16557.447, 17883.962, 19277.15, 20974.552, 22862.47, 24777.566, 25777.239, 29438.24, 32522.058, 35555.608, 38289.661, 41260.875, 44554.951, 47798.799, 50739.356, 53598.093, 56423.955, 59287.314]
USA_PPPGDP = [2857.325, 3207.025, 3343.8, 3634.025, 4037.65, 4339, 4579.625, 4855.25, 5236.425, 5641.6, 5963.125, 6158.125, 6520.325, 6858.55, 7287.25, 7639.75, 8073.125, 8577.55, 9062.825, 9631.175, 10250.95, 10581.925, 10929.1, 11456.45, 12217.175, 13039.2, 13815.6, 14474.25, 14769.85, 14478.05, 15048.975, 15599.725, 16253.95, 16880.675, 17608.125, 18295, 18804.9, 19612.1, 20656.525, 21539.975, 21375.275, 23745.85, 26059.725, 27825.875, 29381.025, 30861.3, 32642.373, 34441.607, 35877.138, 37245.98, 38604.62, 39960.668]
CHN_NGDPD = [306.687, 290.054, 284.458, 305.34, 314.328, 310.399, 301.063, 327.676, 408.555, 457.105, 395.334, 414.609, 494.97, 621.665, 566.932, 738.192, 868.521, 967.756, 1037.116, 1103.837, 1223.77, 1355.048, 1489.832, 1683.911, 1984.197, 2318.292, 2792.072, 3605.73, 4669.735, 5189.893, 6193.268, 7674.918, 8673.435, 9747.148, 10675.635, 11279.165, 11459.78, 12550.474, 14144.681, 14581.031, 15003.3, 18194.575, 18346.879, 18367.061, 18928.994, 19626.191, 21546.403, 22939.132, 24234.521, 25657.941, 27081.473, 28553.669]
USA_NGDPD = [2857.325, 3207.025, 3343.8, 3634.025, 4037.65, 4339, 4579.625, 4855.25, 5236.425, 5641.6, 5963.125, 6158.125, 6520.325, 6858.55, 7287.25, 7639.75, 8073.125, 8577.55, 9062.825, 9631.175, 10250.95, 10581.925, 10929.1, 11456.45, 12217.175, 13039.2, 13815.6, 14474.25, 14769.85, 14478.05, 15048.975, 15599.725, 16253.95, 16880.675, 17608.125, 18295, 18804.9, 19612.1, 20656.525, 21539.975, 21375.275, 23745.85, 26059.725, 27825.875, 29381.025, 30861.3, 32642.373, 34441.607, 35877.138, 37245.98, 38604.62, 39960.668]
CHN_PPPPC = [276.244, 313.46, 357.139, 405.8, 478.093, 551.899, 603.675, 679.679, 770.293, 821.701, 872.979, 981.797, 1134.337, 1308.018, 1494.184, 1675.79, 1857.133, 2044.54, 2211.255, 2396.812, 2641.131, 2905.012, 3201.276, 3573.352, 4016.95, 4589.616, 5302.271, 6184.676, 6876.367, 7535.486, 8394.208, 9319.763, 10162.514, 11073.114, 12029.007, 12928.85, 13845.344, 14980.646, 16267.474, 17571.745, 18254.283, 20839.757, 23036.698, 25222.647, 27188.954, 29369.471, 31785.615, 34178.031, 36372.051, 38526.907, 40677.942, 42877.328]
USA_PPPPC = [12552.943, 13948.701, 14404.994, 15513.679, 17086.441, 18199.32, 19034.766, 20000.968, 21375.999, 22814.077, 23847.977, 24302.776, 25392.931, 26364.192, 27674.021, 28671.48, 29946.973, 31440.087, 32833.666, 34496.241, 36312.782, 37101.453, 37945.761, 39405.354, 41641.617, 44034.256, 46216.853, 47943.353, 48470.553, 47102.428, 48586.288, 50008.108, 51736.738, 53363.904, 55263.817, 57006.926, 58179.697, 60292.978, 63165.278, 65561.32, 64517.998, 71426.491, 77964.325, 82578.755, 86417.491, 90266.752, 95212.135, 100207.5, 104104.12, 107769.593, 111370.82, 114954.565]
CHN_NGDPDPC = [310.71, 289.846, 279.829, 296.424, 301.204, 293.241, 280.04, 299.795, 367.981, 405.58, 345.774, 357.968, 422.434, 524.536, 473.035, 609.467, 709.64, 782.809, 831.282, 877.551, 965.553, 1061.725, 1159.827, 1303.064, 1526.446, 1772.991, 2124.089, 2728.947, 3516.314, 3889.017, 4618.705, 5688.664, 6381.186, 7128.965, 7755.863, 8154.045, 8230.709, 8963.92, 10064.451, 10340.57, 10624.663, 12880.203, 12995.841, 13029.334, 13441.215, 13969.913, 15371.258, 16402.386, 17372.299, 18443.214, 19523.952, 20650.371]
USA_NGDPDPC = [12552.943, 13948.701, 14404.994, 15513.679, 17086.441, 18199.32, 19034.766, 20000.968, 21375.999, 22814.077, 23847.977, 24302.776, 25392.931, 26364.192, 27674.021, 28671.48, 29946.973, 31440.087, 32833.666, 34496.241, 36312.782, 37101.453, 37945.761, 39405.354, 41641.617, 44034.256, 46216.853, 47943.353, 48470.553, 47102.428, 48586.288, 50008.108, 51736.738, 53363.904, 55263.817, 57006.926, 58179.697, 60292.978, 63165.278, 65561.32, 64517.998, 71426.491, 77964.325, 82578.755, 86417.491, 90266.752, 95212.135, 100207.5, 104104.12, 107769.593, 111370.82, 114954.565]

LAST = 2025                                   # last actual year
X = np.array(YEARS); K = YEARS.index(LAST)
def pct(c, u): return 100 * np.array(c) / np.array(u)
SER = [("GDP, PPP", NAVY, pct(CHN_PPPGDP, USA_PPPGDP)),
       ("GDP, market rates", RED, pct(CHN_NGDPD, USA_NGDPD)),
       ("GDP per capita,\nPPP", SKY, pct(CHN_PPPPC, USA_PPPPC)),
       ("GDP per capita,\nmarket rates", GOLD, pct(CHN_NGDPDPC, USA_NGDPDPC))]

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    V = dict(fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE)
    ax.plot([X[0], X[-1]], [100, 100], color=INK, lw=2.6, dashes=(1, 1.6), zorder=1)
    ax.text(X[0], 102.5, "Parity with the United States", color=GREY_TXT, fontsize=S_TICK, ha="left", va="bottom")
    VAL = {0: ("right", "bottom", -1.0, 3.0, f"{{:.0f}} in {LAST}"), 1: ("center", "top", 0.0, -4.0, "{:.0f}"),
           2: ("center", "bottom", 0.0, 3.0, "{:.0f}"), 3: ("center", "bottom", 0.0, 3.0, "{:.0f}")}
    for i, (name, col, y) in enumerate(SER):
        ax.plot(X[:K + 1], y[:K + 1], color=col, lw=5.5, solid_capstyle="round", zorder=3)
        ax.plot(X[K:], y[K:], color=col, lw=5.5, dashes=(1.2, 1.2), zorder=3)
        ax.plot(X[K], y[K], "o", color=col, ms=13, zorder=4)
        ha, va, dx, dy, fmt = VAL[i]
        ax.text(X[K] + dx, y[K] + dy, fmt.format(y[K]), color=col, ha=ha, va=va, **V)
        ax.text(X[-1] + 1.2, y[-1], name, color=col, ha="left", va="center", linespacing=1.05, **V)
    ppp = SER[0][2]; j = int(np.argmax(ppp >= 100))          # first year at or above parity
    ax.plot(X[j], ppp[j], "o", color=NAVY, ms=13, zorder=4, mfc="white", mew=3.5)
    ax.plot([X[j] - 0.9, 2005.5], [ppp[j] + 2.2, 124.5], color=NAVY, lw=2, zorder=2)
    ax.text(2005, 125, f"China passes\nthe US in {X[j]}", color=NAVY, ha="right", va="center", linespacing=1.05, **V)
    ax.set_xlim(1978.8, 2047.5); ax.set_ylim(0, 160)
    ax.set_xticks(range(1980, 2031, 10)); ax.set_yticks(range(0, 151, 50))

compose(plot, "Four perspectives on China and the US",
        "China's GDP and GDP per capita as a percentage of the United States",
        "Source: IMF, World Economic Outlook, October 2026.\nNote: PPP is purchasing power parity. Dotted lines are IMF projections.\nRead more: movingfrontiers.substack.com/ten-questions-china-economy",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"),
          ["year", "GDP PPP (% of US)", "GDP market rates (% of US)", "GDP per capita PPP (% of US)",
           "GDP per capita market rates (% of US)", "status"],
          [[int(x)] + [round(float(s[2][i]), 2) for s in SER] + ["actual" if x <= LAST else "IMF projection"]
           for i, x in enumerate(X)])
