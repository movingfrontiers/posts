# Chart 11: HDI gains since 1990 across countries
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
    if unit:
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
NAME = "chart-11-hdi-gains-since-1990"
# Human Development Index in 1990 and its change to 2025, the 145 countries with a 1990 value.
# UNDP, Human Development Report 2026.
ROWS = [
    ("AFG", "Afghanistan", 0.278, 0.224),
    ("ALB", "Albania", 0.668, 0.196),
    ("DZA", "Algeria", 0.591, 0.184),
    ("ARG", "Argentina", 0.727, 0.134),
    ("ARM", "Armenia", 0.676, 0.135),
    ("AUS", "Australia", 0.873, 0.088),
    ("AUT", "Austria", 0.833, 0.093),
    ("BHS", "Bahamas", 0.766, 0.082),
    ("BHR", "Bahrain", 0.736, 0.175),
    ("BGD", "Bangladesh", 0.394, 0.287),
    ("BRB", "Barbados", 0.734, 0.060),
    ("BEL", "Belgium", 0.852, 0.104),
    ("BLZ", "Belize", 0.622, 0.099),
    ("BEN", "Benin", 0.346, 0.170),
    ("BOL", "Bolivia (Plurinational State of)", 0.561, 0.181),
    ("BWA", "Botswana", 0.576, 0.157),
    ("BRA", "Brazil", 0.654, 0.144),
    ("BRN", "Brunei Darussalam", 0.813, 0.079),
    ("BGR", "Bulgaria", 0.680, 0.168),
    ("BDI", "Burundi", 0.295, 0.148),
    ("KHM", "Cambodia", 0.417, 0.212),
    ("CMR", "Cameroon", 0.443, 0.152),
    ("CAN", "Canada", 0.864, 0.074),
    ("CAF", "Central African Republic", 0.342, 0.090),
    ("CHL", "Chile", 0.707, 0.190),
    ("CHN", "China", 0.492, 0.321),
    ("COL", "Colombia", 0.634, 0.164),
    ("COG", "Congo", 0.562, 0.093),
    ("COD", "Congo (Democratic Republic of the)", 0.394, 0.140),
    ("CRI", "Costa Rica", 0.660, 0.178),
    ("CUB", "Cuba", 0.686, 0.075),
    ("CYP", "Cyprus", 0.749, 0.186),
    ("CZE", "Czechia", 0.758, 0.152),
    ("CIV", "Côte d'Ivoire", 0.368, 0.222),
    ("DNK", "Denmark", 0.861, 0.103),
    ("DOM", "Dominican Republic", 0.592, 0.197),
    ("ECU", "Ecuador", 0.658, 0.126),
    ("EGY", "Egypt", 0.568, 0.173),
    ("SLV", "El Salvador", 0.522, 0.159),
    ("EST", "Estonia", 0.749, 0.155),
    ("SWZ", "Eswatini (Kingdom of)", 0.562, 0.124),
    ("FJI", "Fiji", 0.629, 0.135),
    ("FIN", "Finland", 0.836, 0.114),
    ("FRA", "France", 0.792, 0.132),
    ("GAB", "Gabon", 0.583, 0.163),
    ("GMB", "Gambia", 0.330, 0.213),
    ("DEU", "Germany", 0.855, 0.108),
    ("GHA", "Ghana", 0.434, 0.206),
    ("GRC", "Greece", 0.774, 0.143),
    ("GTM", "Guatemala", 0.497, 0.169),
    ("GIN", "Guinea", 0.280, 0.233),
    ("GUY", "Guyana", 0.485, 0.293),
    ("HTI", "Haiti", 0.454, 0.100),
    ("HND", "Honduras", 0.524, 0.108),
    ("HKG", "Hong Kong, China (SAR)", 0.755, 0.215),
    ("HUN", "Hungary", 0.748, 0.130),
    ("ISL", "Iceland", 0.844, 0.131),
    ("IND", "India", 0.436, 0.264),
    ("IDN", "Indonesia", 0.530, 0.226),
    ("IRN", "Iran (Islamic Republic of)", 0.609, 0.195),
    ("IRQ", "Iraq", 0.534, 0.162),
    ("IRL", "Ireland", 0.807, 0.149),
    ("ISR", "Israel", 0.811, 0.101),
    ("ITA", "Italy", 0.794, 0.127),
    ("JAM", "Jamaica", 0.663, 0.067),
    ("JPN", "Japan", 0.870, 0.060),
    ("JOR", "Jordan", 0.618, 0.142),
    ("KAZ", "Kazakhstan", 0.679, 0.184),
    ("KEN", "Kenya", 0.480, 0.155),
    ("KOR", "Korea (Republic of)", 0.750, 0.198),
    ("KWT", "Kuwait", 0.712, 0.145),
    ("KGZ", "Kyrgyzstan", 0.639, 0.106),
    ("LAO", "Lao People's Democratic Republic", 0.406, 0.210),
    ("LVA", "Latvia", 0.727, 0.160),
    ("LSO", "Lesotho", 0.478, 0.082),
    ("LBY", "Libya", 0.683, 0.039),
    ("LTU", "Lithuania", 0.730, 0.165),
    ("LUX", "Luxembourg", 0.810, 0.128),
    ("MWI", "Malawi", 0.309, 0.207),
    ("MYS", "Malaysia", 0.647, 0.172),
    ("MLI", "Mali", 0.241, 0.186),
    ("MLT", "Malta", 0.733, 0.203),
    ("MRT", "Mauritania", 0.382, 0.196),
    ("MUS", "Mauritius", 0.633, 0.189),
    ("MEX", "Mexico", 0.661, 0.141),
    ("MNG", "Mongolia", 0.577, 0.194),
    ("MAR", "Morocco", 0.451, 0.271),
    ("MOZ", "Mozambique", 0.247, 0.256),
    ("MMR", "Myanmar", 0.355, 0.259),
    ("NAM", "Namibia", 0.588, 0.150),
    ("NPL", "Nepal", 0.402, 0.231),
    ("NLD", "Netherlands", 0.872, 0.088),
    ("NZL", "New Zealand", 0.845, 0.096),
    ("NIC", "Nicaragua", 0.494, 0.197),
    ("NER", "Niger", 0.221, 0.245),
    ("NGA", "Nigeria", 0.378, 0.190),
    ("MKD", "North Macedonia", 0.615, 0.211),
    ("NOR", "Norway", 0.874, 0.099),
    ("PAK", "Pakistan", 0.396, 0.164),
    ("PAN", "Panama", 0.668, 0.174),
    ("PNG", "Papua New Guinea", 0.399, 0.191),
    ("PRY", "Paraguay", 0.606, 0.161),
    ("PER", "Peru", 0.622, 0.180),
    ("PHL", "Philippines", 0.589, 0.134),
    ("POL", "Poland", 0.749, 0.169),
    ("PRT", "Portugal", 0.751, 0.141),
    ("QAT", "Qatar", 0.767, 0.131),
    ("ROU", "Romania", 0.677, 0.170),
    ("RUS", "Russian Federation", 0.757, 0.096),
    ("LCA", "Saint Lucia", 0.694, 0.059),
    ("WSM", "Samoa", 0.627, 0.103),
    ("SAU", "Saudi Arabia", 0.703, 0.219),
    ("SEN", "Senegal", 0.372, 0.171),
    ("SLE", "Sierra Leone", 0.335, 0.168),
    ("SGP", "Singapore", 0.741, 0.208),
    ("SVK", "Slovakia", 0.693, 0.196),
    ("SVN", "Slovenia", 0.752, 0.184),
    ("ZAF", "South Africa", 0.625, 0.102),
    ("ESP", "Spain", 0.785, 0.141),
    ("LKA", "Sri Lanka", 0.641, 0.138),
    ("SDN", "Sudan", 0.345, 0.144),
    ("SUR", "Suriname", 0.622, 0.112),
    ("SWE", "Sweden", 0.863, 0.099),
    ("CHE", "Switzerland", 0.871, 0.100),
    ("SYR", "Syrian Arab Republic", 0.572, -0.009),
    ("TZA", "Tanzania (United Republic of)", 0.372, 0.198),
    ("THA", "Thailand", 0.585, 0.211),
    ("TGO", "Togo", 0.413, 0.169),
    ("TON", "Tonga", 0.640, 0.135),
    ("TTO", "Trinidad and Tobago", 0.672, 0.144),
    ("TUN", "Tunisia", 0.577, 0.169),
    ("TUV", "Tuvalu", 0.567, 0.128),
    ("TUR", "Türkiye", 0.594, 0.270),
    ("UGA", "Uganda", 0.344, 0.241),
    ("UKR", "Ukraine", 0.732, 0.075),
    ("ARE", "United Arab Emirates", 0.713, 0.237),
    ("GBR", "United Kingdom", 0.819, 0.129),
    ("USA", "United States", 0.878, 0.062),
    ("URY", "Uruguay", 0.712, 0.147),
    ("VUT", "Vanuatu", 0.494, 0.123),
    ("VEN", "Venezuela", 0.658, 0.061),
    ("VNM", "Viet Nam", 0.496, 0.273),
    ("YEM", "Yemen", 0.355, 0.132),
    ("ZMB", "Zambia", 0.420, 0.180),
    ("ZWE", "Zimbabwe", 0.523, 0.103)
]
LAB = {"IND": ("India", -16, -6, "right"), "CHN": ("China", 12, 8, "left"), "BGD": ("Bangladesh", -12, 10, "right"),
       "VNM": ("Viet Nam", 12, -4, "left"), "PAK": ("Pakistan", 12, -22, "left"),
       "NPL": ("Nepal", -12, -26, "right"), "IDN": ("Indonesia", 12, 6, "left")}

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    x = np.array([r[2] for r in ROWS]); y = np.array([r[3] for r in ROWS])
    ax.scatter(x, y, s=150, color=SKY, alpha=0.55, edgecolors="none", zorder=2)
    for iso, name, a, d in ROWS:
        if iso in LAB:
            t, dx, dy, ha = LAB[iso]; me = iso == "IND"
            ax.scatter([a], [d], s=420 if me else 170, color=NAVY if me else INK, zorder=4 if me else 3, edgecolors="white", linewidths=1.5)
            ax.annotate(t, (a, d), xytext=(dx, dy), textcoords="offset points", ha=ha, va="center",
                        fontsize=S_LABEL if me else S_TICK, fontweight="bold" if me else "normal", color=NAVY if me else LABEL)
    ax.set_xlim(0.18, 0.92); ax.set_ylim(-0.005, 0.345)
    ax.set_xticks([0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]); ax.set_yticks([0, 0.1, 0.2, 0.3])
    ax.set_yticklabels(["0", "+0.1", "+0.2", "+0.3"])
    ax.text(0.92, 0.012, "HDI in 1990", color=LABEL, fontsize=S_TICK, ha="right", va="bottom")
    ax.text(0.185, 0.343, "Change in HDI, 1990 to 2025", color=LABEL, fontsize=S_TICK, ha="left", va="top")

compose(plot, "India\u2019s HDI gain since 1990 is the seventh largest of 145 countries",
        "Human Development Index in 1990 and change from 1990 to 2025",
        "Source: UNDP, Human Development Report 2026.\nRead more: movingfrontiers.substack.com/india-a-less-uncertain-glory",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["iso3", "economy", "HDI 1990", "change 1990-2025"], [list(r) for r in ROWS])
