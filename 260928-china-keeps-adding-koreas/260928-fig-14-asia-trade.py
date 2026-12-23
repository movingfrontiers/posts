# Figure 14: China's trade with Japan, Korea, Taiwan, ASEAN, India and Australia combined, twelve-month sums
#
# General Administration of Customs of China, via the China International Trade Monitor, to August 2026. Asia's exports to China are China's recorded
# imports from these partners, valued cif.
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
NAME = "260928-fig-14-asia-trade"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
,china_exports_to_partners,china_imports_from_partners
2012-12-01,566.3,777.8
2013-01-01,575.9,793.6
2013-02-01,578.3,782.8
2013-03-01,579.5,789.2
2013-04-01,587.3,799.7
2013-05-01,589.4,800.1
2013-06-01,591.0,797.8
2013-07-01,595.2,802.7
2013-08-01,601.7,802.6
2013-09-01,602.4,803.5
2013-10-01,605.7,807.2
2013-11-01,610.0,811.1
2013-12-01,612.4,816.9
2014-01-01,620.8,822.8
2014-02-01,616.2,826.6
2014-03-01,619.4,819.9
2014-04-01,621.6,818.6
2014-05-01,625.7,817.1
2014-06-01,628.6,822.1
2014-07-01,635.6,821.7
2014-08-01,639.5,821.3
2014-09-01,644.1,831.9
2014-10-01,649.4,836.8
2014-11-01,654.3,830.7
2014-12-01,661.6,829.0
2015-01-01,661.7,817.2
2015-02-01,679.0,810.2
2015-03-01,673.0,804.5
2015-04-01,669.6,796.1
2015-05-01,668.0,787.9
2015-06-01,670.4,785.5
2015-07-01,668.1,781.5
2015-08-01,665.8,774.1
2015-09-01,667.0,755.6
2015-10-01,664.2,744.1
2015-11-01,662.0,742.6
2015-12-01,660.1,738.1
2016-01-01,652.9,728.7
2016-02-01,640.6,722.6
2016-03-01,645.7,718.2
2016-04-01,644.9,713.0
2016-05-01,644.5,713.1
2016-06-01,641.8,709.1
2016-07-01,638.3,701.6
2016-08-01,637.7,706.0
2016-09-01,633.0,708.2
2016-10-01,630.0,711.0
2016-11-01,629.2,716.3
2016-12-01,628.4,722.7
2017-01-01,630.4,731.2
2017-02-01,630.5,748.8
2017-03-01,636.9,759.6
2017-04-01,641.0,767.5
2017-05-01,643.8,775.4
2017-06-01,646.9,785.4
2017-07-01,649.6,793.6
2017-08-01,652.8,802.3
2017-09-01,657.4,816.0
2017-10-01,661.6,827.0
2017-11-01,671.0,841.0
2017-12-01,677.2,845.8
2018-01-01,683.7,866.7
2018-02-01,696.0,868.2
2018-03-01,695.5,879.5
2018-04-01,703.9,891.6
2018-05-01,712.4,908.2
2018-06-01,720.0,916.8
2018-07-01,727.6,935.8
2018-08-01,733.0,946.8
2018-09-01,740.4,956.6
2018-10-01,747.8,967.7
2018-11-01,750.3,965.1
2018-12-01,752.2,953.9
2019-01-01,759.0,951.2
2019-02-01,752.7,947.0
2019-03-01,762.6,941.0
2019-04-01,759.1,943.6
2019-05-01,760.7,937.6
2019-06-01,764.3,932.6
2019-07-01,770.1,928.1
2019-08-01,773.6,928.1
2019-09-01,775.6,923.3
2019-10-01,779.7,919.5
2019-11-01,783.8,922.0
2019-12-01,792.6,937.1
2020-01-01,790.6,927.9
2020-02-01,778.4,935.3
2020-03-01,780.4,939.3
2020-04-01,785.6,936.7
2020-05-01,782.6,932.5
2020-06-01,780.6,942.0
2020-07-01,784.1,946.3
2020-08-01,789.1,947.0
2020-09-01,795.2,960.4
2020-10-01,800.5,966.8
2020-11-01,808.8,975.8
2020-12-01,821.3,988.5
2021-01-01,839.9,1012.8
2021-02-01,871.3,1024.7
2021-03-01,882.2,1053.3
2021-04-01,903.8,1081.0
2021-05-01,924.0,1111.3
2021-06-01,945.0,1137.1
2021-07-01,958.4,1155.8
2021-08-01,975.7,1183.2
2021-09-01,992.0,1199.6
2021-10-01,1009.0,1214.2
2021-11-01,1028.4,1239.9
2021-12-01,1042.5,1255.6
2022-01-01,1061.7,1270.4
2022-02-01,1064.3,1276.5
2022-03-01,1076.8,1274.8
2022-04-01,1081.6,1268.2
2022-05-01,1100.6,1263.4
2022-06-01,1123.5,1257.2
2022-07-01,1147.5,1254.9
2022-08-01,1161.3,1244.0
2022-09-01,1178.3,1236.2
2022-10-01,1187.4,1229.6
2022-11-01,1186.2,1208.5
2022-12-01,1187.3,1191.6
2023-01-01,1177.8,1162.1
2023-02-01,1191.3,1160.8
2023-03-01,1207.4,1150.2
2023-04-01,1211.1,1138.7
2023-05-01,1194.8,1127.8
2023-06-01,1176.1,1118.8
2023-07-01,1155.0,1104.3
2023-08-01,1142.3,1094.5
2023-09-01,1130.6,1084.4
2023-10-01,1118.8,1086.3
2023-11-01,1113.9,1086.0
2023-12-01,1108.7,1086.8
2024-01-01,1114.4,1100.3
2024-02-01,1104.0,1092.8
2024-03-01,1094.4,1089.2
2024-04-01,1095.1,1094.7
2024-05-01,1106.4,1100.5
2024-06-01,1115.5,1096.6
2024-07-01,1121.9,1103.5
2024-08-01,1127.9,1105.9
2024-09-01,1126.4,1107.2
2024-10-01,1135.1,1108.1
2024-11-01,1143.3,1106.6
2024-12-01,1152.8,1112.8
2025-01-01,1155.0,1102.8
2025-02-01,1158.7,1105.1
2025-03-01,1168.1,1108.2
2025-04-01,1182.7,1112.2
2025-05-01,1193.3,1110.5
2025-06-01,1202.8,1111.5
2025-07-01,1214.6,1111.9
2025-08-01,1228.5,1112.0
2025-09-01,1239.6,1119.6
2025-10-01,1244.2,1117.4
2025-11-01,1253.3,1119.8
2025-12-01,1264.4,1122.4
2026-01-01,1281.2,1144.5
2026-02-01,1307.8,1158.1
2026-03-01,1319.3,1188.7
2026-04-01,1336.6,1219.7
2026-05-01,1363.4,1251.0
2026-06-01,1398.9,1291.7
2026-07-01,1432.1,1334.9
2026-08-01,1462.5,1379.2
"""
ROWS = list(csv.DictReader(CSV.splitlines())); X = np.array([int(r[""][:4]) + (int(r[""][5:7]) - 1) / 12 for r in ROWS])
A, C = (np.array([float(r[c]) for r in ROWS]) for c in ("china_imports_from_partners", "china_exports_to_partners"))

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    ax.fill_between(X, C, A, where=A >= C, interpolate=True, color=GOLD, alpha=0.35, lw=0, zorder=1); ax.fill_between(X, C, A, where=A < C, interpolate=True, color=RED, alpha=0.2, lw=0, zorder=1)
    for v, c in ((A, NAVY), (C, RED)): ax.plot(X, v, color=c, lw=5.5, solid_capstyle="round", zorder=3)
    T(ax, X[-1] + 0.2, C[-1] + 38, "China's exports\nto Asia", RED, ha="left", linespacing=1.0); T(ax, X[-1] + 0.2, A[-1] - 52, "Asia's exports\nto China", NAVY, ha="left", linespacing=1.0)
    T(ax, 2014.6, 965, "Asia in surplus\nwith China", "#8A6612", linespacing=1.05); T(ax, 2024.5, 1300, "China in\nsurplus", RED, linespacing=1.05)
    for d, up in (("2022-06-01", 1), ("2025-12-01", -1)): i = [r[""] for r in ROWS].index(d); ax.plot(X[i], A[i], "o", color=NAVY, ms=15, zorder=5); T(ax, X[i], A[i] + 26 * up, f"{A[i]:,.0f}", NAVY, S_HEAD, va="bottom" if up > 0 else "top")
    ax.set_xlim(X[0], X[-1] + 0.05); ax.set_ylim(400, 1530); ax.set_yticks([400, 600, 800, 1000, 1200, 1400]); ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}")); ax.set_xticks(range(2014, 2027, 2))

compose(plot, "Asia used to sell more to China than it bought from it, but since 2023 the balance has reversed", "Trade of China with Asia, billions of US dollars, twelve-month sums",
        "Source: General Administration of Customs of China, via the China International Trade Monitor.\n"
        "Note: Asia is Japan, Korea, Taiwan, ASEAN, India and Australia. Its exports are China's recorded imports, valued cif. Data to August 2026.\n"
        "Read more: movingfrontiers.substack.com/a-bigger-china",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
