# 261202-fig-19-gender-gaps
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
NAME = "261202-fig-19-gender-gaps"
# Malaysia, women and men, latest year available between 2021 and 2024: UNDP, Human Development Report 2025
# (expected years of schooling; estimated earned income, thousand 2021 PPP dollars) and World Bank, World
# Development Indicators (gross tertiary enrollment; labor force participation, ages 15 and over).
#        indicator, women, men, how the pair is written out
DATA = [("Tertiary enrollment", 46, 32, "{w:.0f}% against {m:.0f}%"),
        ("Expected years\nof schooling", 13.8, 12.9, "{w:.1f} against {m:.1f} years"),
        ("Labor force\nparticipation", 52, 78, "{w:.0f}% against {m:.0f}%"),
        ("Earned income", 20.7, 32.4, "${w:.1f}k against ${m:.1f}k")]
REL = [100 * w / m for _, w, m, _ in DATA]

assert [round(r) for r in REL] == [144, 107, 67, 64], "women relative to men, men = 100"

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    y = np.arange(len(DATA))[::-1]
    for yi, (name, w, m, fmt), r in zip(y, DATA, REL):
        col = NAVY if r >= 100 else RED
        ax.barh(yi, r - 100, 0.56, left=100, color=col, lw=0, zorder=3)
        out = 1.5 if r >= 100 else -1.5
        ax.text(r + out, yi + 0.08, f"{r:.0f}", color=col, fontfamily=CALIBRI, fontweight="bold", fontsize=64 * PX,
                ha="left" if r >= 100 else "right", va="center")
        ax.text(100 - out, yi, fmt.format(w=w, m=m).replace("$", r"\$"), color=LABEL, fontfamily=CALIBRI, fontsize=44 * PX,
                ha="right" if r >= 100 else "left", va="center")
    ax.plot([100, 100], [-0.6, len(DATA) - 0.42], color=INK, lw=1.6, zorder=4)
    ax.text(100, len(DATA) - 0.36, "Men = 100", color=INK, fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE,
            ha="center", va="bottom")
    ax.text(101.5, len(DATA) - 0.36 + 0.0, "", color=NAVY)
    ax.text(150, len(DATA) - 0.36, "Women ahead", color=NAVY, fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE,
            ha="right", va="bottom")
    ax.text(58, len(DATA) - 0.36, "Women behind", color=RED, fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE,
            ha="left", va="bottom")
    ax.set_yticks(y); ax.set_yticklabels([d[0] for d in DATA], fontsize=S_LABEL, linespacing=1.1)
    ax.set_xlim(58, 150); ax.set_ylim(-0.6, len(DATA) + 0.05)
    ax.set_xticks([60, 80, 100, 120, 140])

compose(plot, "Ahead in school, behind at work",
        "Women relative to men in Malaysia, men = 100",
        "Source: UNDP, Human Development Report 2025; World Bank, World Development Indicators.\n"
        "Note: Latest year available between 2021 and 2024.\n"
        "Read more: movingfrontiers.substack.com/seeing-malaysia-differently",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["indicator", "women", "men", "women relative to men (men = 100)"],
          [[n.replace("\n", " "), w, m, round(r, 1)] for (n, w, m, _), r in zip(DATA, REL)])
