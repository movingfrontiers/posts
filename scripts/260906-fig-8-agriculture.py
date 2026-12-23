# Figure 8: Agriculture's share of employment and of value added
#
# World Bank, World Development Indicators: SL.AGR.EMPL.ZS for 2025 (modelled estimates of the International Labour Organization) and
# NV.AGR.TOTL.ZS for 2024. Peer groups as in figure 4.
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
NAME = "260906-fig-8-agriculture"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def key(ax, items, y=1.04, size=42, step=44, x0=0.0, up=None):
    """One row of colour keys above the plot, laid out in pixels (up: pixels above the axes). Items are (label, colour, mark); mark is s, o, l, t, d or D."""
    fig = ax.figure; fig.canvas.draw(); box = ax.get_window_extent(); r = fig.canvas.get_renderer()
    y = y if up is None else 1 + up / box.height
    x = x0 * box.width; tr = ax.transAxes; X = lambda p: p / box.width
    for lab, col, mark in items:
        if mark == "s":
            ax.add_patch(plt.Rectangle((X(x), y - 13 / box.height), X(26), 26 / box.height, transform=tr, facecolor=col,
                                       edgecolor="none", clip_on=False)); x += 37
        elif mark in "ltd":
            ax.plot([X(x), X(x + 62)], [y, y], transform=tr, color=col, lw=2 if mark == "t" else 5, clip_on=False, solid_capstyle="butt",
                    dashes=(1.6, 1.0) if mark == "d" else (None, None)); x += 76
        else:
            ax.plot(X(x + 13), y, mark, transform=tr, mfc=col, mec=INK if mark == "D" else "none", ms=9, clip_on=False); x += 37
        t = ax.text(X(x), y, lab, transform=tr, color=LABEL, fontfamily=CALIBRI, fontsize=size * PX, ha="left", va="center_baseline")
        x = t.get_window_extent(r).x1 - box.x0 + step

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
economy,employment,value_added,gap_pp,panel
Bangladesh,44.26,11.16,33.1,regional comparators
India,41.63,17.57,24.06,regional comparators
Pakistan,36.23,23.73,12.5,regional comparators
Cambodia,33.4,16.58,16.82,regional comparators
Thailand,28.56,8.89,19.67,regional comparators
Indonesia,27.3,12.61,14.69,regional comparators
Sri Lanka,25.86,8.37,17.49,regional comparators
Vietnam,25.04,12.03,13.01,regional comparators
Nepal,22.91,21.67,1.24,regional comparators
China,21.68,6.8,14.88,regional comparators
Philippines,20.49,9.09,11.4,regional comparators
Malaysia,9.18,8.13,1.05,regional comparators
"Korea, Rep.",5.1,1.46,3.64,regional comparators
Kenya,45.79,22.44,23.35,structural peers
Côte d'Ivoire,45.37,15.86,29.51,structural peers
Ghana,34.57,20.58,13.99,structural peers
Ecuador,32.48,9.24,23.24,structural peers
Senegal,29.58,15.57,14.01,structural peers
Guatemala,29.05,9.66,19.39,structural peers
Sri Lanka,25.86,8.37,17.49,structural peers
Bolivia,24.71,8.83,15.88,structural peers
Peru,23.13,7.47,15.66,structural peers
Philippines,20.49,9.09,11.4,structural peers
Paraguay,15.97,11.25,4.72,structural peers
El Salvador,13.85,4.51,9.34,structural peers
Costa Rica,11.49,3.43,8.06,structural peers
Dominican Rep.,7.01,4.45,2.56,structural peers
"""
ROWS = list(csv.DictReader(CSV.splitlines()))

def plot(fig):
    axes = fig.subplots(1, 2, gridspec_kw=dict(left=0, right=1, bottom=0, top=1, wspace=0.62))
    for ax, p, head in zip(axes, ("structural peers", "regional comparators"), ("Structural peers", "Regional comparators")):
        rows = [r for r in ROWS if r["panel"] == p]; ys = np.arange(len(rows))[::-1] + (14 - len(rows)); style_axes(ax, yticks=True)
        ax.set_xlim(-5, 56); ax.set_ylim(-0.6, 13.6)
        for y, r in zip(ys, rows):
            e, v = float(r["employment"]), float(r["value_added"]); s = 1 if e >= v else -1; hi = r["country"] if "country" in r else r["economy"]
            if hi == "Sri Lanka": ax.add_patch(plt.Rectangle((-5, y - 0.45), 61, 0.9, facecolor=BAND, edgecolor="none", zorder=0))
            ax.plot([v, e], [y, y], color="#A8AEB9", lw=4, zorder=2); ax.plot(v, y, "o", color=NAVY, ms=14, zorder=3); ax.plot(e, y, "o", color=RED, ms=14, zorder=4)
            T(ax, v - s * 2.7, y, int(v + 0.5), NAVY, 42 * PX, "right" if s > 0 else "left", "center_baseline"); T(ax, e + s * 2.7, y, int(e + 0.5), RED, 42 * PX, "left" if s > 0 else "right", "center_baseline")
        ax.set_yticks(ys); ax.set_yticklabels([r["economy"] for r in rows], fontsize=S_TICK); ax.set_xticks([0, 20, 40])
        for t in ax.get_yticklabels():
            if t.get_text() == "Sri Lanka": t.set_fontweight("bold"); t.set_color(INK)
        ax.text(0, 1.015, head, transform=ax.transAxes, color=INK, fontfamily=ARIAL, fontweight="bold", fontsize=46 * PX, ha="left", va="bottom")
    key(axes[0], [("Share of value added", NAVY, "o"), ("Share of employment", RED, "o")], up=125)

compose(plot, "Agriculture represents a quarter of Sri Lanka's workers and a twelfth of its output", "Agriculture's share of value added and employment, percent",
        "Source: World Bank, World Development Indicators.\n"
        "Note: Employment is for 2025 (modelled estimates of the International Labour Organization), value added for 2024. Structural peers are closest "
        "to Sri Lanka in size, income, governance, market access and openness, not in farming.\n"
        "Read more: movingfrontiers.substack.com/sri-lankas-opportunity",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
