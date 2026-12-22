# Chart 15: Change in India's SPI components, 2011 to 2025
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
NAME = "chart-15-spi-component-changes"
# India's SPI component scores (0-100), 2011 and 2025. Social Progress Imperative, 2026 Global Social Progress Index.
# HDI_LINK marks the four components that measure what an HDI dimension measures: health (nutrition and
# medical care; health) and schooling (basic education; advanced education).
COMPS = ['Nutrition and medical care', 'Water and sanitation', 'Housing', 'Safety', 'Basic education', 'Information and communications', 'Health', 'Environmental quality', 'Rights and voice', 'Freedom and choice', 'Inclusive society', 'Advanced education']
IND11 = [56.5, 49.84, 50.66, 74.35, 54.64, 43.99, 46.92, 43.61, 64.43, 56.19, 41.38, 33.12]
IND25 = [70.08, 66.47, 76.37, 76.34, 68.0, 63.36, 48.95, 38.56, 52.39, 63.9, 43.56, 37.48]
HDI_LINK = ['Advanced education', 'Basic education', 'Health', 'Nutrition and medical care']
D = [b - a for a, b in zip(IND11, IND25)]
ORDER = sorted(range(12), key=lambda k: D[k])

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax)
    for j, k in enumerate(ORDER):
        if j % 2 == 0:
            ax.axhspan(j - 0.5, j + 0.5, color=BAND, lw=0, zorder=0)
        c = NAVY if COMPS[k] in HDI_LINK else RED
        ax.barh(j, D[k], 0.62, color=c, zorder=3)
        ax.text(D[k] + (0.5 if D[k] >= 0 else -0.5), j, f"{D[k]:+.1f}", color=c, fontfamily=CALIBRI,
                fontweight="bold", fontsize=S_VALUE, ha="left" if D[k] >= 0 else "right", va="center")
        ax.text(-39, j, COMPS[k], color=LABEL, fontsize=S_LABEL, ha="left", va="center")
    ax.plot([0, 0], [11.5, -0.5], color=INK, lw=2.6, dashes=(1, 1.6), zorder=1)
    for y, c, lab in ((1, NAVY, "Measured by an HDI dimension"), (0, RED, "Outside the HDI")):
        ax.plot(5.2, y, "s", ms=17, color=c, zorder=3)
        ax.text(6.6, y, lab, color=c, fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE, ha="left", va="center")
    ax.set_xlim(-39, 31); ax.set_ylim(-0.5, 11.5)
    ax.set_xticks([-10, 0, 10, 20, 30]); ax.set_xticklabels(["-10", "0", "10", "20", "30"])

compose(plot, "The HDI sees neither India's biggest gains nor its losses",
        "Change in India's SPI component scores, 2011 to 2025, points",
        "Source: Social Progress Imperative, 2026 Global Social Progress Index.\nRead more: movingfrontiers.substack.com/india-a-less-uncertain-glory",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["component", "India 2011", "India 2025", "change", "measured by an HDI dimension"],
          [[COMPS[k], IND11[k], IND25[k], round(D[k], 2), "yes" if COMPS[k] in HDI_LINK else "no"] for k in range(12)])
