# Figure 8: China and India's climb through the income classification, 1990 to 2050
#
# Frozen vintage, nothing is read from disk or the network.
#   Thresholds and classifications 1990-2025: World Bank OGHIST, 1 July 2026 release.
#   GNI per capita: World Bank WDI, July 2026 vintage, Atlas method, current US$.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2460, 150, 200
PX = 72 / DPI
GAP_TITLE_UNIT, GAP_UNIT_EXPL, GAP_HEAD_PLOT, GAP_PLOT_CAP, GAP_CAP_MARK = 34, 22, 70, 70, 90
NAVY, RED, SKY, GOLD = "#0B2265", "#D0412F", "#5B8FCC", "#C9962B"
GREEN, ORANGE = "#00897B", "#F9A825"          # upper-middle and lower-middle income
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
NAME = "260902-fig-8-climbing"
# GNI per capita, Atlas method, current US$
GNI_CN = {1990:330.0,1991:360.0,1992:400.0,1993:420.0,1994:470.0,1995:540.0,1996:660.0,1997:760.0,1998:800.0,1999:860.0,2000:950.0,2001:1020.0,2002:1130.0,2003:1300.0,2004:1530.0,2005:1790.0,2006:2090.0,2007:2550.0,2008:3140.0,2009:3740.0,2010:4410.0,2011:5130.0,2012:6010.0,2013:6860.0,2014:7600.0,2015:8040.0,2016:8360.0,2017:8830.0,2018:9720.0,2019:10510.0,2020:10740.0,2021:12220.0,2022:13170.0,2023:13750.0,2024:13660.0,2025:14230.0}
GNI_IN = {1990:390.0,1991:350.0,1992:350.0,1993:330.0,1994:340.0,1995:370.0,1996:400.0,1997:410.0,1998:410.0,1999:440.0,2000:440.0,2001:450.0,2002:460.0,2003:510.0,2004:610.0,2005:700.0,2006:780.0,2007:910.0,2008:990.0,2009:1110.0,2010:1210.0,2011:1350.0,2012:1460.0,2013:1500.0,2014:1540.0,2015:1580.0,2016:1670.0,2017:1790.0,2018:1970.0,2019:2070.0,2020:1900.0,2021:2170.0,2022:2360.0,2023:2490.0,2024:2550.0,2025:2760.0}
# official thresholds: low / lower-middle, lower-middle / upper-middle, upper-middle / high
TH = {1990:[610.0, 2465.0, 7620.0],1991:[635.0, 2555.0, 7910.0],1992:[675.0, 2695.0, 8355.0],1993:[695.0, 2785.0, 8625.0],1994:[725.0, 2895.0, 8955.0],1995:[765.0, 3035.0, 9385.0],1996:[785.0, 3115.0, 9645.0],1997:[785.0, 3125.0, 9655.0],1998:[760.0, 3030.0, 9360.0],1999:[755.0, 2995.0, 9265.0],2000:[755.0, 2995.0, 9265.0],2001:[745.0, 2975.0, 9205.0],2002:[735.0, 2935.0, 9075.0],2003:[765.0, 3035.0, 9385.0],2004:[825.0, 3255.0, 10065.0],2005:[875.0, 3465.0, 10725.0],2006:[905.0, 3595.0, 11115.0],2007:[935.0, 3705.0, 11455.0],2008:[975.0, 3855.0, 11905.0],2009:[995.0, 3945.0, 12195.0],2010:[1005.0, 3975.0, 12275.0],2011:[1025.0, 4035.0, 12475.0],2012:[1035.0, 4085.0, 12615.0],2013:[1045.0, 4125.0, 12745.0],2014:[1045.0, 4125.0, 12735.0],2015:[1025.0, 4035.0, 12475.0],2016:[1005.0, 3955.0, 12235.0],2017:[995.0, 3895.0, 12055.0],2018:[1025.0, 3995.0, 12375.0],2019:[1035.0, 4045.0, 12535.0],2020:[1045.0, 4095.0, 12695.0],2021:[1085.0, 4255.0, 13205.0],2022:[1135.0, 4465.0, 13845.0],2023:[1145.0, 4515.0, 14005.0],2024:[1135.0, 4495.0, 13935.0],2025:[1175.0, 4635.0, 14375.0]}
# from 2026: thresholds drift at the median annual rise of the decade to 2025; GNI per capita grows at each
# economy's median rate over the same decade
DRIFT = 0.012440
G_CN = 0.0501297896843995
G_IN = 0.0644091563708026
# income group and population in millions, for the csv
CLASS_CN = {1990: "L", 1991: "L", 1992: "L", 1993: "L", 1994: "L", 1995: "L", 1996: "L", 1997: "LM", 1998: "L", 1999: "LM", 2000: "LM", 2001: "LM", 2002: "LM", 2003: "LM", 2004: "LM", 2005: "LM", 2006: "LM", 2007: "LM", 2008: "LM", 2009: "LM", 2010: "UM", 2011: "UM", 2012: "UM", 2013: "UM", 2014: "UM", 2015: "UM", 2016: "UM", 2017: "UM", 2018: "UM", 2019: "UM", 2020: "UM", 2021: "UM", 2022: "UM", 2023: "UM", 2024: "UM", 2025: "UM", 2026: "H", 2027: "H", 2028: "H", 2029: "H", 2030: "H", 2031: "H", 2032: "H", 2033: "H", 2034: "H", 2035: "H", 2036: "H", 2037: "H", 2038: "H", 2039: "H", 2040: "H", 2041: "H", 2042: "H", 2043: "H", 2044: "H", 2045: "H", 2046: "H", 2047: "H", 2048: "H", 2049: "H", 2050: "H"}
CLASS_IN = {1990: "L", 1991: "L", 1992: "L", 1993: "L", 1994: "L", 1995: "L", 1996: "L", 1997: "L", 1998: "L", 1999: "L", 2000: "L", 2001: "L", 2002: "L", 2003: "L", 2004: "L", 2005: "L", 2006: "L", 2007: "LM", 2008: "LM", 2009: "LM", 2010: "LM", 2011: "LM", 2012: "LM", 2013: "LM", 2014: "LM", 2015: "LM", 2016: "LM", 2017: "LM", 2018: "LM", 2019: "LM", 2020: "LM", 2021: "LM", 2022: "LM", 2023: "LM", 2024: "LM", 2025: "LM", 2026: "LM", 2027: "LM", 2028: "LM", 2029: "LM", 2030: "LM", 2031: "LM", 2032: "LM", 2033: "LM", 2034: "LM", 2035: "LM", 2036: "UM", 2037: "UM", 2038: "UM", 2039: "UM", 2040: "UM", 2041: "UM", 2042: "UM", 2043: "UM", 2044: "UM", 2045: "UM", 2046: "UM", 2047: "UM", 2048: "UM", 2049: "UM", 2050: "UM"}
POP_CN = {1990: 1135.18, 1991: 1150.78, 1992: 1164.97, 1993: 1178.44, 1994: 1191.84, 1995: 1204.86, 1996: 1217.55, 1997: 1230.08, 1998: 1241.94, 1999: 1252.73, 2000: 1262.64, 2001: 1271.85, 2002: 1280.4, 2003: 1288.4, 2004: 1296.08, 2005: 1303.72, 2006: 1311.02, 2007: 1317.88, 2008: 1324.66, 2009: 1331.26, 2010: 1337.7, 2011: 1345.04, 2012: 1354.19, 2013: 1363.24, 2014: 1371.86, 2015: 1379.86, 2016: 1387.79, 2017: 1396.22, 2018: 1402.76, 2019: 1407.74, 2020: 1411.1, 2021: 1412.36, 2022: 1412.18, 2023: 1410.71, 2024: 1408.98, 2025: 1406.58, 2026: 1403.42, 2027: 1400.21, 2028: 1396.69, 2029: 1392.86, 2030: 1388.76, 2031: 1384.39, 2032: 1379.73, 2033: 1374.8, 2034: 1369.62, 2035: 1364.2, 2036: 1358.56, 2037: 1352.68, 2038: 1346.62, 2039: 1340.33, 2040: 1333.8, 2041: 1327.02, 2042: 1319.98, 2043: 1312.71, 2044: 1305.19, 2045: 1297.34, 2046: 1289.1, 2047: 1280.46, 2048: 1271.4, 2049: 1261.85, 2050: 1251.82}
POP_IN = {1990: 864.97, 1991: 883.93, 1992: 902.96, 1993: 922.12, 1994: 941.16, 1995: 960.3, 1996: 979.68, 1997: 999.13, 1998: 1018.67, 1999: 1038.23, 2000: 1057.92, 2001: 1077.9, 2002: 1097.6, 2003: 1116.8, 2004: 1135.99, 2005: 1154.68, 2006: 1172.88, 2007: 1190.68, 2008: 1207.93, 2009: 1225.52, 2010: 1243.48, 2011: 1261.22, 2012: 1278.67, 2013: 1295.83, 2014: 1312.28, 2015: 1328.02, 2016: 1343.94, 2017: 1359.66, 2018: 1374.66, 2019: 1389.03, 2020: 1402.62, 2021: 1414.2, 2022: 1425.42, 2023: 1438.07, 2024: 1450.94, 2025: 1463.87, 2026: 1476.63, 2027: 1489.16, 2028: 1501.43, 2029: 1513.42, 2030: 1525.14, 2031: 1536.54, 2032: 1547.61, 2033: 1558.32, 2034: 1568.69, 2035: 1578.69, 2036: 1588.33, 2037: 1597.54, 2038: 1606.3, 2039: 1614.64, 2040: 1622.58, 2041: 1630.12, 2042: 1637.24, 2043: 1643.92, 2044: 1650.19, 2045: 1656.07, 2046: 1661.55, 2047: 1666.63, 2048: 1671.31, 2049: 1675.62, 2050: 1679.59}
X = list(range(1990, 2051))
cn, ind, th = dict(GNI_CN), dict(GNI_IN), {y: list(v) for y, v in TH.items()}
for y in range(2026, 2051):
    cn[y] = cn[y - 1] * (1 + G_CN); ind[y] = ind[y - 1] * (1 + G_IN); th[y] = [v * (1 + DRIFT) for v in th[y - 1]]
COL = {"L": RED, "LM": ORANGE, "UM": GREEN, "H": NAVY}
TXT = dict(COL, LM="#B8860B")                       # a darker shade, for type on white
YLO, YHI = 190, 62000

def plot(fig):
    import matplotlib.patheffects as pe
    ax = fig.add_subplot(111); style_axes(ax, yticks=True); ax.set_yscale("log")
    V = dict(fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE)
    edges = [[YLO] * len(X)] + [[th[y][i] for y in X] for i in range(3)] + [[YHI] * len(X)]
    for g, lo, hi in zip(("L", "LM", "UM", "H"), edges, edges[1:]):
        ax.fill_between(X, lo, hi, color=COL[g], lw=0, zorder=0)
    for e in edges[1:4]:
        ax.plot(X, e, color="white", lw=2, alpha=0.85, dashes=(4, 2), zorder=2)
    ax.plot([2025.5] * 2, [YLO, YHI], color="white", lw=2.6, dashes=(1, 1.6), zorder=2)
    for name, d, col, rim, marks in (("China", cn, "white", INK, (1999, 2010, 2026)), ("India", ind, INK, "white", (2007, 2036))):
        halo = [pe.Stroke(linewidth=9.5, foreground=rim), pe.Normal()]
        ax.plot(X[:36], [d[y] for y in X[:36]], color=col, lw=5.5, solid_capstyle="round", path_effects=halo, zorder=5)
        ax.plot(X[35:], [d[y] for y in X[35:]], color=col, lw=5.5, dashes=(3, 1.6), dash_capstyle="butt", path_effects=halo, zorder=5)
        for y in marks:
            ax.plot(y, d[y], "o", mfc=col, mec=rim, mew=4, ms=18, zorder=7)
    def tag(x, y, s, on_white, ha):
        ax.text(x, y, s, color=INK if on_white else "white", ha=ha, va="center", zorder=8,
                bbox=dict(boxstyle="round,pad=0.25", facecolor="white" if on_white else INK, edgecolor="none"), **V)
    tag(1997.4, 1230, "1999", True, "right"); tag(2008.4, 6300, "2010", True, "right"); tag(2024.2, 21500, "2026", True, "right")
    tag(2008.9, 640, "2007", False, "left"); tag(2037.9, 4050, "2036", False, "left")
    tag(2041.5, 43500, "China", True, "right"); tag(2045.2, 14300, "India", False, "right")
    for g, s, lo, hi in (("H", "High\nincome", th[2050][2], YHI), ("UM", "Upper-\nmiddle\nincome", th[2050][1], th[2050][2]),
                         ("LM", "Lower-\nmiddle\nincome", th[2050][0], th[2050][1]), ("L", "Low\nincome", YLO, th[2050][0])):
        ax.text(2051, (lo * hi) ** 0.5, s, color=TXT[g], ha="left", va="center", linespacing=1.0, **V)
    ax.text(2024.7, YLO * 1.13, "Actual", color="white", ha="right", va="bottom", **V)
    ax.text(2026.3, YLO * 1.13, "Projected", color="white", ha="left", va="bottom", **V)
    ax.set_xlim(1990, 2050); ax.set_ylim(YLO, YHI)
    ax.set_xticks(range(1990, 2051, 10))
    t = [200, 500, 1000, 2000, 5000, 10000, 20000, 40000]
    ax.set_yticks(t); ax.set_yticklabels([f"{v:,}" for v in t]); ax.minorticks_off()

compose(plot, "Countries climb at different speeds",
        "GNI per capita of China and India, US dollars (Atlas method), log scale",
        "Source: World Bank OGHIST and WDI, July 2026 release.\n"
        "Note: Circles mark the year each economy crosses a threshold. After 2025, GNI per capita grows at its median rate of the past "
        "decade (China 5.0 percent, India 6.4 percent) and thresholds rise 1.244 percent a year.\n"
        "movingfrontiers.substack.com/reframing-development",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"),
          ["year", "status", "china_gni_pc", "china_class", "china_population_millions", "india_gni_pc", "india_class",
           "india_population_millions", "threshold_lic_lmic", "threshold_lmic_umic", "threshold_umic_hic"],
          [[y, "projected" if y > 2025 else "actual", round(cn[y]), CLASS_CN[y], POP_CN[y], round(ind[y]), CLASS_IN[y], POP_IN[y]]
           + [round(v) for v in th[y]] for y in X])
