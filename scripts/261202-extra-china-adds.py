# 261202-extra-china-adds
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
NAME = "261202-extra-china-adds"
from matplotlib.patches import FancyBboxPatch, Rectangle
# World and China GDP in current US$ billion (NGDPD): IMF, World Economic Outlook, April 2026.
# Actual to 2025, IMF projection from 2026.
#        year, world, China
WRAW = [(1999, 33174.9, 1101.1), (2000, 34340.7, 1220.3), (2001, 34087.1, 1351.4), (2002, 35167.2, 1486.6),
        (2003, 39475.2, 1680.9), (2004, 44430.3, 1979.0), (2005, 48151.4, 2326.6), (2006, 52185.4, 2798.8),
        (2007, 58933.9, 3613.6), (2008, 64727.5, 4655.6), (2009, 61316.3, 5176.5), (2010, 67114.7, 6138.9),
        (2011, 74540.2, 7628.4), (2012, 75990.9, 8682.5), (2013, 78261.7, 9787.5), (2014, 80461.0, 10702.5),
        (2015, 75935.1, 11305.6), (2016, 77184.8, 11452.0), (2017, 82081.8, 12516.2), (2018, 87167.9, 14107.9),
        (2019, 88478.3, 14593.5), (2020, 86191.6, 15110.2), (2021, 98435.2, 18183.5), (2022, 102670.4, 18337.8),
        (2023, 107245.6, 18366.9), (2024, 111598.6, 18945.1), (2025, 118175.5, 19626.2), (2026, 126295.3, 20851.6),
        (2027, 131890.7, 21929.0), (2028, 138128.9, 23260.0), (2029, 144669.1, 24662.8), (2030, 151388.8, 26046.8)]
WORLD = {y: w for y, w, c in WRAW}; CHINA = {y: c for y, w, c in WRAW}
PER = [(2001, 2005), (2006, 2010), (2011, 2015), (2016, 2020), (2021, 2025), (2026, 2030)]
PROJ_FROM = 2026
# China's increase in GDP over the period, as a percent of world GDP in the period's final year
VALS = [100 * (CHINA[b] - CHINA[a - 1]) / WORLD[b] for a, b in PER]

assert [round(v, 1) for v in VALS] == [2.3, 5.7, 6.8, 4.4, 3.8, 4.2], "the shares quoted in the post"
assert CHINA[2025] > 19000, "China is close to a 20 trillion dollar economy"

def plot(fig):
    w, h = fig.get_size_inches() * DPI                   # work in pixels so that the squares stay square
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    lab_w, val_w, head = 390, 200, 110
    row = (h - head) / len(PER); pitch = min(row, (w - lab_w - val_w) / 7.0); side = 0.84 * pitch
    for i, ((a, b), v) in enumerate(zip(PER, VALS)):
        yc = h - head - (i + 0.5) * row; col = SKY if a >= PROJ_FROM else NAVY
        ax.text(0, yc, f"{a} to {b}", color=LABEL, fontfamily=ARIAL, fontsize=S_LABEL, ha="left", va="center")
        full, frac = int(v), v - int(v)
        for k in range(full + 1):
            x0 = lab_w + k * pitch
            shape = FancyBboxPatch((x0, yc - side / 2), side, side, boxstyle=f"round,pad=0,rounding_size={0.12 * side}",
                                   fc=col if k < full else "white", ec=col, lw=2.2, zorder=3)
            ax.add_patch(shape)
            if k == full:                                # the partial square fills from the left
                part = Rectangle((x0, yc - side / 2), side * frac, side, fc=col, ec="none", zorder=4)
                ax.add_patch(part); part.set_clip_path(shape)
        ax.text(lab_w + (full + 1) * pitch + 12, yc, f"{v:.1f}%", color=col, fontfamily=CALIBRI, fontweight="bold",
                fontsize=S_HEAD, ha="left", va="center")
    ax.text(lab_w, h, "One square is 1 percent of world GDP", color=GREY_TXT, fontfamily=CALIBRI, fontsize=42 * PX,
            ha="left", va="top")
    t = ax.text(w, h, "IMF projection", color=LABEL, fontfamily=CALIBRI, fontsize=42 * PX, ha="right", va="top")
    fig.canvas.draw(); bb = t.get_window_extent()
    ax.add_patch(Rectangle((bb.x0 - 52, bb.y0 + 2), 36, 36, fc=SKY, ec="none"))

compose(plot, "A slower China still adds plenty",
        "China's five-year increase in GDP as a percent of world GDP in the final year",
        "Source: IMF, World Economic Outlook, April 2026.\n"
        "Note: Current US dollars.\n"
        "Read more: movingfrontiers.substack.com/seeing-malaysia-differently",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"),
          ["period", "China GDP at start (US$ bn, year before the period)", "China GDP at end (US$ bn)",
           "world GDP at end (US$ bn)", "increase as % of world GDP in final year", "status"],
          [[f"{a} to {b}", CHINA[a - 1], CHINA[b], WORLD[b], round(v, 2), "projection" if a >= PROJ_FROM else "actual"]
           for (a, b), v in zip(PER, VALS)])
