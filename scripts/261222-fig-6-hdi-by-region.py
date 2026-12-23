# Chart 6: HDI by region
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
NAME = "261222-fig-6-hdi-by-region"
W, H = 2160, 2700          # 4:5 portrait, the tallest ratio LinkedIn shows uncropped
import matplotlib.patheffects as pe
from matplotlib.colors import to_rgba
ROWS = [
    ("AFG", "Afghanistan", "L", "South Asia", 0.502, 41.455),
    ("ALB", "Albania", "UM", "Europe and Central Asia", 0.864, 2.412),
    ("DZA", "Algeria", "UM", "Middle East and North Africa", 0.775, 46.164),
    ("AND", "Andorra", "H", "Europe and Central Asia", 0.923, 0.081),
    ("AGO", "Angola", "LM", "Sub-Saharan Africa", 0.624, 36.750),
    ("ATG", "Antigua and Barbuda", "H", "Latin America and Caribbean", 0.857, 0.093),
    ("ARG", "Argentina", "UM", "Latin America and Caribbean", 0.861, 45.538),
    ("ARM", "Armenia", "UM", "Europe and Central Asia", 0.811, 2.964),
    ("AUS", "Australia", "H", "East Asia and Pacific", 0.961, 26.660),
    ("AUT", "Austria", "H", "Europe and Central Asia", 0.926, 9.132),
    ("AZE", "Azerbaijan", "UM", "Europe and Central Asia", 0.798, 10.154),
    ("BHS", "Bahamas", "H", "Latin America and Caribbean", 0.848, 0.399),
    ("BHR", "Bahrain", "H", "Middle East and North Africa", 0.911, 1.577),
    ("BGD", "Bangladesh", "LM", "South Asia", 0.681, 171.467),
    ("BRB", "Barbados", "H", "Latin America and Caribbean", 0.794, 0.282),
    ("BLR", "Belarus", "UM", "Europe and Central Asia", 0.836, 9.178),
    ("BEL", "Belgium", "H", "Europe and Central Asia", 0.956, 11.780),
    ("BLZ", "Belize", "UM", "Latin America and Caribbean", 0.721, 0.411),
    ("BEN", "Benin", "LM", "Sub-Saharan Africa", 0.516, 14.111),
    ("BTN", "Bhutan", "LM", "South Asia", 0.710, 0.786),
    ("BOL", "Bolivia (Plurinational State of)", "LM", "Latin America and Caribbean", 0.742, 12.244),
    ("BIH", "Bosnia and Herzegovina", "UM", "Europe and Central Asia", 0.822, 3.185),
    ("BWA", "Botswana", "UM", "Sub-Saharan Africa", 0.733, 2.480),
    ("BRA", "Brazil", "UM", "Latin America and Caribbean", 0.798, 211.141),
    ("BRN", "Brunei Darussalam", "H", "East Asia and Pacific", 0.892, 0.459),
    ("BGR", "Bulgaria", "H", "Europe and Central Asia", 0.848, 6.447),
    ("BFA", "Burkina Faso", "L", "Sub-Saharan Africa", 0.464, 23.026),
    ("BDI", "Burundi", "L", "Sub-Saharan Africa", 0.443, 13.689),
    ("CPV", "Cabo Verde", "LM", "Sub-Saharan Africa", 0.703, 0.522),
    ("KHM", "Cambodia", "LM", "East Asia and Pacific", 0.629, 17.424),
    ("CMR", "Cameroon", "LM", "Sub-Saharan Africa", 0.595, 28.373),
    ("CAN", "Canada", "H", "North America", 0.938, 40.049),
    ("CAF", "Central African Republic", "L", "Sub-Saharan Africa", 0.432, 5.152),
    ("TCD", "Chad", "L", "Sub-Saharan Africa", 0.435, 19.319),
    ("CHL", "Chile", "H", "Latin America and Caribbean", 0.897, 19.659),
    ("CHN", "China", "UM", "East Asia and Pacific", 0.813, 1410.710),
    ("COL", "Colombia", "UM", "Latin America and Caribbean", 0.798, 52.321),
    ("COM", "Comoros", "LM", "Sub-Saharan Africa", 0.621, 0.850),
    ("COG", "Congo", "LM", "Sub-Saharan Africa", 0.655, 6.183),
    ("COD", "Congo (Democratic Republic of the)", "L", "Sub-Saharan Africa", 0.534, 105.790),
    ("CRI", "Costa Rica", "UM", "Latin America and Caribbean", 0.838, 5.106),
    ("HRV", "Croatia", "H", "Europe and Central Asia", 0.893, 3.860),
    ("CUB", "Cuba", "UM", "Latin America and Caribbean", 0.761, 11.020),
    ("CYP", "Cyprus", "H", "Europe and Central Asia", 0.935, 1.345),
    ("CZE", "Czechia", "H", "Europe and Central Asia", 0.910, 10.864),
    ("CIV", "Côte d'Ivoire", "LM", "Sub-Saharan Africa", 0.590, 31.166),
    ("DNK", "Denmark", "H", "Europe and Central Asia", 0.964, 5.947),
    ("DJI", "Djibouti", "LM", "Middle East and North Africa", 0.521, 1.153),
    ("DMA", "Dominica", "UM", "Latin America and Caribbean", 0.769, 0.067),
    ("DOM", "Dominican Republic", "UM", "Latin America and Caribbean", 0.789, 11.331),
    ("ECU", "Ecuador", "UM", "Latin America and Caribbean", 0.784, 17.980),
    ("EGY", "Egypt", "LM", "Middle East and North Africa", 0.741, 114.536),
    ("SLV", "El Salvador", "UM", "Latin America and Caribbean", 0.681, 6.310),
    ("GNQ", "Equatorial Guinea", "UM", "Sub-Saharan Africa", 0.668, 1.848),
    ("ERI", "Eritrea", "L", "Sub-Saharan Africa", 0.510, 3.470),
    ("EST", "Estonia", "H", "Europe and Central Asia", 0.904, 1.370),
    ("SWZ", "Eswatini (Kingdom of)", "LM", "Sub-Saharan Africa", 0.686, 1.231),
    ("ETH", "Ethiopia", "L", "Sub-Saharan Africa", 0.533, 128.692),
    ("FJI", "Fiji", "UM", "East Asia and Pacific", 0.764, 0.924),
    ("FIN", "Finland", "H", "Europe and Central Asia", 0.950, 5.584),
    ("FRA", "France", "H", "Europe and Central Asia", 0.924, 68.372),
    ("GAB", "Gabon", "UM", "Sub-Saharan Africa", 0.746, 2.485),
    ("GMB", "Gambia", "L", "Sub-Saharan Africa", 0.543, 2.698),
    ("GEO", "Georgia", "UM", "Europe and Central Asia", 0.854, 3.715),
    ("DEU", "Germany", "H", "Europe and Central Asia", 0.963, 83.287),
    ("GHA", "Ghana", "LM", "Sub-Saharan Africa", 0.640, 33.788),
    ("GRC", "Greece", "H", "Europe and Central Asia", 0.917, 10.407),
    ("GRD", "Grenada", "UM", "Latin America and Caribbean", 0.813, 0.117),
    ("GTM", "Guatemala", "UM", "Latin America and Caribbean", 0.666, 18.125),
    ("GIN", "Guinea", "LM", "Sub-Saharan Africa", 0.513, 14.405),
    ("GNB", "Guinea-Bissau", "L", "Sub-Saharan Africa", 0.526, 2.153),
    ("GUY", "Guyana", "H", "Latin America and Caribbean", 0.778, 0.826),
    ("HTI", "Haiti", "LM", "Latin America and Caribbean", 0.554, 11.637),
    ("HND", "Honduras", "LM", "Latin America and Caribbean", 0.632, 10.645),
    ("HKG", "Hong Kong, China (SAR)", "H", "East Asia and Pacific", 0.970, 7.536),
    ("HUN", "Hungary", "H", "Europe and Central Asia", 0.878, 9.592),
    ("ISL", "Iceland", "H", "Europe and Central Asia", 0.975, 0.386),
    ("IND", "India", "LM", "South Asia", 0.700, 1438.070),
    ("IDN", "Indonesia", "UM", "East Asia and Pacific", 0.756, 281.190),
    ("IRN", "Iran (Islamic Republic of)", "UM", "Middle East and North Africa", 0.804, 90.609),
    ("IRQ", "Iraq", "UM", "Middle East and North Africa", 0.696, 45.074),
    ("IRL", "Ireland", "H", "Europe and Central Asia", 0.956, 5.312),
    ("ISR", "Israel", "H", "Middle East and North Africa", 0.912, 9.849),
    ("ITA", "Italy", "H", "Europe and Central Asia", 0.921, 58.984),
    ("JAM", "Jamaica", "UM", "Latin America and Caribbean", 0.730, 2.840),
    ("JPN", "Japan", "H", "East Asia and Pacific", 0.930, 124.517),
    ("JOR", "Jordan", "LM", "Middle East and North Africa", 0.760, 11.439),
    ("KAZ", "Kazakhstan", "UM", "Europe and Central Asia", 0.863, 20.330),
    ("KEN", "Kenya", "LM", "Sub-Saharan Africa", 0.635, 55.339),
    ("KIR", "Kiribati", "LM", "East Asia and Pacific", 0.672, 0.133),
    ("KOR", "Korea (Republic of)", "H", "East Asia and Pacific", 0.948, 51.713),
    ("KWT", "Kuwait", "H", "Middle East and North Africa", 0.857, 4.853),
    ("KGZ", "Kyrgyzstan", "LM", "Europe and Central Asia", 0.745, 7.100),
    ("LAO", "Lao People's Democratic Republic", "LM", "East Asia and Pacific", 0.616, 7.665),
    ("LVA", "Latvia", "H", "Europe and Central Asia", 0.887, 1.884),
    ("LBN", "Lebanon", "LM", "Middle East and North Africa", 0.739, 5.773),
    ("LSO", "Lesotho", "LM", "Sub-Saharan Africa", 0.560, 2.311),
    ("LBR", "Liberia", "L", "Sub-Saharan Africa", 0.522, 5.493),
    ("LBY", "Libya", "UM", "Middle East and North Africa", 0.722, 7.306),
    ("LIE", "Liechtenstein", "H", "Europe and Central Asia", 0.937, 0.040),
    ("LTU", "Lithuania", "H", "Europe and Central Asia", 0.895, 2.872),
    ("LUX", "Luxembourg", "H", "Europe and Central Asia", 0.938, 0.666),
    ("MDG", "Madagascar", "L", "Sub-Saharan Africa", 0.480, 31.196),
    ("MWI", "Malawi", "L", "Sub-Saharan Africa", 0.516, 21.104),
    ("MYS", "Malaysia", "UM", "East Asia and Pacific", 0.819, 35.126),
    ("MDV", "Maldives", "UM", "South Asia", 0.780, 0.526),
    ("MLI", "Mali", "L", "Sub-Saharan Africa", 0.427, 23.769),
    ("MLT", "Malta", "H", "Middle East and North Africa", 0.936, 0.553),
    ("MHL", "Marshall Islands", "UM", "East Asia and Pacific", 0.720, 0.039),
    ("MRT", "Mauritania", "LM", "Sub-Saharan Africa", 0.578, 5.022),
    ("MUS", "Mauritius", "UM", "Sub-Saharan Africa", 0.822, 1.249),
    ("MEX", "Mexico", "UM", "Latin America and Caribbean", 0.802, 129.740),
    ("FSM", "Micronesia (Federated States of)", "LM", "East Asia and Pacific", 0.619, 0.113),
    ("MDA", "Moldova (Republic of)", "UM", "Europe and Central Asia", 0.810, 2.458),
    ("MNG", "Mongolia", "UM", "East Asia and Pacific", 0.771, 3.481),
    ("MNE", "Montenegro", "UM", "Europe and Central Asia", 0.872, 0.624),
    ("MAR", "Morocco", "LM", "Middle East and North Africa", 0.722, 37.713),
    ("MOZ", "Mozambique", "L", "Sub-Saharan Africa", 0.503, 33.635),
    ("MMR", "Myanmar", "LM", "East Asia and Pacific", 0.614, 54.134),
    ("NAM", "Namibia", "UM", "Sub-Saharan Africa", 0.738, 2.963),
    ("NRU", "Nauru", "H", "East Asia and Pacific", 0.693, 0.012),
    ("NPL", "Nepal", "LM", "South Asia", 0.633, 29.695),
    ("NLD", "Netherlands", "H", "Europe and Central Asia", 0.960, 17.877),
    ("NZL", "New Zealand", "H", "East Asia and Pacific", 0.941, 5.200),
    ("NIC", "Nicaragua", "LM", "Latin America and Caribbean", 0.691, 6.824),
    ("NER", "Niger", "L", "Sub-Saharan Africa", 0.466, 26.160),
    ("NGA", "Nigeria", "LM", "Sub-Saharan Africa", 0.568, 227.883),
    ("MKD", "North Macedonia", "UM", "Europe and Central Asia", 0.826, 1.828),
    ("NOR", "Norway", "H", "Europe and Central Asia", 0.973, 5.520),
    ("OMN", "Oman", "H", "Middle East and North Africa", 0.858, 5.049),
    ("PAK", "Pakistan", "LM", "South Asia", 0.560, 247.504),
    ("PLW", "Palau", "H", "East Asia and Pacific", 0.818, 0.018),
    ("PSE", "Palestine, State of", "LM", "Middle East and North Africa", 0.688, 5.166),
    ("PAN", "Panama", "H", "Latin America and Caribbean", 0.842, 4.459),
    ("PNG", "Papua New Guinea", "LM", "East Asia and Pacific", 0.590, 10.390),
    ("PRY", "Paraguay", "UM", "Latin America and Caribbean", 0.767, 6.844),
    ("PER", "Peru", "UM", "Latin America and Caribbean", 0.802, 33.846),
    ("PHL", "Philippines", "LM", "East Asia and Pacific", 0.723, 114.891),
    ("POL", "Poland", "H", "Europe and Central Asia", 0.918, 36.687),
    ("PRT", "Portugal", "H", "Europe and Central Asia", 0.892, 10.578),
    ("QAT", "Qatar", "H", "Middle East and North Africa", 0.898, 2.656),
    ("ROU", "Romania", "H", "Europe and Central Asia", 0.847, 19.061),
    ("RUS", "Russian Federation", "H", "Europe and Central Asia", 0.853, 143.826),
    ("RWA", "Rwanda", "L", "Sub-Saharan Africa", 0.593, 13.954),
    ("KNA", "Saint Kitts and Nevis", "H", "Latin America and Caribbean", 0.844, 0.047),
    ("LCA", "Saint Lucia", "UM", "Latin America and Caribbean", 0.753, 0.179),
    ("VCT", "Saint Vincent and the Grenadines", "UM", "Latin America and Caribbean", 0.807, 0.101),
    ("WSM", "Samoa", "LM", "East Asia and Pacific", 0.730, 0.217),
    ("SMR", "San Marino", "H", "Europe and Central Asia", 0.893, 0.034),
    ("STP", "Sao Tome and Principe", "LM", "Sub-Saharan Africa", 0.642, 0.231),
    ("SAU", "Saudi Arabia", "H", "Middle East and North Africa", 0.922, 33.703),
    ("SEN", "Senegal", "LM", "Sub-Saharan Africa", 0.543, 18.078),
    ("SRB", "Serbia", "UM", "Europe and Central Asia", 0.842, 6.623),
    ("SYC", "Seychelles", "H", "Sub-Saharan Africa", 0.851, 0.120),
    ("SLE", "Sierra Leone", "L", "Sub-Saharan Africa", 0.503, 8.461),
    ("SGP", "Singapore", "H", "East Asia and Pacific", 0.949, 5.918),
    ("SVK", "Slovakia", "H", "Europe and Central Asia", 0.889, 5.427),
    ("SVN", "Slovenia", "H", "Europe and Central Asia", 0.936, 2.120),
    ("SLB", "Solomon Islands", "LM", "East Asia and Pacific", 0.598, 0.800),
    ("SOM", "Somalia", "L", "Sub-Saharan Africa", 0.416, 18.359),
    ("ZAF", "South Africa", "UM", "Sub-Saharan Africa", 0.727, 63.212),
    ("SSD", "South Sudan", "L", "Sub-Saharan Africa", 0.410, 11.483),
    ("ESP", "Spain", "H", "Europe and Central Asia", 0.926, 48.353),
    ("LKA", "Sri Lanka", "LM", "South Asia", 0.779, 22.037),
    ("SDN", "Sudan", "L", "Sub-Saharan Africa", 0.489, 50.043),
    ("SUR", "Suriname", "UM", "Latin America and Caribbean", 0.734, 0.629),
    ("SWE", "Sweden", "H", "Europe and Central Asia", 0.962, 10.537),
    ("CHE", "Switzerland", "H", "Europe and Central Asia", 0.971, 8.889),
    ("SYR", "Syrian Arab Republic", "L", "Middle East and North Africa", 0.563, 23.595),
    ("TJK", "Tajikistan", "LM", "Europe and Central Asia", 0.735, 10.390),
    ("TZA", "Tanzania (United Republic of)", "LM", "Sub-Saharan Africa", 0.570, 66.618),
    ("THA", "Thailand", "UM", "East Asia and Pacific", 0.796, 71.702),
    ("TLS", "Timor-Leste", "LM", "East Asia and Pacific", 0.664, 1.384),
    ("TGO", "Togo", "L", "Sub-Saharan Africa", 0.582, 8.224),
    ("TON", "Tonga", "UM", "East Asia and Pacific", 0.775, 0.105),
    ("TTO", "Trinidad and Tobago", "H", "Latin America and Caribbean", 0.816, 1.368),
    ("TUN", "Tunisia", "LM", "Middle East and North Africa", 0.746, 12.200),
    ("TKM", "Turkmenistan", "UM", "Europe and Central Asia", 0.761, 7.364),
    ("TUV", "Tuvalu", "UM", "East Asia and Pacific", 0.695, 0.010),
    ("TUR", "Türkiye", "UM", "Europe and Central Asia", 0.864, 85.326),
    ("UGA", "Uganda", "L", "Sub-Saharan Africa", 0.585, 48.657),
    ("UKR", "Ukraine", "UM", "Europe and Central Asia", 0.807, 37.733),
    ("ARE", "United Arab Emirates", "H", "Middle East and North Africa", 0.950, 10.484),
    ("GBR", "United Kingdom", "H", "Europe and Central Asia", 0.948, 68.526),
    ("USA", "United States", "H", "North America", 0.940, 336.755),
    ("URY", "Uruguay", "H", "Latin America and Caribbean", 0.859, 3.388),
    ("UZB", "Uzbekistan", "LM", "Europe and Central Asia", 0.766, 35.652),
    ("VUT", "Vanuatu", "LM", "East Asia and Pacific", 0.617, 0.320),
    ("VEN", "Venezuela", "", "Latin America and Caribbean", 0.719, 28.406),
    ("VNM", "Viet Nam", "LM", "East Asia and Pacific", 0.769, 100.352),
    ("YEM", "Yemen", "L", "Middle East and North Africa", 0.487, 39.391),
    ("ZMB", "Zambia", "LM", "Sub-Saharan Africa", 0.600, 20.724),
    ("ZWE", "Zimbabwe", "LM", "Sub-Saharan Africa", 0.626, 16.341)
]
GROUPS = [("North America", "North\nAmerica", SKY), ("Europe and Central Asia", "Europe and\nCentral Asia", SKY), ("East Asia and Pacific", "East Asia\nand Pacific", SKY), ("Latin America and Caribbean", "Latin\nAmerica", SKY), ("Middle East and North Africa", "Middle East,\nNorth Africa", SKY), ("South Asia", "South\nAsia", GOLD), ("Sub-Saharan Africa", "Sub-Saharan\nAfrica", SKY)]
S_PER_MILLION = 3.9     # scatter area, points squared, per million people
YLIM = (0.36, 1.0)
LABEL_POP = 100

def pack(xc, ys, sizes, xin, yin, span=0.49, step=0.005, tighten=(1.08, 0.9)):
    # largest first, each bubble takes the smallest offset from the column centre that clears those placed
    r = np.sqrt(np.asarray(sizes) / np.pi) / 72.0
    out = np.full(len(ys), np.nan); placed = []
    def clear(i, cand):
        return min([np.hypot((cand - px) * xin, (ys[i] - py) * yin) / (r[i] + pr) for px, py, pr in placed] or [9.0])
    for i in np.argsort(-np.asarray(sizes)):
        cands = [xc] + [xc + sgn * d for d in np.arange(step, span, step) for sgn in (1, -1)]
        c = next((c for c in cands if clear(i, c) >= tighten[0]), None)
        if c is None:
            c = max(cands, key=lambda c: clear(i, c))   # no clear spot: take the least crowded one
        out[i] = c; placed.append((c, ys[i], r[i]))
    return out

def plot(fig):
    ax = fig.add_axes([0.07, 0.13, 0.93, 0.87]); style_axes(ax, yticks=True)
    ax.spines["bottom"].set_visible(False)
    n = len(GROUPS); XL = (-0.55, n - 0.45)
    fw, fh = fig.get_size_inches()
    xin = fw * 0.93 / (XL[1] - XL[0]); yin = fh * 0.87 / (YLIM[1] - YLIM[0])
    for i, (key, name, col) in enumerate(GROUPS):
        g = sorted([r for r in ROWS if r[3] == key], key=lambda r: -r[4])
        ys = np.array([r[4] for r in g]); pop = np.array([r[5] for r in g]); s = pop * S_PER_MILLION
        x = pack(i, ys, s, xin, yin)
        ax.scatter(x, ys, s=s, facecolors=to_rgba(col, 0.62), edgecolors="none", zorder=3)
        avg = float(np.average(ys, weights=pop))
        ax.plot([i - 0.36, i + 0.36], [avg, avg], color=INK, lw=3.2, solid_capstyle="butt", zorder=5,
                path_effects=[pe.Stroke(linewidth=6.5, foreground="white"), pe.Normal()])
        for j, r in enumerate(g):
            if r[0] == "IND":
                ax.scatter([x[j]], [ys[j]], s=s[j], facecolors=NAVY, edgecolors="none", zorder=4)
                ax.text(x[j], ys[j], "India", color="white", fontsize=S_TICK, fontweight="bold", ha="center", va="center", zorder=7)
            elif r[5] >= LABEL_POP:
                ax.text(x[j], ys[j], r[0], color=INK, fontsize=S_TICK * 0.72, ha="center", va="center", zorder=6,
                        path_effects=[pe.withStroke(linewidth=3, foreground="white")])
    ax.axhline(0.700, color=INK, lw=2.2, dashes=(1, 1.6), zorder=2)
    ax.set_xlim(*XL); ax.set_ylim(*YLIM)
    ax.set_xticks(range(n)); ax.set_xticklabels([g[1] for g in GROUPS], fontsize=S_TICK * 0.8, linespacing=1.15)
    ax.tick_params(axis="x", length=0)
    ax.set_yticks([0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
    lg = fig.add_axes([0.07, 0.0, 0.93, 0.045]); lg.axis("off")
    LW = fw * 0.93; lg.set_xlim(0, LW); lg.set_ylim(0, fh * 0.045)
    cy = fh * 0.02; cur = 0.0
    lg.text(cur, cy, "Population, millions", fontsize=S_TICK, color=LABEL, ha="left", va="center"); cur += 2.55
    for pop in (1, 10, 100):
        r = np.sqrt(pop * S_PER_MILLION / np.pi) / 72.0
        lg.scatter([cur + r], [cy], s=pop * S_PER_MILLION, facecolors="none", edgecolors=LABEL, linewidths=1.6, clip_on=False)
        lg.text(cur + 2 * r + 0.08, cy, f"{pop:,}", fontsize=S_TICK, color=LABEL, ha="left", va="center")
        cur += 2 * r + 0.08 + 0.22 * len(f"{pop:,}") + 0.22
    cur += 0.15
    lg.plot([cur, cur + 0.5], [cy, cy], color=INK, lw=3.2)
    lg.text(cur + 0.62, cy, "Group average", fontsize=S_TICK, color=LABEL, ha="left", va="center")

compose(plot, "South Asia trails every region except Sub-Saharan Africa",
        "Human Development Index in 2025, by region",
        "Source: UNDP, Human Development Report 2026; World Bank.\nNote: One bubble per economy, sized by population in 2023. World Bank regions. Group averages are population-weighted. The dotted line marks 0.700, the threshold for high human development. Economies above 100 million people are labelled.\nRead more: movingfrontiers.substack.com/india-a-less-uncertain-glory",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["iso3", "economy", "income group 2023", "region", "HDI 2025", "population 2023 (millions)"],
          [list(r) for r in ROWS])
