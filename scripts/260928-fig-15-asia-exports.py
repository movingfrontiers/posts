# Figure 15: Exports to China by partner, twelve-month sums, December 2021 = 100
#
# General Administration of Customs of China, via the China International Trade Monitor, to August 2026. Exports are China's recorded imports
# from each partner, in current US dollars, valued cif.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 1980, 150, 200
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
NAME = "260928-fig-15-asia-exports"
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
,Japan,Korea,Taiwan,ASEAN,India,Australia
2019-12-01,83.2,81.3,68.7,71.5,64.1,73.7
2020-01-01,81.5,80.0,67.6,71.3,62.4,74.4
2020-02-01,82.0,80.3,68.4,72.2,62.7,74.4
2020-03-01,82.3,80.1,69.0,72.8,62.4,74.3
2020-04-01,81.9,79.1,69.8,72.5,60.2,74.4
2020-05-01,81.6,78.2,70.1,72.2,59.7,73.8
2020-06-01,82.2,78.8,71.2,73.1,63.2,73.6
2020-07-01,82.6,79.1,72.2,73.2,66.7,73.1
2020-08-01,82.5,79.0,73.4,73.3,68.8,71.1
2020-09-01,83.5,80.3,75.6,74.2,71.2,70.5
2020-10-01,83.9,80.3,77.1,74.4,73.0,70.9
2020-11-01,84.4,80.7,78.5,75.0,73.5,71.4
2020-12-01,85.4,81.2,80.3,76.4,74.5,70.8
2021-01-01,87.9,82.9,83.2,78.6,77.7,70.3
2021-02-01,88.3,83.7,84.2,79.5,79.1,71.8
2021-03-01,90.4,85.2,86.7,81.9,83.6,74.4
2021-04-01,92.3,87.1,88.2,84.2,91.0,77.4
2021-05-01,94.3,89.0,90.0,87.1,95.1,80.4
2021-06-01,95.9,90.7,92.1,89.3,95.9,83.6
2021-07-01,96.8,91.5,93.5,91.0,96.8,86.3
2021-08-01,98.0,93.4,95.2,92.7,97.9,92.0
2021-09-01,98.5,94.5,96.3,94.1,97.7,95.2
2021-10-01,99.2,96.1,96.8,95.6,97.9,96.7
2021-11-01,100.3,98.2,98.6,98.2,100.4,98.9
2021-12-01,100.0,100.0,100.0,100.0,100.0,100.0
2022-01-01,100.5,101.6,101.6,101.2,98.3,101.3
2022-02-01,101.0,102.3,102.6,101.8,97.3,100.6
2022-03-01,100.0,102.9,103.0,102.0,94.0,99.4
2022-04-01,98.7,102.4,103.6,102.4,87.6,97.0
2022-05-01,97.6,102.2,103.8,102.2,84.0,96.6
2022-06-01,96.3,101.6,103.3,102.7,81.6,95.2
2022-07-01,95.5,101.5,102.8,103.4,77.7,94.5
2022-08-01,94.9,100.8,101.5,103.9,74.4,91.0
2022-09-01,94.1,99.9,100.7,104.3,72.0,88.9
2022-10-01,93.3,98.7,100.3,104.7,68.6,87.7
2022-11-01,91.1,96.2,97.4,104.3,64.4,86.9
2022-12-01,89.7,93.7,95.5,103.5,62.4,86.8
2023-01-01,86.9,90.3,91.7,101.8,60.8,87.1
2023-02-01,86.3,89.1,90.6,102.3,60.9,89.1
2023-03-01,85.2,86.7,88.5,102.1,61.7,90.7
2023-04-01,84.0,84.6,86.2,101.6,63.3,92.2
2023-05-01,83.1,82.9,84.4,101.3,63.4,92.6
2023-06-01,82.0,81.7,83.2,100.9,62.2,93.1
2023-07-01,80.9,79.9,82.1,99.9,61.6,92.1
2023-08-01,79.6,78.1,81.5,99.4,62.0,92.1
2023-09-01,78.5,76.9,80.2,98.8,62.2,92.4
2023-10-01,77.9,76.2,80.0,99.6,63.7,93.2
2023-11-01,77.9,76.1,80.4,99.0,65.1,93.9
2023-12-01,78.0,76.1,79.7,98.8,66.2,95.6
2024-01-01,78.5,77.3,81.0,99.8,68.9,96.8
2024-02-01,77.4,77.0,80.4,99.2,69.7,96.1
2024-03-01,76.8,77.6,79.8,98.9,70.0,95.6
2024-04-01,77.1,78.6,80.7,99.3,69.6,95.0
2024-05-01,77.1,79.7,81.7,99.8,69.4,94.2
2024-06-01,76.4,80.2,81.6,99.4,69.0,93.4
2024-07-01,76.1,81.4,82.6,100.2,68.8,92.9
2024-08-01,76.0,82.2,83.4,100.6,67.8,91.4
2024-09-01,75.6,82.4,84.2,101.0,67.0,90.6
2024-10-01,75.6,83.3,85.3,100.3,65.9,89.9
2024-11-01,75.4,83.8,85.7,100.1,65.0,88.8
2024-12-01,75.9,85.2,86.7,100.6,64.7,87.5
2025-01-01,75.0,84.8,86.8,99.8,62.2,85.0
2025-02-01,75.3,85.1,87.7,100.4,60.8,83.0
2025-03-01,75.1,85.0,89.8,101.2,59.3,80.4
2025-04-01,75.3,85.5,90.7,101.4,59.4,80.1
2025-05-01,75.2,85.2,91.3,101.0,59.4,79.7
2025-06-01,75.9,85.2,91.5,101.0,60.1,79.0
2025-07-01,76.9,85.3,91.5,100.5,61.3,78.7
2025-08-01,77.6,85.5,91.0,100.2,62.0,79.0
2025-09-01,79.0,86.5,91.6,100.1,63.1,79.8
2025-10-01,79.4,86.5,90.9,99.7,65.6,79.7
2025-11-01,79.8,86.9,91.3,99.3,67.6,79.9
2025-12-01,80.0,87.7,91.8,98.8,70.5,80.2
2026-01-01,82.2,90.0,93.1,100.2,73.7,82.1
2026-02-01,82.6,92.0,94.2,100.7,74.5,84.2
2026-03-01,84.9,96.0,95.4,102.2,76.1,88.9
2026-04-01,86.4,100.6,97.2,104.7,78.0,91.2
2026-05-01,88.1,106.3,98.7,106.9,79.8,92.7
2026-06-01,90.4,112.2,101.5,109.1,82.3,97.1
2026-07-01,92.5,119.4,104.3,112.0,85.7,99.6
2026-08-01,93.8,127.2,107.4,114.9,88.4,102.5
"""
ROWS = list(csv.DictReader(CSV.splitlines())); X = np.array([int(r[""][:4]) + (int(r[""][5:7]) - 1) / 12 for r in ROWS])
SER = [("Korea", RED, RED), ("ASEAN", GOLD, "#8A6612"), ("Taiwan", "#3A8F85", "#2E7A71"), ("Australia", "#9AA3AF", "#666666"), ("Japan", NAVY, NAVY), ("India", SKY, "#3E6FA8")]

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True); ax.fill_between([2022, 2025.95], 55, 132, color=BAND, lw=0, zorder=0); T(ax, 2023.97, 131, "2022 to 2025", LABEL, 40 * PX, va="top", bold=False); end = []
    ax.plot([X[0], X[-1]], [100, 100], color=INK, lw=2.4, dashes=(1, 1.6), zorder=2)
    for n, c, tc in SER: v = [float(r[n]) for r in ROWS]; ax.plot(X, v, color=c, lw=5, solid_capstyle="round", zorder=3); end.append((v[-1], n, tc))
    end.sort(reverse=True)
    for (v, n, tc), y in zip(end, spread([e[0] for e in end], 5.4)): T(ax, X[-1] + 0.15, y, f"{n} {int(v + 0.5)}", tc, S_HEAD, "left")
    ax.set_xlim(X[0], X[-1] + 0.05); ax.set_ylim(55, 132); ax.set_yticks(range(60, 131, 20)); ax.set_xticks(range(2020, 2027))

compose(plot, "Through 2025 most of Asia sold less to China than in 2021, but 2026 has brought a rebound", "Exports to China, twelve-month sums, December 2021 = 100",
        "Source: General Administration of Customs of China, via the China International Trade Monitor.\n"
        "Note: Exports are China's recorded imports from each partner, in current US dollars, valued cif. Data to August 2026.\n"
        "Read more: movingfrontiers.substack.com/a-bigger-china",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
