# Figure 2: GDP per capita relative to the frontier, 1820 to 2022
#
# Bolt and van Zanden, Maddison Project Database 2023: regional aggregates as published, constant 2011 international dollars. Decadal to
# 2010 and annual from 2015; lines run straight across the gaps in the nineteenth and early twentieth centuries.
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
NAME = "260902-fig-2-frontier-gap"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
year,region,gdp_per_capita_2011_intl_usd,pct_of_western_offshoots
1820,Western offshoots,2513.0454,100.0
1820,Western Europe,2170.7048,86.3775
1820,East Asia,911.1599,36.2572
1820,Eastern Europe,1044.5385,41.5646
1820,Middle East and North Africa,885.8996,35.252
1820,Latin America,956.9071,38.0776
1820,South and South East Asia,919.2012,36.5772
1820,Sub Saharan Africa,1188.0,47.2733
1830,Western offshoots,2886.7632,100.0
1830,Western Europe,2314.693,80.183
1830,East Asia,846.0,29.3062
1830,Eastern Europe,,
1830,Middle East and North Africa,,
1830,Latin America,925.0,32.0428
1830,South and South East Asia,934.8959,32.3856
1830,Sub Saharan Africa,,
1840,Western offshoots,3167.8643,100.0
1840,Western Europe,2528.1648,79.8066
1840,East Asia,849.0,26.8004
1840,Eastern Europe,,
1840,Middle East and North Africa,,
1840,Latin America,1081.0,34.1239
1840,South and South East Asia,938.7899,29.6348
1840,Sub Saharan Africa,,
1850,Western offshoots,3474.4102,100.0
1850,Western Europe,2670.193,76.8531
1850,East Asia,899.6576,25.8938
1850,Eastern Europe,1290.5618,37.1448
1850,Middle East and North Africa,,
1850,Latin America,1067.8584,30.735
1850,South and South East Asia,926.9601,26.6796
1850,Sub Saharan Africa,,
1860,Western offshoots,4214.441,100.0
1860,Western Europe,3028.8774,71.869
1860,East Asia,,
1860,Eastern Europe,,
1860,Middle East and North Africa,,
1860,Latin America,1588.0,37.68
1860,South and South East Asia,888.649,21.0858
1860,Sub Saharan Africa,,
1870,Western offshoots,4647.454,100.0
1870,Western Europe,3287.7605,70.7433
1870,East Asia,993.6216,21.3799
1870,Eastern Europe,1518.355,32.6707
1870,Middle East and North Africa,1085.2244,23.3509
1870,Latin America,1292.8846,27.8192
1870,South and South East Asia,850.245,18.2949
1870,Sub Saharan Africa,1286.0,27.6711
1880,Western offshoots,6019.124,100.0
1880,Western Europe,3584.9082,59.5586
1880,East Asia,,
1880,Eastern Europe,,
1880,Middle East and North Africa,,
1880,Latin America,1441.5989,23.9503
1880,South and South East Asia,1062.8734,17.6583
1880,Sub Saharan Africa,,
1890,Western offshoots,6480.9556,100.0
1890,Western Europe,4079.0337,62.9388
1890,East Asia,1048.869,16.1839
1890,Eastern Europe,1582.6404,24.4199
1890,Middle East and North Africa,,
1890,Latin America,1672.813,25.8112
1890,South and South East Asia,957.0396,14.767
1890,Sub Saharan Africa,,
1900,Western offshoots,7740.8506,100.0
1900,Western Europe,4724.0073,61.027
1900,East Asia,1086.2826,14.0331
1900,Eastern Europe,2015.9938,26.0436
1900,Middle East and North Africa,,
1900,Latin America,1713.7573,22.1391
1900,South and South East Asia,997.5472,12.8868
1900,Sub Saharan Africa,,
1910,Western offshoots,9354.691,100.0
1910,Western Europe,5121.3467,54.7463
1910,East Asia,1056.0726,11.2892
1910,Eastern Europe,2240.678,23.9525
1910,Middle East and North Africa,,
1910,Latin America,2189.3704,23.404
1910,South and South East Asia,1144.2612,12.232
1910,Sub Saharan Africa,1687.8292,18.0426
1920,Western offshoots,9741.423,100.0
1920,Western Europe,4869.033,49.9828
1920,East Asia,1215.6156,12.4788
1920,Eastern Europe,1374.9872,14.1148
1920,Middle East and North Africa,,
1920,Latin America,2332.3687,23.9428
1920,South and South East Asia,1117.5267,11.4719
1920,Sub Saharan Africa,,
1930,Western offshoots,10297.123,100.0
1930,Western Europe,6389.672,62.053
1930,East Asia,1296.0483,12.5865
1930,Eastern Europe,2506.88,24.3454
1930,Middle East and North Africa,1600.0,15.5383
1930,Latin America,2687.6016,26.1005
1930,South and South East Asia,1308.0571,12.7031
1930,Sub Saharan Africa,,
1940,Western offshoots,11620.501,100.0
1940,Western Europe,7160.773,61.6219
1940,East Asia,1496.2766,12.8762
1940,Eastern Europe,3216.907,27.683
1940,Middle East and North Africa,2146.0,18.4674
1940,Latin America,2984.4153,25.6823
1940,South and South East Asia,1261.4373,10.8553
1940,Sub Saharan Africa,,
1950,Western offshoots,14773.206,100.0
1950,Western Europe,7239.914,49.0071
1950,East Asia,1109.4408,7.5098
1950,Eastern Europe,4133.084,27.9769
1950,Middle East and North Africa,2287.5552,15.4845
1950,Latin America,3678.346,24.8988
1950,South and South East Asia,1069.7146,7.2409
1950,Sub Saharan Africa,1326.6232,8.9799
1960,Western offshoots,17471.514,100.0
1960,Western Europe,10928.713,62.5516
1960,East Asia,1725.5217,9.8762
1960,Eastern Europe,5865.5776,33.5722
1960,Middle East and North Africa,3102.628,17.7582
1960,Latin America,4698.2524,26.8909
1960,South and South East Asia,1294.9343,7.4117
1960,Sub Saharan Africa,1578.2007,9.033
1970,Western offshoots,23209.65,100.0
1970,Western Europe,16096.743,69.3537
1970,East Asia,3030.772,13.0582
1970,Eastern Europe,8330.067,35.8905
1970,Middle East and North Africa,4790.016,20.638
1970,Latin America,6193.1772,26.6836
1970,South and South East Asia,1545.8779,6.6605
1970,Sub Saharan Africa,1968.3627,8.4808
1980,Western offshoots,28786.756,100.0
1980,Western Europe,20870.26,72.4995
1980,East Asia,4191.3184,14.5599
1980,Eastern Europe,9783.951,33.9877
1980,Middle East and North Africa,6731.1772,23.3829
1980,Latin America,8611.507,29.9148
1980,South and South East Asia,1897.4258,6.5913
1980,Sub Saharan Africa,2036.6299,7.0749
1990,Western offshoots,35619.383,100.0
1990,Western Europe,25367.219,71.2175
1990,East Asia,6089.8413,17.097
1990,Eastern Europe,10091.273,28.3308
1990,Middle East and North Africa,6431.515,18.0562
1990,Latin America,8054.83,22.6136
1990,South and South East Asia,2573.6833,7.2255
1990,Sub Saharan Africa,1812.6813,5.089
2000,Western offshoots,44321.316,100.0
2000,Western Europe,32593.166,73.5384
2000,East Asia,8152.877,18.3949
2000,Eastern Europe,8833.693,19.931
2000,Middle East and North Africa,9658.656,21.7923
2000,Latin America,10132.75,22.862
2000,South and South East Asia,3427.3994,7.7331
2000,Sub Saharan Africa,2009.1904,4.5332
2010,Western offshoots,48083.18,100.0
2010,Western Europe,37420.33,77.8242
2010,East Asia,12862.345,26.7502
2010,Eastern Europe,16320.271,33.9417
2010,Middle East and North Africa,16565.371,34.4515
2010,Latin America,13356.442,27.7778
2010,South and South East Asia,5364.828,11.1574
2010,Sub Saharan Africa,3204.6519,6.6648
2015,Western offshoots,51453.055,100.0
2015,Western Europe,38740.285,75.2925
2015,East Asia,16298.285,31.676
2015,Eastern Europe,18062.734,35.1053
2015,Middle East and North Africa,18401.537,35.7637
2015,Latin America,14328.678,27.8481
2015,South and South East Asia,6704.329,13.03
2015,Sub Saharan Africa,3523.8147,6.8486
2016,Western offshoots,51890.56,100.0
2016,Western Europe,39299.83,75.736
2016,East Asia,17048.79,32.8553
2016,Eastern Europe,18301.775,35.27
2016,Middle East and North Africa,18831.977,36.2917
2016,Latin America,14074.377,27.1232
2016,South and South East Asia,7084.0864,13.652
2016,Sub Saharan Africa,3477.2732,6.7012
2017,Western offshoots,52692.227,100.0
2017,Western Europe,40116.637,76.1339
2017,East Asia,17909.393,33.9887
2017,Eastern Europe,18917.457,35.9018
2017,Middle East and North Africa,19067.09,36.1858
2017,Latin America,14102.67,26.7642
2017,South and South East Asia,7407.7363,14.0585
2017,Sub Saharan Africa,3474.0273,6.5931
2018,Western offshoots,53866.645,100.0
2018,Western Europe,40640.984,75.4474
2018,East Asia,18785.072,34.8733
2018,Eastern Europe,19560.426,36.3127
2018,Middle East and North Africa,19221.93,35.6843
2018,Latin America,14103.097,26.1815
2018,South and South East Asia,7778.0244,14.4394
2018,Sub Saharan Africa,3480.8083,6.4619
2019,Western offshoots,54730.81,100.0
2019,Western Europe,41090.758,75.0779
2019,East Asia,19580.744,35.7765
2019,Eastern Europe,20051.041,36.6357
2019,Middle East and North Africa,19088.29,34.8767
2019,Latin America,13957.887,25.5028
2019,South and South East Asia,8027.9653,14.6681
2019,Sub Saharan Africa,3488.1553,6.3733
2020,Western offshoots,52617.65,100.0
2020,Western Europe,38162.535,72.528
2020,East Asia,19749.514,37.534
2020,Eastern Europe,19578.574,37.2091
2020,Middle East and North Africa,18227.408,34.6412
2020,Latin America,12865.496,24.4509
2020,South and South East Asia,7590.1543,14.4251
2020,Sub Saharan Africa,3335.987,6.3401
2021,Western offshoots,55576.02,100.0
2021,Western Europe,40164.14,72.2688
2021,East Asia,21157.305,38.0691
2021,Eastern Europe,20696.99,37.2409
2021,Middle East and North Africa,19162.693,34.4801
2021,Latin America,13610.789,24.4904
2021,South and South East Asia,7983.717,14.3654
2021,Sub Saharan Africa,3398.5784,6.1152
2022,Western offshoots,56567.887,100.0
2022,Western Europe,41323.023,73.0503
2022,East Asia,21728.52,38.4114
2022,Eastern Europe,20656.266,36.5159
2022,Middle East and North Africa,19874.799,35.1344
2022,Latin America,14028.038,24.7986
2022,South and South East Asia,8377.074,14.8089
2022,Sub Saharan Africa,3436.5957,6.0752
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
REG = {"Western Europe": ("Western Europe", SKY), "East Asia": ("East Asia", RED), "Eastern Europe": ("Eastern Europe", "#9DBCE3"),
       "Middle East and North Africa": ("Middle East & N. Africa", "#E9998A"), "Latin America": ("Latin America", "#8C6A1C"),
       "South and South East Asia": ("South & Southeast Asia", GOLD), "Sub Saharan Africa": ("Sub-Saharan Africa", "#4A4A4A")}
PLACE = {"East Asia": 41.2, "Eastern Europe": 36.3, "Middle East and North Africa": 31.4}   # labels moved apart
S = {k: sorted((int(r["year"]), float(r["pct_of_western_offshoots"])) for r in ROWS if r["region"] == k and r["pct_of_western_offshoots"]) for k in REG}
assert [k for k in S if S[k][-1][1] > 40] == ["Western Europe"], "the only region above 40 percent in 2022"

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    ax.fill_between([1820, 2022], 0, 40, color=BAND, lw=0, zorder=0)
    ax.plot([1820, 2022], [40, 40], color=INK, lw=2.6, dashes=(1, 1.6), zorder=1)
    ax.plot([1820, 2022], [100, 100], color=NAVY, lw=5.5, zorder=3); T(ax, 2026, 100, "Western offshoots", NAVY, ha="left")
    for k, (lab, c) in REG.items():
        x, y = zip(*S[k]); ax.plot(x, y, color=c, lw=5, solid_capstyle="round", solid_joinstyle="round", zorder=3)
        T(ax, 2026, PLACE.get(k, y[-1]), lab, c, ha="left", linespacing=0.95)
    ax.set_xlim(1820, 2022); ax.set_ylim(0, 104); ax.set_xticks([1820, 1850, 1900, 1950, 2000]); ax.set_yticks(range(0, 101, 20))

compose(plot, "90% of the global population live in regions below 40% of frontier per capita income",
        "GDP per capita, percent of the Western offshoots, 1820 to 2022",
        "Source: Bolt and van Zanden, Maddison Project Database 2023.\n"
        "Note: The Western offshoots are the United States, Canada, Australia and New Zealand. The 90 percent refers to 2022: Western Europe and the "
        "offshoots together hold about a tenth of the world's people.\n"
        "Read more: movingfrontiers.substack.com/reframing-development",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
