# Figure 6: Three clusters of risks
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 1780, 150, 200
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
NAME = "260902-fig-6-risk-clusters"
from matplotlib.patches import Circle
# UNDP 2024 Regional Human Development Report for Asia and the Pacific. A schematic, not a plot of
# data: three equal circles at the corners of an equilateral triangle, so every pair overlaps alike.
# Neither the area of a circle nor the size of an overlap stands for a quantity.
GOLD_INK = "#8A6612"       # house gold is too light for type and small marks on its own tint
CLUSTERS = [               # name, fill, ink for heading and bullets, heading, items
    ("Headwinds to growth and jobs", GOLD, GOLD_INK, "HEADWINDS\nTO GROWTH\nAND JOBS",
     ["Depletion of hydrocarbon resources", "Demographic change", "Technological change",
      "New patterns in globalisation", "Sovereign debt distress", "Cost-of-living crises"]),
    ("Existential threats", RED, RED, "EXISTENTIAL\nTHREATS",
     ["Climate change", "Biodiversity loss", "Pandemics", "Antimicrobial resistance",
      "Artificial intelligence"]),
    ("Growing governance risks", NAVY, NAVY, "GROWING\nGOVERNANCE\nRISKS",
     ["Shrinking civic space", "Democratic backsliding", "Erosion of institutional norms",
      "State capture and corruption", "Polarisation and inequality", "Mis- and disinformation"]),
]
D_OVER_R = 1.15            # distance between centres over the radius
FILL_ALPHA = 0.20
S_LIST, PITCH, DOT_R, TEXT_DX = 40, 60, 10, 38      # list type, line pitch, bullet radius, bullet edge to text, px
WRAP = {"Depletion of hydrocarbon resources": "Depletion of hydrocarbon\nresources"}
_F = ImageFont.truetype(F_REG, S_LIST)

def plot(fig):
    """The circles stand in the middle at the size of the plot's height, with the list of each cluster beside its circle."""
    Wp, Hp = fig.get_size_inches() * DPI
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, Wp); ax.set_ylim(Hp, 0); ax.axis("off")
    (hn, hc, hi, hh, hitems), (en, ec, ei, eh, eitems), (gn, gc, gi, gh, gitems) = CLUSTERS
    lines = lambda items: [(t, k == 0) for s in items for k, t in enumerate(WRAP.get(s, s).split("\n"))]     # text, starts an item
    wide = lambda items: TEXT_DX + max(_F.getlength(t) for t, _ in lines(items))
    xl, xr = 0, Wp - max(wide(hitems), wide(gitems))                   # the right-hand lists share an edge
    room = (wide(eitems) + 34, xr - 34); R = (room[1] - room[0]) / (2 + D_OVER_R); Dp = D_OVER_R * R
    cx, top = sum(room) / 2, (Hp - R * (2 + D_OVER_R * np.sqrt(3) / 2)) / 2
    centres = [(cx, top + R), (cx - Dp / 2, top + R + Dp * np.sqrt(3) / 2), (cx + Dp / 2, top + R + Dp * np.sqrt(3) / 2)]
    n = len(lines(gitems)); y_left = centres[1][1] - (len(eitems) - 1) * PITCH / 2
    for ink, items, lx, y0 in [(hi, hitems, xr, 20), (ei, eitems, xl, y_left), (gi, gitems, xr, Hp - 24 - (n - 1) * PITCH)]:
        for j, (t, first) in enumerate(lines(items)):
            y = y0 + j * PITCH
            if first: ax.add_patch(Circle((lx + DOT_R, y), DOT_R, facecolor=ink, edgecolor="none", zorder=4))
            ax.text(lx + TEXT_DX, y, t, color=LABEL, fontsize=S_LIST * PX, ha="left", va="center_baseline", zorder=4)
    offsets = [(0, -0.336), (-0.285, 0.088), (0.285, 0.088)]            # heading, in radii from the centre
    for (name, fill, ink, head, _), (x, y), (ox, oy) in zip(CLUSTERS, centres, offsets):
        ax.add_patch(Circle((x, y), R, facecolor=fill, alpha=FILL_ALPHA, edgecolor="none", zorder=2))
        ax.text(x + ox * R, y + oy * R, head, color=ink, fontfamily=CALIBRI, fontweight="bold",
                fontsize=46 * PX, ha="center", va="center", linespacing=1.15, zorder=4)

compose(plot, "Three clusters of risks are driving turbulence",
        "Risks shaping development prospects in Asia and the Pacific",
        "Source: UNDP 2024 Regional Human Development Report for Asia and the Pacific.\n"
        "Read more: movingfrontiers.substack.com/reframing-development",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["cluster", "item"], [[name, item] for name, _, _, _, items in CLUSTERS for item in items])
