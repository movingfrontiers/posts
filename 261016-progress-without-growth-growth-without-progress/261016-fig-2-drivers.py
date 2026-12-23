# Figure 2: Contribution of four groups of components to the change in the Social Progress Index, seven economies, 2011 to 2025
#
# Social Progress Imperative, 2026 Global Social Progress Index (ranked countries), October 2026.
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
NAME = "261016-fig-2-drivers"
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
country,spicountrycode,spiyear,status,score_spi,score_nbmc,score_ws,score_sh,score_ps,score_abk,score_aic,score_hw,score_eq,score_pr,score_pfc,score_incl,score_aae,GDPpc,population
Brazil,BRA,2011,Ranked,68.01,85.74,77.8,82.35000000000001,61.09,64.82000000000001,57.13,57.56,69.87,71.35000000000001,76.78,68.19,43.46,18062.1581,193701929
Brazil,BRA,2025,Ranked,72.74,86.64,81.44,87.18,66.4,70.49,83.19,62.32,73.45,68.11,79.92,63.35,50.42,19647.909600000003,211998573
China,CHN,2011,Ranked,59.94,88.71000000000001,71.93,74.0,75.74,72.67,46.37,58.81,50.93,25.93,74.74,44.28,35.13,10476.3124,1337705000
China,CHN,2025,Ranked,68.82000000000001,92.58,79.18,88.43,84.14,73.08,79.45,64.18,55.6,25.13,72.86,52.620000000000005,58.64,23845.619700000003,1408975000
Indonesia,IDN,2011,Ranked,59.95,67.76,68.18,63.79,82.55,72.05,39.35,48.36,60.63,62.38,69.79,48.230000000000004,36.38,8848.2247,246305322
Indonesia,IDN,2025,Ranked,68.11,76.9,75.71000000000001,91.92,83.17,78.08,69.37,51.34,59.800000000000004,59.81,75.32000000000001,48.71,47.15,14470.4372,283487931
India,IND,2011,Ranked,51.300000000000004,56.5,49.84,50.660000000000004,74.35000000000001,54.64,43.99,46.92,43.61,64.43,56.19,41.38,33.12,5059.282700000001,1243481564
India,IND,2025,Ranked,58.79,70.08,66.47,76.37,76.34,68.0,63.36,48.95,38.56,52.39,63.9,43.56,37.480000000000004,9817.070800000001,1450935791
Japan,JPN,2011,Ranked,84.88,92.74,92.94,96.12,82.71000000000001,94.23,75.63,85.72,91.60000000000001,90.09,80.12,74.12,62.49,40881.7972,128070000
Japan,JPN,2025,Ranked,87.23,91.76,92.81,95.98,85.97,95.67,86.35000000000001,86.36,92.14,90.54,84.37,80.39,64.47,46097.43,123975371
"Korea, Republic of",KOR,2011,Ranked,82.12,93.7,91.88,93.66,76.69,85.77,88.41,78.77,83.08,80.21000000000001,75.84,63.88,73.57000000000001,37610.9729,49554112
"Korea, Republic of",KOR,2025,Ranked,85.14,94.10000000000001,93.05,92.71000000000001,84.79,89.56,91.62,83.83,84.0,78.03,80.65,71.28,78.08,50414.207,51751065
United States,USA,2011,Ranked,84.17,91.56,94.08,94.01,74.48,88.48,84.38,68.60000000000001,82.7,87.87,86.49,78.03,79.31,59789.4129,309378227
United States,USA,2025,Ranked,81.76,91.59,93.53,87.23,71.46000000000001,85.33,88.71000000000001,66.95,85.37,78.3,84.28,74.12,74.32000000000001,75491.6084,340110988
"""
XKEY = -0.18
D = {(r["spicountrycode"], r["spiyear"]): r for r in csv.DictReader(CSV.splitlines())}
GROUPS = [("Rights and voice", ("pr",), RED), ("Other opportunity", ("pfc", "incl", "aae"), GOLD), ("Foundations of wellbeing", ("abk", "aic", "hw", "eq"), SKY), ("Basic needs", ("nbmc", "ws", "sh", "ps"), NAVY)]
diff = lambda c, k: float(D[c, "2025"]["score_" + k]) - float(D[c, "2011"]["score_" + k])
signed = lambda v: ("+" if v > 0 else "−") + (f"{abs(v):.1f}" if abs(v) >= 0.05 else f"{abs(v):.2f}")

def drivers(fig, names, lo, hi, ticks, reverse=True):
    """Contribution of each group of components (their change divided by 12) to the change in the index."""
    ax = fig.add_subplot(111); style_axes(ax, yticks=True); order = sorted(names, key=lambda c: diff(c, "spi"), reverse=reverse); n = len(order)
    for y, c in zip(range(n - 1, -1, -1), order):
        up = dn = 0.0; net = diff(c, "spi")
        for _, ks, col in GROUPS:
            v = sum(diff(c, k) for k in ks) / 12; ax.barh(y, v, 0.72, left=up if v >= 0 else dn, color=col, lw=0, zorder=3)
            if v >= 0: up += v
            else: dn += v
        assert abs(up + dn - net) < 0.02
        ax.plot(net, y, "D", ms=13, mfc="white", mec=INK, mew=2.4, zorder=5)
        T(ax, max(up, net) + 0.032 * (hi - lo) if net > 0 else min(dn, net) - 0.032 * (hi - lo), y, signed(net), INK, S_HEAD, "left" if net > 0 else "right", "center_baseline")
    ax.plot([0, 0], [-0.6, n - 0.4], color=INK, lw=2.6, zorder=4); ax.set_yticks(range(n - 1, -1, -1)); ax.set_yticklabels([names[c] for c in order], fontsize=S_LABEL); ax.set_xlim(lo, hi); ax.set_ylim(-0.6, n - 0.4)
    ax.set_xticks(ticks); ax.set_xticklabels([f"{t}".replace("-", "−") for t in ticks]); key(ax, [(g, c, "s") for g, _, c in GROUPS] + [("Net", INK, "D")], y=1.03, step=30, size=40, x0=XKEY); ax.lines[-1].set_markerfacecolor("white")

def plot(fig): drivers(fig, {"CHN": "China", "IDN": "Indonesia", "IND": "India", "BRA": "Brazil", "JPN": "Japan", "KOR": "Rep. of Korea", "USA": "United States"}, -4.2, 11.4, [-4, -2, 0, 2, 4, 6, 8, 10])

compose(plot, "India and Indonesia gained most from basic needs; rights and voice fell in all but Japan", "Contribution to the change in the Social Progress Index, points, 2011 to 2025",
        "Source: Social Progress Imperative, 2026 Global Social Progress Index.\n"
        "Note: The index is the average of 12 components, so each adds a twelfth of its change. Basic needs and foundations of wellbeing have four components each; other opportunity is freedom and choice, inclusive society and advanced education.\n"
        "Read more: movingfrontiers.substack.com/social-progress-index",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
