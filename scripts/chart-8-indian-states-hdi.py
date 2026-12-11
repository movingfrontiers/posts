# Chart 8: Subnational HDI of Indian states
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
NAME = "chart-8-indian-states-hdi"
# Subnational Human Development Index, India, 2023: the 20 most populous states and territories (2011 census).
# Global Data Lab, Subnational HDI database version 10.2, which is scaled to the national values of the Human
# Development Report 2025 (India 0.685 in 2023). All 36 states and territories range from 0.614 (Bihar) to 0.806 (Goa).
import matplotlib.patheffects as pe
DATA = [("Uttar Pradesh", 0.648), ("Maharashtra", 0.738), ("Bihar", 0.614), ("West Bengal", 0.674), ("Madhya Pradesh", 0.649), ("Tamil Nadu", 0.734), ("Rajasthan", 0.692), ("Karnataka", 0.715), ("Gujarat", 0.686), ("Andhra Pradesh", 0.681), ("Odisha", 0.648), ("Telangana", 0.700), ("Kerala", 0.804), ("Jharkhand", 0.638), ("Assam", 0.654), ("Punjab", 0.740), ("Chhattisgarh", 0.664), ("Haryana", 0.738), ("Delhi", 0.779), ("Jammu and Kashmir", 0.763)]
INDIA = 0.685

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax)
    rows = sorted(DATA, key=lambda r: r[1])
    for y, (nm, v) in enumerate(rows):
        c = NAVY if v >= INDIA else SKY
        ax.plot([0.56, v], [y, y], color=c, lw=5, solid_capstyle="butt", zorder=2)
        ax.plot(v, y, "o", ms=17, color=c, zorder=3)
        ax.text(0.553, y, nm, color=LABEL, fontsize=S_TICK, ha="right", va="center")
        ax.text(v + 0.007, y, f"{v:.3f}", color=c, fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE, ha="left", va="center",
                zorder=5, path_effects=[pe.withStroke(linewidth=7, foreground="white")])
    ax.plot([INDIA, INDIA], [-0.6, len(rows) + 0.25], color=INK, lw=2.6, dashes=(1, 1.6), zorder=1)
    ax.text(INDIA, len(rows) + 0.45, "India 0.685", color=INK, fontsize=S_TICK, fontweight="bold", ha="center", va="bottom")
    ax.set_xlim(0.455, 0.84); ax.set_ylim(-0.7, len(rows) + 1.4)
    ax.spines["bottom"].set_bounds(0.56, 0.84)
    ax.set_xticks([0.6, 0.65, 0.7, 0.75, 0.8]); ax.set_xticklabels(["0.60", "0.65", "0.70", "0.75", "0.80"])

compose(plot, "Kerala and Bihar are 0.19 apart on the HDI",
        "Subnational Human Development Index, 20 most populous Indian states and territories, 2023",
        "Source: Global Data Lab, Subnational HDI database (version 10.2).\nNote: Values are for 2023 and consistent with the Human Development Report 2025, when India stood at 0.685. State values for 2025 are not yet available.\nRead more: movingfrontiers.substack.com/india-a-less-uncertain-glory",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["state or territory", "subnational HDI 2023"], [list(r) for r in DATA])
