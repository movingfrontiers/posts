# Figure 5: Science performance and the share of variance explained by socio-economic status, PISA 2025
#
# OECD (2026), PISA 2025 Results (Volume I), Tables I.1 and I.2. OECD averages: 11.6 percent of variance and 482 points.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2620, 150, 200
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
NAME = "260923-fig-5-fairness"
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
system,escs_variance_pct,science_mean,asian_system,equitable_high_performer
Albania,8.7,435.0,0,0
Argentina,11.8,393.0,0,0
Armenia,4.3,369.0,0,0
Australia,9.5,509.0,0,0
Austria,14.0,497.0,0,0
Azerbaijan,7.1,409.0,0,0
B-S-J-Z (China),9.7,597.0,1,1
Belgium,14.6,490.0,0,0
Brazil,15.9,409.0,0,0
Brunei Darussalam,12.8,439.0,1,0
Bulgaria,13.8,421.0,0,0
Cambodia,0.5,382.0,1,0
Canada,6.0,510.0,0,1
Chile,11.4,442.0,0,0
Chinese Taipei,11.4,540.0,1,0
Colombia,17.4,414.0,0,0
Croatia,11.9,476.0,0,0
Cyprus,6.6,411.0,0,0
Czechia,15.0,490.0,0,0
Denmark,9.6,478.0,0,0
Dominican Republic,10.4,361.0,0,0
Dushanbe (Tajikistan),7.5,334.0,1,0
Ecuador,20.4,393.0,0,0
El Salvador,13.7,385.0,0,0
Estonia,9.6,527.0,0,1
Finland,9.0,504.0,0,0
France,13.5,483.0,0,0
Georgia,4.4,422.0,0,0
Germany,19.0,486.0,0,0
Greece,10.4,434.0,0,0
Guatemala,17.1,351.0,0,0
Hong Kong (China),6.2,496.0,1,0
Hungary,17.9,480.0,0,0
Iceland,7.1,441.0,0,0
Indonesia,8.6,389.0,1,0
Ireland,9.6,500.0,0,1
Israel,9.2,442.0,0,0
Italy,11.3,483.0,0,0
Japan,7.6,538.0,1,1
Jordan,4.1,407.0,0,0
Kazakhstan,4.6,420.0,1,0
Kenya,0.2,335.0,0,0
Korea,7.7,526.0,1,1
Kosovo,4.8,357.0,0,0
Kurdistan Region (Iraq),1.5,352.0,0,0
Kyrgyzstan,6.1,363.0,1,0
Latvia,5.5,468.0,0,0
Lebanon,7.7,372.0,0,0
Lithuania,7.9,488.0,0,0
Luxembourg,21.7,474.0,0,0
Macao (China),3.7,541.0,1,1
Malaysia,15.7,419.0,1,0
Malta,6.3,453.0,0,0
Mauritius,12.5,438.0,0,0
Mexico,11.9,414.0,0,0
Moldova,13.4,422.0,0,0
Mongolia,11.8,424.0,1,0
Montenegro,8.2,435.0,0,0
Morocco,9.1,358.0,0,0
Netherlands,13.9,485.0,0,0
New Zealand,11.1,509.0,0,0
North Macedonia,6.8,378.0,0,0
Norway,8.2,470.0,0,0
Palestinian Authority,5.4,359.0,0,0
Paraguay,12.0,355.0,0,0
Peru,13.7,406.0,0,0
Philippines,12.9,373.0,1,0
Poland,11.3,495.0,0,0
Portugal,13.3,482.0,0,0
Qatar,4.0,434.0,0,0
Romania,21.7,425.0,0,0
Rwanda,3.1,317.0,0,0
Saudi Arabia,5.6,413.0,0,0
Serbia,9.1,429.0,0,0
Singapore,12.5,560.0,1,0
Slovak Republic,20.7,475.0,0,0
Slovenia,8.5,484.0,0,0
Spain,9.2,477.0,0,0
Sweden,12.0,485.0,0,0
Switzerland,13.6,501.0,0,0
Thailand,7.0,432.0,1,0
Türkiye,10.4,494.0,0,0
Ukrainian regions (17 of 27),8.0,448.0,0,0
United Arab Emirates,3.3,458.0,0,0
United Kingdom,8.5,511.0,0,0
United States,11.0,502.0,0,0
Uruguay,14.9,445.0,0,0
Uzbekistan,1.3,438.0,1,0
Viet Nam,17.5,457.0,1,0
Zambia,37.8,337.0,0,0
"""
import matplotlib.patheffects as pe
from matplotlib.colors import to_rgba
ROWS = list(csv.DictReader(CSV.splitlines())); D = {r["system"]: (float(r["escs_variance_pct"]), float(r["science_mean"])) for r in ROWS}; AVG = (11.6, 482)
SEVEN = [r["system"] for r in ROWS if r["equitable_high_performer"] == "1"]; ASIA = [r["system"] for r in ROWS if r["asian_system"] == "1" and r["system"] not in SEVEN]
#         label positions: variance, score, alignment
AT = {"B-S-J-Z (China)": (9.2, 597, "left"), "Macao (China)": (3.7, 553, "center"), "Japan": (7.6, 549, "center"), "Korea": (7.1, 525, "left"), "Canada": (5.4, 512, "left"), "Estonia": (9.6, 539, "center"),
      "Ireland": (10.2, 503, "right"), "Singapore": (13.0, 560, "right"), "Chinese Taipei": (11.9, 540, "right"), "Hong Kong (China)": (5.7, 494, "left"), "Viet Nam": (17.0, 457, "left"), "Malaysia": (15.7, 430, "center"),
      "Thailand": (6.5, 430, "left"), "Philippines": (13.4, 372, "right"), "Indonesia": (8.1, 387, "left"), "Cambodia": (0.9, 384, "right"), "Uzbekistan": (1.8, 443, "right")}

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True); ax.set_xlim(22.6, -0.4); ax.set_ylim(310, 615)
    ax.fill_between([10, -0.4], AVG[1], 615, color=BAND, lw=0, zorder=0); T(ax, -0.1, 612, "Fairer and above\nthe OECD average", LABEL, 44 * PX, "right", "top", bold=False, linespacing=1.05)
    ax.plot([AVG[0]] * 2, [310, 615], color=INK, lw=2.4, dashes=(1, 1.6), zorder=1); ax.plot([22.6, -0.4], [AVG[1]] * 2, color=INK, lw=2.4, dashes=(1, 1.6), zorder=1); T(ax, 22.4, AVG[1] + 3, "OECD average", LABEL, 40 * PX, "left", "bottom", bold=False)
    for n, (v, m) in D.items():
        c, s, z = (RED, 16, 5) if n in SEVEN else (NAVY, 12, 4) if n in ASIA else (SKY, 10, 3)
        if v <= 22.6: ax.plot(v, m, "o", ms=s, mfc=c if z > 3 else to_rgba(SKY, 0.75), mec="white" if z > 3 else "none", mew=1.2, zorder=z)
    for n, (x, y, ha) in AT.items(): T(ax, x, y, n + ("*" if n == "Canada" else ""), RED if n in SEVEN else NAVY, S_VALUE if n in SEVEN else 42 * PX, ha, bold=n in SEVEN, zorder=6,
                                          path_effects=[pe.withStroke(linewidth=3.2, foreground=BAND if x <= 10 and y >= AVG[1] else "white")])
    ax.set_xticks([20, 15, 10, 5, 0]); ax.set_yticks(range(350, 601, 50))
    ax.set_xlabel("Percent of variance explained by socio-economic status", fontfamily=ARIAL, fontweight="bold", fontsize=46 * PX, color=INK, labelpad=16)
    key(ax, [("Fair and excellent (OECD)", RED, "o"), ("Other Asian system", NAVY, "o"), ("Rest of the world", SKY, "o")], y=1.025)

compose(plot, "How much birth decides is a policy choice", "Mean score in science and the weight of socio-economic status, PISA 2025",
        "Source: OECD (2026), PISA 2025 Results (Volume I).\n"
        "Note: Birth matters less towards the right. The OECD also requires inclusion above 75 percent and above-average scores in all three subjects. Weak results across the board, not fairness, explain the very low values in several low-scoring systems. Canada (*) did not meet all sampling standards. Zambia (37.8 percent, 337 points) is outside the range.\n"
        "Read more: movingfrontiers.substack.com/einsteins-in-the-cotton-fields",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
