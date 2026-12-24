# Figure 6: Contribution of four groups of components to the ten biggest gains in the Social Progress Index, 2011 to 2025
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

W, H, M, DPI = 2160, 2470, 150, 200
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
NAME = "261016-fig-6-top-drivers"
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
Armenia,ARM,2011,Ranked,62.78,88.79,77.95,83.06,84.01,84.35000000000001,50.0,50.92,45.72,57.59,50.9,40.85,39.18,10438.5642,3044800
Armenia,ARM,2025,Ranked,72.74,92.19,82.81,90.55,87.01,87.61,83.79,55.92,56.99,68.9,67.51,50.870000000000005,48.76,20078.784900000002,3033500
Fiji,FJI,2011,Ranked,57.38,78.89,75.59,60.72,75.55,77.2,42.77,31.25,67.0,46.480000000000004,64.85,44.160000000000004,24.07,10167.349600000001,910419
Fiji,FJI,2025,Ranked,69.21000000000001,79.39,82.92,74.36,76.09,82.65,75.42,34.08,67.74,70.4,73.98,61.28,52.15,14104.4436,928784
Georgia,GEO,2011,Ranked,61.910000000000004,84.55,73.35000000000001,69.63,85.36,85.86,51.56,44.02,50.99,66.46000000000001,59.13,34.230000000000004,37.730000000000004,11294.3686,3786695
Georgia,GEO,2025,Ranked,71.54,88.44,80.07000000000001,91.65,84.5,86.01,74.01,54.620000000000005,60.01,63.6,68.87,48.83,57.89,25000.6326,3673850
"Gambia, The",GMB,2011,Ranked,41.44,51.08,42.2,35.59,61.5,40.27,34.12,46.86,58.47,41.34,37.87,38.32,9.63,2824.2126000000003,1926630
"Gambia, The",GMB,2025,Ranked,51.43,57.67,50.21,43.77,57.01,62.71,49.14,46.74,55.82,69.22,57.13,45.86,21.91,3030.9741000000004,2759988
Moldova,MDA,2011,Ranked,61.980000000000004,82.73,64.75,77.94,69.49,79.16,48.09,45.56,52.04,67.81,61.77,52.18,42.24,9649.951000000001,2862354
Moldova,MDA,2025,Ranked,72.02,89.21000000000001,74.36,88.88,80.99,91.36,80.5,53.28,62.42,69.60000000000001,67.85,61.42,44.44,16465.9287,2389275
Nepal,NPL,2011,Ranked,48.63,64.33,53.300000000000004,45.6,75.92,45.87,31.26,47.08,48.33,61.64,42.7,51.160000000000004,16.39,3085.3141,27341952
Nepal,NPL,2025,Ranked,58.21,77.66,65.82000000000001,67.27,77.16,56.44,60.02,48.14,46.2,61.64,55.34,55.84,26.97,5046.8159000000005,29651054
Saudi Arabia,SAU,2011,Ranked,59.0,86.83,77.85000000000001,90.15,68.24,78.31,54.14,54.77,33.85,26.35,63.83,37.7,35.92,54911.5475,23978487
Saudi Arabia,SAU,2025,Ranked,69.8,88.35000000000001,92.37,94.29,78.5,88.61,85.96000000000001,66.26,41.21,27.16,76.24,38.36,60.29,62676.698000000004,35300280
Eswatini,SWZ,2011,Ranked,39.95,41.84,42.74,44.29,23.3,59.09,33.82,30.79,62.33,22.61,63.1,43.62,11.84,8210.697,1111650
Eswatini,SWZ,2025,Ranked,49.59,60.14,52.0,65.43,31.76,68.4,62.22,44.12,66.18,19.23,64.6,46.13,14.9,10367.2683,1242822
Uzbekistan,UZB,2011,Ranked,56.7,84.54,73.83,82.94,82.22,90.14,43.2,38.300000000000004,33.38,14.1,69.99,44.08,23.650000000000002,5760.8051000000005,28385506
Uzbekistan,UZB,2025,Ranked,66.44,91.01,76.14,88.93,86.96000000000001,89.3,73.47,48.36,36.25,32.1,75.52,53.07,46.21,10450.205100000001,36361859
Vietnam,VNM,2011,Ranked,61.06,78.46000000000001,66.28,71.31,74.56,80.67,43.0,59.980000000000004,70.59,39.97,66.33,59.46,22.09,7274.7331,87455152
Vietnam,VNM,2025,Ranked,70.76,83.76,80.2,94.31,82.05,86.94,72.31,65.32000000000001,70.56,38.24,68.60000000000001,68.06,38.76,14415.216,100987686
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

def plot(fig): drivers(fig, {"FJI": "Fiji", "SAU": "Saudi Arabia", "MDA": "Moldova", "GMB": "The Gambia", "ARM": "Armenia", "UZB": "Uzbekistan", "VNM": "Viet Nam", "SWZ": "Eswatini", "GEO": "Georgia", "NPL": "Nepal"}, -0.8, 13.6, range(0, 13, 2))

compose(plot, "The ten biggest gainers improved broadly; four also gained on rights and voice", "Contribution to the change in the Social Progress Index, points, 2011 to 2025",
        "Source: Social Progress Imperative, 2026 Global Social Progress Index.\n"
        "Note: The index is the average of 12 components, so each adds a twelfth of its change. Basic needs and foundations of wellbeing have four components each; other opportunity is freedom and choice, inclusive society and advanced education.\n"
        "Read more: movingfrontiers.substack.com/social-progress-index",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
