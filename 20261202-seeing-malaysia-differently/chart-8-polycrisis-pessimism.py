# chart-8-polycrisis-pessimism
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
NAME = "chart-8-polycrisis-pessimism"
# World Economic Forum, Global Risks Perception Survey 2025-2026 (Global Risks Report 2026, Figure 1):
# "Which of the following best characterizes your outlook for the world over the following time
# periods?" Share of respondents, percent. Each row sums to 100.
HORIZONS = ["Short term (2 years)", "Long term (10 years)"]
CATS = ["Stormy", "Turbulent", "Unsettled", "Stable", "Calm"]          # worst to best, stacked upwards
DATA = {"Short term (2 years)": [8, 42, 40, 9, 1],
        "Long term (10 years)": [19, 38, 32, 10, 1]}
# Worst to best, hot to cool: house red, then orange and amber, then house sky and navy.
ORANGE, AMBER = "#EE8A45", "#F6CB6E"
FILL = [RED, ORANGE, AMBER, SKY, NAVY]
ON = ["#FFFFFF", INK, INK, INK, "#FFFFFF"]                             # label ink on each fill
XC = [0.5, 2.0]                                                        # column centres, width 1
MIN_IN = 4                                                             # thinner segments are labelled above the column

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax)
    for xc, h in zip(XC, HORIZONS):
        base = 0
        for name, v, c, on in zip(CATS, DATA[h], FILL, ON):
            if v:
                ax.bar(xc, v, 1.0, bottom=base, color=c, linewidth=0, zorder=3)
                if base:                                               # white rule between segments only
                    ax.plot([xc - 0.5, xc + 0.5], [base, base], color="white", lw=1.5, zorder=3.5,
                            solid_capstyle="butt")
            if v >= MIN_IN:
                ax.text(xc, base + v / 2, f"{name} {v}%", color=on, fontfamily=CALIBRI, fontweight="bold",
                        fontsize=S_VALUE, ha="center", va="center_baseline", zorder=4)
            else:
                ax.text(xc, 101.2, f"{name} {v}%", color=NAVY, fontfamily=CALIBRI, fontweight="bold",
                        fontsize=S_VALUE, ha="center", va="bottom", zorder=4)
            base += v
        worst = sum(DATA[h][:2])                                       # stormy plus turbulent
        x0, x1 = xc + 0.545, xc + 0.585
        ax.plot([x0, x1, x1, x0], [0.8, 0.8, worst - 0.8, worst - 0.8], color=RED, lw=2, zorder=3,
                solid_capstyle="butt", solid_joinstyle="miter")
        label = f"{worst}%" if xc == XC[0] else f"{worst}%\nstormy or\nturbulent"
        ax.text(x1 + 0.04, worst / 2, label, color=RED, fontfamily=CALIBRI, fontweight="bold",
                fontsize=S_HEAD, ha="left", va="center", linespacing=1.12, zorder=4)
    ax.set_xlim(0, 3.1); ax.set_ylim(0, 106); ax.spines["bottom"].set_zorder(6)
    ax.set_xticks(XC); ax.set_xticklabels(HORIZONS, fontsize=S_LABEL)

compose(plot, "Polycrisis pessimism galore",
        "Global outlook over the next 2 and 10 years, percent of survey respondents",
        "Source: World Economic Forum, Global Risks Perception Survey 2025-2026.\n"
        "Read more: movingfrontiers.substack.com/seeing-malaysia-differently",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["horizon"] + [c.lower() for c in CATS],
          [[h] + DATA[h] for h in HORIZONS])
