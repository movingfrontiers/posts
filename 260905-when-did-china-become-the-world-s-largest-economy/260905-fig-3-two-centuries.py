# Figure 3: Two centuries of China and the United States
#
# Maddison Project Database 2023 (Bolt and van Zanden): real GDP, GDP per capita times population, billions of 2011 international dollars.
# China has no annual estimates for most years before 1950; the line connects the years that exist.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2130, 150, 200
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
NAME = "260905-fig-3-two-centuries"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
year,china_gdp_bn_2011_intl_usd,united_states_gdp_bn_2011_intl_usd
1820,336.042,26.69
1821,,27.964
1822,,29.658
1823,,30.227
1824,,31.982
1825,,33.62
1826,,34.81
1827,,35.894
1828,,36.861
1829,,36.569
1830,346.014,40.238
1831,,44.058
1832,,47.057
1833,,50.15
1834,,49.145
1835,,52.438
1836,,54.66
1837,,54.344
1838,,55.243
1839,,59.39
1840,349.788,57.904
1841,,58.728
1842,,60.164
1843,,63.128
1844,,68.683
1845,,71.88
1846,,74.456
1847,,78.626
1848,,82.933
1849,,82.996
1850,353.496,85.638
1851,,92.211
1852,,100.198
1853,,110.971
1854,,114.357
1855,,115.306
1856,,121.206
1857,,122.03
1858,,126.084
1859,,133.003
1860,,140.152
1861,,140.904
1862,,149.042
1863,,162.622
1864,,172.059
1865,,167.081
1866,,169.593
1867,,179.172
1868,,185.632
1869,,194.685
1870,338.31,193.278
1871,,202.149
1872,,210.342
1873,,220.908
1874,,219.512
1875,,230.981
1876,,233.742
1877,,241.295
1878,,251.432
1879,,282.359
1880,,315.652
1881,,326.883
1882,,347.743
1883,,356.233
1884,,362.654
1885,,365.399
1886,,376.421
1887,343.239,393.366
1888,,391.556
1889,,415.86
1890,366.32,421.879
1891,,440.079
1892,,482.817
1893,,459.473
1894,,446.221
1895,,500.099
1896,,489.991
1897,,536.745
1898,,547.965
1899,,597.661
1900,388.8,613.998
1901,,683.106
1902,,690.127
1903,,723.766
1904,,714.622
1905,,767.533
1906,,855.994
1907,,869.071
1908,,799.356
1909,,890.11
1910,,893.975
1911,387.034,917.452
1912,,954.787
1913,430.583,986.598
1914,,905.134
1915,,925.041
1916,,1046.398
1917,,1014.196
1918,,1099.047
1919,,1102.17
1920,,1085.155
1921,,1054.214
1922,,1105.913
1923,,1244.264
1924,,1274.654
1925,,1296.54
1926,,1372.771
1927,,1378.145
1928,,1385.247
1929,488.735,1461.345
1930,494.868,1322.627
1931,500.03,1237.726
1932,515.663,1051.217
1933,461.5,1015.525
1934,470.973,1100.53
1935,508.829,1237.782
1936,540.976,1359.902
1937,528.002,1462.309
1938,514.876,1373.408
1939,,1469.481
1940,,1592.32
1941,,1815.099
1942,,2013.171
1943,,2203.245
1944,,2361.836
1945,,2314.668
1946,,2103.901
1947,,2070.709
1948,,2168.923
1949,,2126.236
1950,436.905,2320.61
1951,529.606,2497.408
1952,595.649,2590.802
1953,672.668,2709.833
1954,624.48,2691.885
1955,681.085,2882.221
1956,738.922,2938.405
1957,761.703,2993.554
1958,766.245,2963.55
1959,743.928,3183.157
1960,705.093,3262.376
1961,577.128,3338.584
1962,616.503,3539.745
1963,705.534,3692.868
1964,804.505,3906.86
1965,896.127,4156.141
1966,927.339,4428.3
1967,933.378,4538.98
1968,912.373,4754.926
1969,1006.176,4903.77
1970,1144.004,4912.636
1971,1216.238,5065.682
1972,1233.565,5334.297
1973,1334.375,5637.203
1974,1367.632,5621.366
1975,1460.734,5605.795
1976,1413.711,5899.591
1977,1493.489,6166.912
1978,1667.552,6518.624
1979,1801.38,6740.172
1980,1893.784,6743.208
1981,1949.955,6911.865
1982,2128.598,6782.207
1983,2278.862,7066.237
1984,2534.0,7581.108
1985,2752.674,7874.872
1986,2931.539,8146.028
1987,3177.307,8432.567
1988,3354.463,8787.203
1989,3380.56,9091.291
1990,3385.122,9250.378
1991,3508.948,9224.688
1992,3755.038,9552.658
1993,4126.17,9814.94
1994,4438.753,10211.204
1995,4810.0,10488.857
1996,5127.59,10886.953
1997,5291.339,11375.561
1998,5338.703,11881.793
1999,5578.503,12438.445
2000,5952.682,12947.418
2001,6329.737,13073.81
2002,6814.494,13307.343
2003,7248.623,13680.912
2004,7830.953,14198.91
2005,8602.94,14673.826
2006,9489.543,15065.164
2007,10358.206,15333.183
2008,10799.148,15288.553
2009,11572.544,14864.003
2010,12858.808,15239.587
2011,13691.527,15477.886
2012,14773.158,15830.888
2013,15925.464,16122.473
2014,17103.948,16491.318
2015,18301.225,16937.635
2016,19545.708,17220.066
2017,20894.362,17606.125
2018,22294.284,18124.693
2019,23631.941,18540.553
2020,24151.844,18027.36
2021,26180.599,19099.379
2022,26966.017,19493.171
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
C = {int(r["year"]): float(r["china_gdp_bn_2011_intl_usd"]) for r in ROWS if r["china_gdp_bn_2011_intl_usd"]}
U = {int(r["year"]): float(r["united_states_gdp_bn_2011_intl_usd"]) for r in ROWS if r["united_states_gdp_bn_2011_intl_usd"]}
PEAK = max((y for y in C if 1940 <= y <= 1990 and y in U), key=lambda y: U[y] / C[y])      # widest US lead
CN_LEADS = next(y for y in sorted(C) if y > PEAK and C[y] > U[y])                          # first year China is ahead again
US_LEADS = next(y for y in sorted(C) if y in U and U[y] > C[y])                            # first year with both, the US ahead
assert (PEAK, CN_LEADS, US_LEADS) == (1961, 2014, 1887) and round(C[1820] / U[1820], 1) == 12.6 and round(U[PEAK] / C[PEAK], 1) == 5.8 and round(C[2022] / U[2022], 1) == 1.4

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True); ax.set_yscale("log")
    for d, col in ((U, NAVY), (C, RED)):
        ax.plot(sorted(d), [d[y] for y in sorted(d)], color=col, lw=5.5, solid_capstyle="round", zorder=3)
    for y in (1820, PEAK):                                    # the two widest gaps
        ax.plot([y, y], [min(C[y], U[y]), max(C[y], U[y])], color=LABEL, lw=2, zorder=2)
    T(ax, 1823, C[1820] * 1.5, f"China {C[1820] / U[1820]:.1f} times\nthe US in 1820", LABEL, ha="left", va="bottom", linespacing=1.05)
    T(ax, PEAK, C[PEAK] / 1.45, f"US {U[PEAK] / C[PEAK]:.1f} times\nChina in {PEAK}", LABEL, va="top", linespacing=1.05)
    ax.plot(US_LEADS, U[US_LEADS], "o", color=NAVY, ms=13, zorder=4, mfc="white", mew=3.5)
    T(ax, US_LEADS + 3, C[US_LEADS] / 1.4, f"US takes the\nlead, {US_LEADS}", NAVY, ha="left", va="top", linespacing=1.05)
    ax.plot(CN_LEADS, C[CN_LEADS], "o", color=RED, ms=13, zorder=4, mfc="white", mew=3.5)
    T(ax, CN_LEADS - 4, C[CN_LEADS] * 1.7, f"China retakes\nthe lead, {CN_LEADS}", RED, ha="right", va="bottom", linespacing=1.05)
    for d, col, s, k in ((C, RED, "China, 1.4\ntimes the US", 1.35), (U, NAVY, "United\nStates", 1 / 2.0)):
        ax.plot(2022, d[2022], "o", color=col, ms=13, zorder=4); T(ax, 2027, d[2022] * k, s, col, ha="left", linespacing=1.0)
    ax.set_xlim(1814, 2073); ax.set_ylim(20, 90000); ax.set_xticks(range(1820, 2021, 40))
    ax.set_yticks([100, 1000, 10000]); ax.set_yticklabels(["100", "1,000", "10,000"]); ax.minorticks_off(); ax.tick_params(axis="y", which="both", length=0)

compose(plot, "Two centuries of China and the United States", "GDP, billions of 2011 international dollars, log scale, 1820 to 2022",
        "Source: Maddison Project Database 2023.\n"
        "Note: China has no annual estimates for most years before 1950.\n"
        "Read more: movingfrontiers.substack.com/when-did-china-become-the-worlds",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
