# Chart 14: Change in the four HDI indicators, all countries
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
NAME = "chart-14-indicator-changes-all-countries"
# Change in each HDI indicator between 2011 and 2025, all 192 countries with data; India marked.
# UNDP, Human Development Report 2026. GNI per capita in 2021 PPP dollars, change in percent.
ROWS = [
    ("AFG", "Afghanistan", 5.29, 1.36, 0.61, -31.6),
    ("ALB", "Albania", 1.65, 2.81, 1.23, 96.5),
    ("DZA", "Algeria", 2.31, 1.14, 2.25, 1.1),
    ("AND", "Andorra", 0.03, 3.00, 1.42, 10.7),
    ("AGO", "Angola", 6.89, 0.93, 2.72, -30.9),
    ("ATG", "Antigua and Barbuda", 0.92, 0.17, 0.97, 17.7),
    ("ARG", "Argentina", 1.59, 1.39, 0.90, -6.5),
    ("ARM", "Armenia", 2.82, 0.82, 0.44, 62.7),
    ("AUS", "Australia", 2.12, 0.37, 0.86, 15.0),
    ("AUT", "Austria", 1.46, 0.03, 0.36, 1.1),
    ("AZE", "Azerbaijan", 4.17, 1.36, 0.46, 24.1),
    ("BHS", "Bahamas", 1.29, 0.81, 0.74, 9.3),
    ("BHR", "Bahrain", 2.44, 1.91, 2.91, 13.9),
    ("BGD", "Bangladesh", 6.69, 1.86, 1.89, 112.4),
    ("BRB", "Barbados", 0.89, -2.12, 0.34, 10.3),
    ("BLR", "Belarus", 3.72, -1.62, 1.10, 16.0),
    ("BEL", "Belgium", 2.06, -0.13, 1.53, 12.4),
    ("BLZ", "Belize", 2.93, -0.26, -0.19, 14.4),
    ("BEN", "Benin", 2.68, -0.87, 0.94, 49.6),
    ("BTN", "Bhutan", 4.25, 1.38, 3.55, 47.0),
    ("BOL", "Bolivia (Plurinational State of)", 2.63, 0.36, 1.63, 6.8),
    ("BIH", "Bosnia and Herzegovina", 1.28, 0.75, 3.99, 70.1),
    ("BWA", "Botswana", 9.71, -0.13, 1.26, 23.2),
    ("BRA", "Brazil", 2.15, 0.95, 1.73, 4.9),
    ("BRN", "Brunei Darussalam", 0.84, -0.41, 1.71, -24.5),
    ("BGR", "Bulgaria", 1.79, 0.00, 0.93, 66.3),
    ("BFA", "Burkina Faso", 4.47, 1.75, 1.45, 35.2),
    ("BDI", "Burundi", 6.17, -2.12, 1.66, 6.6),
    ("CPV", "Cabo Verde", 3.49, 0.57, 0.43, 54.2),
    ("KHM", "Cambodia", 3.10, 0.38, 2.00, 97.0),
    ("CMR", "Cameroon", 6.77, 0.03, 2.24, 18.0),
    ("CAN", "Canada", 1.37, 0.25, 0.36, 6.2),
    ("CAF", "Central African Republic", 7.79, 2.07, 0.70, -11.5),
    ("TCD", "Chad", 5.00, 1.16, 0.58, -14.2),
    ("CHL", "Chile", 2.30, 2.01, 2.69, 29.6),
    ("CHN", "China", 2.48, 2.88, 1.15, 121.3),
    ("COL", "Colombia", 2.91, -0.08, 2.01, 31.2),
    ("COM", "Comoros", 4.15, 3.69, 1.57, 8.8),
    ("COG", "Congo", 3.91, 2.96, 0.78, -47.3),
    ("COD", "Congo (Democratic Republic of the)", 5.32, 2.29, 1.91, 33.4),
    ("CRI", "Costa Rica", 1.57, 1.97, 1.02, 40.2),
    ("HRV", "Croatia", 1.93, 1.50, 0.86, 59.4),
    ("CUB", "Cuba", 0.40, -2.03, -0.57, 5.6),
    ("CYP", "Cyprus", 1.13, 3.67, 1.22, 16.8),
    ("CZE", "Czechia", 2.30, -0.20, 0.29, 33.3),
    ("CIV", "Côte d'Ivoire", 6.31, 4.28, 0.70, 147.9),
    ("DNK", "Denmark", 2.46, -0.24, 0.69, 23.1),
    ("DJI", "Djibouti", 5.07, 1.22, 1.20, 92.0),
    ("DMA", "Dominica", -0.07, -0.39, 1.19, 14.4),
    ("DOM", "Dominican Republic", 1.49, 0.37, 2.60, 64.1),
    ("ECU", "Ecuador", 2.58, 0.74, 1.25, 14.3),
    ("EGY", "Egypt", 2.76, 2.08, 1.84, 23.1),
    ("SLV", "El Salvador", 1.33, -1.34, 1.09, 26.4),
    ("GNQ", "Equatorial Guinea", 5.27, 3.35, 0.81, -62.8),
    ("ERI", "Eritrea", 4.92, 0.29, 1.01, 2.5),
    ("EST", "Estonia", 3.13, -1.04, 0.20, 37.8),
    ("SWZ", "Eswatini (Kingdom of)", 15.34, 1.42, 2.77, 15.4),
    ("ETH", "Ethiopia", 7.29, 1.22, 1.94, 137.4),
    ("FJI", "Fiji", 0.74, 3.15, 0.77, 34.5),
    ("FIN", "Finland", 1.85, 2.52, 0.73, 1.6),
    ("FRA", "France", 1.80, 0.64, 1.08, 9.4),
    ("GAB", "Gabon", 3.60, 1.13, 2.11, 37.2),
    ("GMB", "Gambia", 4.69, 1.48, 2.02, 30.9),
    ("GEO", "Georgia", 2.34, 1.71, 0.32, 118.4),
    ("DEU", "Germany", 1.35, 0.26, 0.43, 11.3),
    ("GHA", "Ghana", 4.27, 1.05, 1.63, 52.0),
    ("GRC", "Greece", 1.59, 3.85, 1.53, 17.5),
    ("GRD", "Grenada", 0.66, 1.13, 0.41, 29.7),
    ("GTM", "Guatemala", 2.57, -0.45, 1.36, 34.0),
    ("GIN", "Guinea", 4.28, 2.06, 1.10, 51.5),
    ("GNB", "Guinea-Bissau", 6.75, 1.20, 0.66, 39.1),
    ("GUY", "Guyana", 3.98, -0.23, 1.44, 710.5),
    ("HTI", "Haiti", 3.72, 0.35, 0.56, -7.5),
    ("HND", "Honduras", 3.10, -0.46, 1.22, 18.4),
    ("HKG", "Hong Kong, China (SAR)", 2.61, 2.85, 0.76, 27.6),
    ("HUN", "Hungary", 2.41, 0.51, 0.40, 38.7),
    ("ISL", "Iceland", 1.18, -0.62, 1.17, 30.5),
    ("IND", "India", 4.86, 1.53, 2.05, 98.3),
    ("IDN", "Indonesia", 2.81, 2.57, 1.46, 58.2),
    ("IRN", "Iran (Islamic Republic of)", 3.33, 1.08, 1.28, -30.2),
    ("IRQ", "Iraq", 4.09, 1.59, 0.36, -19.4),
    ("IRL", "Ireland", 2.02, 0.70, 1.18, 105.7),
    ("ISR", "Israel", 0.78, -0.26, 0.18, 28.5),
    ("ITA", "Italy", 1.80, 0.45, 1.11, 9.8),
    ("JAM", "Jamaica", -0.52, -0.39, 1.66, 15.5),
    ("JPN", "Japan", 2.33, 0.18, 0.52, 16.2),
    ("JOR", "Jordan", 4.20, 0.71, 0.48, -10.8),
    ("KAZ", "Kazakhstan", 5.56, 1.83, 1.05, 44.8),
    ("KEN", "Kenya", 2.73, 0.97, 2.63, 63.4),
    ("KIR", "Kiribati", 0.82, 3.81, 1.58, 99.7),
    ("KOR", "Korea (Republic of)", 3.36, 0.01, 1.19, 40.0),
    ("KWT", "Kuwait", 2.92, 1.84, 0.73, -34.6),
    ("KGZ", "Kyrgyzstan", 4.22, 1.22, 0.66, 117.2),
    ("LAO", "Lao People's Democratic Republic", 4.97, -1.22, 1.26, 83.4),
    ("LVA", "Latvia", 2.76, 0.16, 0.97, 56.5),
    ("LBN", "Lebanon", 0.31, -0.62, 1.51, -45.8),
    ("LSO", "Lesotho", 11.29, -0.59, 1.99, 6.6),
    ("LBR", "Liberia", 2.98, 0.53, 2.59, 38.0),
    ("LBY", "Libya", 3.24, -1.58, -0.39, 23.5),
    ("LIE", "Liechtenstein", 1.77, 0.51, 0.30, 26.6),
    ("LTU", "Lithuania", 2.71, -1.05, 0.68, 64.1),
    ("LUX", "Luxembourg", 2.21, 0.54, 0.88, -0.4),
    ("MDG", "Madagascar", 1.18, -1.01, -0.05, 1.7),
    ("MWI", "Malawi", 8.88, -0.64, 0.55, -1.0),
    ("MYS", "Malaysia", 1.50, -0.46, 1.41, 46.0),
    ("MDV", "Maldives", 4.37, 0.85, 2.53, -7.2),
    ("MLI", "Mali", 4.52, -0.44, -0.39, 17.3),
    ("MLT", "Malta", 2.83, 1.13, 2.38, 65.9),
    ("MHL", "Marshall Islands", 2.56, 0.70, -0.08, 88.1),
    ("MRT", "Mauritania", 3.19, 0.85, 1.09, 17.0),
    ("MUS", "Mauritius", 1.20, 1.17, 1.81, 60.1),
    ("MEX", "Mexico", 1.53, 1.41, 1.52, 9.8),
    ("FSM", "Micronesia (Federated States of)", 2.53, 0.55, 1.10, 2.2),
    ("MDA", "Moldova (Republic of)", 1.30, 4.35, 0.38, 73.4),
    ("MNG", "Mongolia", 5.07, 0.06, -0.34, 125.3),
    ("MNE", "Montenegro", 1.47, 0.23, 1.81, 66.4),
    ("MAR", "Morocco", 4.42, 3.96, 2.02, 35.0),
    ("MOZ", "Mozambique", 8.24, 1.39, 2.36, 12.4),
    ("MMR", "Myanmar", 3.44, 1.88, 1.55, 46.9),
    ("NAM", "Namibia", 11.01, 1.36, 2.55, 14.1),
    ("NRU", "Nauru", 2.15, 1.41, 2.77, 173.1),
    ("NPL", "Nepal", 3.78, 1.22, 1.34, 75.3),
    ("NLD", "Netherlands", 1.34, 0.55, 0.90, 15.2),
    ("NZL", "New Zealand", 1.55, -0.30, 0.39, 18.7),
    ("NIC", "Nicaragua", 3.24, 0.50, 1.50, 43.0),
    ("NER", "Niger", 4.06, 4.36, 0.96, 52.4),
    ("NGA", "Nigeria", 3.29, 0.67, 1.91, 32.3),
    ("MKD", "North Macedonia", 2.54, 1.27, 2.10, 57.3),
    ("NOR", "Norway", 2.36, 0.98, 0.63, 34.5),
    ("OMN", "Oman", 2.71, -1.95, 3.64, -27.1),
    ("PAK", "Pakistan", 3.28, 2.21, 0.14, 38.3),
    ("PLW", "Palau", 0.85, 0.69, 1.18, 16.2),
    ("PSE", "Palestine, State of", -0.46, -0.45, 1.55, -31.4),
    ("PAN", "Panama", 3.30, 0.70, 1.01, 56.0),
    ("PNG", "Papua New Guinea", 3.01, 4.01, 0.81, 32.0),
    ("PRY", "Paraguay", 1.32, 0.63, 1.41, 28.2),
    ("PER", "Peru", 4.79, 1.66, 0.80, 31.3),
    ("PHL", "Philippines", 0.97, 2.35, 0.06, 70.1),
    ("POL", "Poland", 2.41, 1.47, 0.93, 67.6),
    ("PRT", "Portugal", 2.14, 1.21, 1.23, 24.8),
    ("QAT", "Qatar", 2.69, 0.97, 2.81, -14.9),
    ("ROU", "Romania", 1.96, -1.74, 0.77, 79.3),
    ("RUS", "Russian Federation", 3.80, 0.21, 0.07, 19.9),
    ("RWA", "Rwanda", 4.76, 1.04, 1.26, 87.3),
    ("KNA", "Saint Kitts and Nevis", 1.02, 2.52, 0.99, 25.9),
    ("LCA", "Saint Lucia", 0.04, -0.93, 0.31, 7.4),
    ("VCT", "Saint Vincent and the Grenadines", 0.90, 1.70, 1.65, 48.4),
    ("WSM", "Samoa", 0.56, 0.30, 1.42, 32.9),
    ("SMR", "San Marino", 2.21, -0.54, 1.61, 2.5),
    ("STP", "Sao Tome and Principe", 5.96, 2.63, 0.82, 12.8),
    ("SAU", "Saudi Arabia", 3.38, 3.00, 3.09, -13.0),
    ("SEN", "Senegal", 4.36, 0.31, 0.92, 52.4),
    ("SRB", "Serbia", 2.42, 0.35, 1.53, 58.9),
    ("SYC", "Seychelles", 0.63, 6.15, 0.39, 31.8),
    ("SLE", "Sierra Leone", 9.56, 0.58, 0.23, 26.7),
    ("SGP", "Singapore", 2.06, 2.33, 1.12, 29.1),
    ("SVK", "Slovakia", 2.63, 0.03, 0.80, 23.1),
    ("SVN", "Slovenia", 2.35, 0.48, 0.90, 30.5),
    ("SLB", "Solomon Islands", 2.01, 0.11, 0.86, -0.0),
    ("ZAF", "South Africa", 5.89, 1.00, 0.72, -5.1),
    ("SSD", "South Sudan", 0.18, 0.57, -0.26, -54.8),
    ("ESP", "Spain", 1.78, 0.99, 1.57, 18.4),
    ("LKA", "Sri Lanka", 3.11, -0.54, 0.31, 26.6),
    ("SDN", "Sudan", 3.52, 1.12, 1.05, -53.5),
    ("SUR", "Suriname", 4.08, -0.19, 0.31, -14.3),
    ("SWE", "Sweden", 1.82, 2.71, 0.59, 11.7),
    ("CHE", "Switzerland", 1.66, 0.84, 0.71, 3.0),
    ("SYR", "Syrian Arab Republic", 0.73, -4.38, -0.44, -56.6),
    ("TJK", "Tajikistan", 3.35, 1.48, 0.63, 46.2),
    ("TZA", "Tanzania (United Republic of)", 5.80, 0.37, 0.84, 43.9),
    ("THA", "Thailand", 1.53, 0.97, 1.48, 32.0),
    ("TLS", "Timor-Leste", 4.11, 0.04, 5.59, -70.8),
    ("TGO", "Togo", 5.53, 1.34, 2.79, 39.1),
    ("TON", "Tonga", 1.79, 2.45, 0.18, 34.4),
    ("TTO", "Trinidad and Tobago", 1.52, 1.15, 0.17, -7.2),
    ("TUN", "Tunisia", 2.43, 0.21, 0.77, -2.0),
    ("TKM", "Turkmenistan", 1.46, 2.41, 0.78, 31.4),
    ("TUV", "Tuvalu", 2.45, 0.87, 1.43, 46.0),
    ("TUR", "Türkiye", 3.00, 4.30, 2.01, 65.6),
    ("UGA", "Uganda", 7.92, 0.82, 0.92, 18.6),
    ("UKR", "Ukraine", 4.15, -1.05, 0.57, 35.3),
    ("ARE", "United Arab Emirates", 1.33, 2.11, 2.76, 3.8),
    ("GBR", "United Kingdom", 0.80, 1.96, 0.48, 14.6),
    ("USA", "United States", 0.91, -0.67, 0.88, 28.2),
    ("URY", "Uruguay", 1.84, 2.25, 1.54, 28.0),
    ("UZB", "Uzbekistan", 2.52, 2.20, 0.88, 77.7),
    ("VUT", "Vanuatu", 2.11, 0.79, 1.13, 12.0),
    ("VEN", "Venezuela", -0.25, -0.53, 0.45, -63.9),
    ("VNM", "Viet Nam", 1.17, 2.05, 1.41, 114.1),
    ("YEM", "Yemen", 2.17, 1.72, 2.36, -68.7),
    ("ZMB", "Zambia", 8.86, 0.04, 1.32, 9.4),
    ("ZWE", "Zimbabwe", 9.44, 0.13, 1.41, 42.3)
]
PANELS = [("Life expectancy, years", 2, "{:+.1f}", (-6, 12)), ("Expected years of schooling", 3, "{:+.1f}", (-3.5, 6)),
          ("Mean years of schooling", 4, "{:+.1f}", (-1.5, 4.5)), ("GNI per capita, percent", 5, "{:+.0f}", (-60, 190))]

def plot(fig):
    gs = fig.add_gridspec(4, 1, hspace=1.75, left=0, right=1, top=0.94, bottom=0.05)
    rng = np.random.RandomState(7)
    for k, (head, j, fmt, xl) in enumerate(PANELS):
        ax = fig.add_subplot(gs[k]); style_axes(ax)
        v = np.array([r[j] for r in ROWS]); me = [r[j] for r in ROWS if r[0] == "IND"][0]
        vv = np.clip(v, xl[0], xl[1])
        ax.scatter(vv, rng.uniform(-0.8, 0.8, len(v)), s=120, color=SKY, alpha=0.5, edgecolors="none", zorder=2)
        med = float(np.median(v))
        ax.plot([med, med], [-1.15, 1.15], color=INK, lw=3, zorder=3)
        ax.scatter([me], [0], s=520, color=NAVY, edgecolors="white", linewidths=2, zorder=5)
        rank = int((v > me).sum() + 1)
        ax.text(me, 1.45, "India " + fmt.format(me) + f" (rank {rank})", color=NAVY, fontsize=S_TICK, fontweight="bold",
                ha="center", va="bottom")
        ax.text(1, 1.3, "Median country " + fmt.format(med), transform=ax.transAxes, color=LABEL, fontsize=S_TICK, ha="right", va="bottom")
        ax.set_xlim(*xl); ax.set_ylim(-2.3, 2.3)
        ax.text(0, 1.3, head, transform=ax.transAxes, color=INK, fontsize=S_LABEL, fontweight="bold", ha="left", va="bottom")
        ax.axvline(0, color=INK, lw=1.6, dashes=(1, 1.6), zorder=1)

compose(plot, "India gained more than the median country on all four HDI indicators",
        "Change in each HDI indicator from 2011 to 2025, one dot per country",
        "Source: UNDP, Human Development Report 2026.\nNote: 192 countries. The vertical bar marks the median country. GNI per capita is in 2021 PPP dollars. A few values beyond the axis range are shown at its edge.\nRead more: movingfrontiers.substack.com/india-a-less-uncertain-glory",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["iso3", "economy", "life expectancy (years)", "expected years of schooling",
          "mean years of schooling", "GNI per capita (percent)"], [list(r) for r in ROWS])
