# Figure 1: Top performers in PISA 2025, share of students and number of top science performers
#
# OECD (2026), PISA 2025 Results (Volume I), Table I.1 and Figure I.1.4. Numbers are the published share of the global pool of 1,875,018 top
# science performers. Systems below the published shares hold fewer than 9,400 each.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 3180, 150, 200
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
NAME = "260923-fig-1-top-performers"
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
system,top_performers_any_subject_pct,share_of_global_top_science_pool_pct,top_science_performers_estimated,asia_pacific
B-S-J-Z (China),55.5,27.2,510005,1
United States,17.8,24.7,463129,0
Japan,27.1,8.7,163127,1
United Kingdom,18.2,4.7,88126,0
Türkiye,11.1,3.6,67501,0
Germany,14.0,3.6,67501,0
Korea,28.1,3.3,61876,1
France,9.8,2.7,50625,0
Canada,17.4,2.2,41250,0
Chinese Taipei,35.0,1.9,35625,1
Australia,18.2,1.8,33750,1
Poland,14.4,1.5,28125,0
Italy,10.1,1.2,22500,0
Brazil,1.8,1.1,20625,0
Spain,7.0,1.0,18750,0
Viet Nam,4.2,0.9,16875,1
Netherlands,15.7,0.8,15000,0
Singapore,42.3,0.6,11250,1
Sweden,14.1,0.5,9375,0
Thailand,1.2,,under 9400,1
Malaysia,0.8,,under 9400,1
Philippines,0.3,,under 9400,1
Indonesia,0.1,,under 9400,1
Cambodia,0.0,,under 9400,1
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
num = lambda s: float(s) if s.replace(".", "").isdigit() else None

def panel(ax, title, rows, val, fmt, top, name):
    style_axes(ax, yticks=True); n = len(rows)
    for y, r in zip(range(n - 1, -1, -1), rows):
        v = val(r) or 0; ax.barh(y, v, 0.72, color=RED if r["asia_pacific"] == "1" else NAVY, lw=0, zorder=3)
        T(ax, v + top * 0.015, y, fmt(val(r)), LABEL, 42 * PX, "left", "center_baseline", bold=False)
    ax.set_yticks(range(n - 1, -1, -1)); ax.set_yticklabels([name(r["system"]) for r in rows], fontsize=40 * PX)
    for t, r in zip(ax.get_yticklabels(), rows):
        if r["asia_pacific"] == "1": t.set_color(RED); t.set_fontweight("bold")
    ax.set_xlim(0, top); ax.set_ylim(-0.6, n - 0.4); ax.text(0, 1.004, title, transform=ax.transAxes, color=INK, fontfamily=ARIAL, fontweight="bold", fontsize=42 * PX, ha="left", va="bottom", linespacing=1.1)

def plot(fig):
    a = fig.add_axes([0, 0, 0.40, 1]); b = fig.add_axes([0.60, 0, 0.40, 1])
    k = lambda r: num(r["top_science_performers_estimated"])
    panel(a, "Any subject, percent\nof students", sorted(ROWS[::-1], key=lambda r: -float(r["top_performers_any_subject_pct"])), lambda r: float(r["top_performers_any_subject_pct"]), lambda v: f"{v:.1f}", 66, lambda s: s)
    panel(b, "Science, thousands\nof students", sorted(ROWS, key=lambda r: (-(k(r) or 0), -float(r["top_performers_any_subject_pct"]))), lambda r: k(r) and k(r) / 1000, lambda v: "under 9" if v is None else f"{int(v + 0.5):,}", 610, lambda s: s.replace(" (China)", ""))
    a.set_xticks([0, 20, 40, 60]); b.set_xticks([0, 200, 400, 600]); key(a, [("Asia-Pacific", RED, "s"), ("Rest of the world", NAVY, "s")], up=140)

compose(plot, "Four Chinese provinces and the United States hold half the world's top science performers", "Students at Level 5 or 6 in PISA 2025",
        "Source: OECD (2026), PISA 2025 Results (Volume I).\n"
        "Note: The left panel counts top performers in science, reading or mathematics, the right panel in science only, across all 91 participants. B-S-J-Z is Beijing, Shanghai, Jiangsu and Zhejiang.\n"
        "Read more: movingfrontiers.substack.com/einsteins-in-the-cotton-fields",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
