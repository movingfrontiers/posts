# Figure 4: FDI-attraction efficiency relative to peers, 2010 to 2024
#
# Stochastic frontier model (half-normal inefficiency, log FDI to GDP) on 124 economies over 2010 to 2024; war years are excluded. Technical
# efficiency is the share of frontier FDI a country attains, where the frontier is the maximum inflow observed for economies with the same
# fundamentals. Structural peers are the closest economies on size, income per head, governance, market access and openness. Sources as in
# figure 2.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2340, 150, 200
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
NAME = "260906-fig-4-efficiency"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
panel,iso3,country,technical_efficiency,rank_of_124,structural_distance_from_lka
structural peers,CRI,Costa Rica,0.629,11,1.02
structural peers,DOM,Dominican Rep.,0.602,17,0.8
structural peers,PER,Peru,0.545,32,0.79
structural peers,GHA,Ghana,0.538,34,0.89
structural peers,SEN,Senegal,0.461,55,1.09
structural peers,GTM,Guatemala,0.426,65,0.95
structural peers,PHL,Philippines,0.389,75,1.07
structural peers,CIV,Côte d'Ivoire,0.29,90,0.93
structural peers,PRY,Paraguay,0.287,93,0.94
structural peers,SLV,El Salvador,0.279,96,0.95
structural peers,BOL,Bolivia,0.25,100,0.58
structural peers,LKA,Sri Lanka,0.237,103,0.0
structural peers,KEN,Kenya,0.216,110,0.88
structural peers,ECU,Ecuador,0.168,118,0.39
regional comparators,KHM,Cambodia,0.651,9,2.24
regional comparators,CHN,China,0.524,40,2.6
regional comparators,IDN,Indonesia,0.474,52,1.47
regional comparators,IND,India,0.427,64,2.0
regional comparators,VNM,Vietnam,0.41,69,2.57
regional comparators,PHL,Philippines,0.389,75,1.07
regional comparators,MYS,Malaysia,0.305,88,3.49
regional comparators,THA,Thailand,0.288,92,2.3
regional comparators,BGD,Bangladesh,0.249,101,1.44
regional comparators,LKA,Sri Lanka,0.237,103,0.0
regional comparators,PAK,Pakistan,0.228,106,1.6
regional comparators,KOR,"Korea, Rep.",0.196,113,3.16
regional comparators,NPL,Nepal,0.095,124,1.66
"""
ROWS = list(csv.DictReader(CSV.splitlines()))

def plot(fig):
    axes = fig.subplots(1, 2, gridspec_kw=dict(left=0, right=1, bottom=0, top=1, wspace=0.72))
    for ax, p, head in zip(axes, ("structural peers", "regional comparators"), ("Structural peers", "Regional comparators")):
        rows = [r for r in ROWS if r["panel"] == p]; ys = np.arange(len(rows))[::-1] + (14 - len(rows)); style_axes(ax, yticks=True)
        lk = 100 * next(float(r["technical_efficiency"]) for r in rows if r["country"] == "Sri Lanka")
        for y, r in zip(ys, rows):
            v = 100 * float(r["technical_efficiency"]); c = RED if r["country"] == "Sri Lanka" else NAVY
            ax.barh(y, v, 0.66, color=c, lw=0, zorder=3); T(ax, v + 1.6, y, f"{v:.0f}", c, 44 * PX, "left", "center_baseline", zorder=5, bbox=dict(facecolor="white", edgecolor="none", pad=0.8))
        ax.plot([lk, lk], [-0.6, 13.6], color=RED, lw=2.2, dashes=(1, 1.6), zorder=4)
        ax.set_yticks(ys); ax.set_yticklabels([r["country"] for r in rows], fontsize=S_TICK); ax.set_ylim(-0.6, 13.6); ax.set_xlim(0, 74); ax.set_xticks([0, 20, 40, 60])
        for t in ax.get_yticklabels():
            if t.get_text() == "Sri Lanka": t.set_color(RED); t.set_fontweight("bold")
        ax.text(0, 1.015, head, transform=ax.transAxes, color=INK, fontfamily=ARIAL, fontweight="bold", fontsize=46 * PX, ha="left", va="bottom")

compose(plot, "Sri Lanka trails both its structural peers and its region", "FDI attained as a percent of the peacetime frontier, 2010 to 2024",
        "Source: World Bank WDI and Worldwide Governance Indicators; CEPII GeoDist; UCDP/PRIO Armed Conflict Dataset v26.1.\n"
        "Note: The frontier is the largest inflow observed for economies with the same fundamentals (stochastic frontier model, 124 economies). "
        "Structural peers are closest to Sri Lanka in size, income, governance, market access and openness; the region is shown for context. Sri "
        "Lanka ranks 103rd of 124.\n"
        "Read more: movingfrontiers.substack.com/sri-lankas-opportunity",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
