# 261202-extra-regional-gaps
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
NAME = "261202-extra-regional-gaps"
# GDP per capita of the richest region as a multiple of the poorest, latest year available.
# Malaysia (states and federal territories): RAM Ratings, State Implicit Strength Report 2026, from
# Department of Statistics Malaysia data. Other economies: OECD regional statistics (large regions).
# Within Malaysia, Pulau Pinang stands at 4.4 times Kelantan and Selangor at 3.8 times.
#        economy, multiple, richest region, poorest region
DATA = [("Malaysia", 7.9, "Kuala Lumpur", "Kelantan"), ("Mexico", 6.1, "Campeche", "Chiapas"),
        ("Colombia", 5.8, "Bogotá", "Vichada"), ("Türkiye", 3.8, "Istanbul", "Southeast Anatolia"),
        ("Canada", 2.4, "Nunavut", "New Brunswick"), ("Germany", 2.4, "Hamburg", "Thuringia"),
        ("Australia", 2.0, "Western Australia", "Tasmania"), ("Japan", 1.4, "Southern Kanto", "Kyushu-Okinawa")]

assert DATA[0][0] == "Malaysia" and DATA[0][1] == max(d[1] for d in DATA) and round(DATA[0][1]) == 8
assert [d[1] for d in DATA] == sorted((d[1] for d in DATA), reverse=True)

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    y = np.arange(len(DATA))[::-1]
    for yi, (name, v, rich, poor) in zip(y, DATA):
        mys = name == "Malaysia"; col = RED if mys else NAVY
        ax.barh(yi, v, 0.62, color=col, lw=0, zorder=3)
        ax.text(v + 0.12, yi + 0.02, f"{v:.1f}", color=col, fontfamily=CALIBRI, fontweight="bold",
                fontsize=(64 if mys else 50) * PX, ha="left", va="center")
        ax.text(v + (0.95 if mys else 0.72), yi, f"{rich} against {poor}", color=LABEL, fontfamily=CALIBRI,
                fontsize=42 * PX, ha="left", va="center")
    ax.plot([1, 1], [-0.6, len(DATA) - 0.5], color="white", lw=2.6, dashes=(1, 1.6), zorder=4)
    ax.set_yticks(y); ax.set_yticklabels([d[0] for d in DATA], fontsize=S_LABEL)
    for t in ax.get_yticklabels():
        if t.get_text() == "Malaysia": t.set_color(RED); t.set_fontweight("bold")
    ax.set_xlim(0, 12.6); ax.set_ylim(-0.6, len(DATA) - 0.4)
    ax.set_xticks([0, 1, 2, 4, 6, 8]); ax.spines["bottom"].set_bounds(0, 8)

compose(plot, "Kuala Lumpur is 8 times Kelantan",
        "GDP per capita of the richest region as a multiple of the poorest",
        "Source: RAM Ratings, State Implicit Strength Report 2026; Department of Statistics Malaysia; OECD.\n"
        "Note: Latest year available. States and federal territories for Malaysia, large regions elsewhere.\n"
        "Read more: movingfrontiers.substack.com/seeing-malaysia-differently",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["economy", "richest region as a multiple of the poorest", "richest region", "poorest region"],
          [list(d) for d in DATA])
