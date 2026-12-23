# Figure 2: Extreme poverty rate by economy, each bar as wide as the population
#
# World Bank Poverty and Inequality Platform, country estimates at the $3.00 line (2021 PPP), latest national survey of each economy: 171
# economies with 7.7 billion people. Survey years run from 1992 to 2025, with a median of 2021.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2300, 150, 200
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
NAME = "261009-fig-2-by-economy"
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
country,code,survey_year,headcount_pct,population
"Congo, Dem. Rep.",COD,2020,85.32,95989998
Mozambique,MOZ,2022,81.36,32734559
South Sudan,SSD,2016,76.5,10544628
Malawi,MWI,2019,75.44,19183274
Burundi,BDI,2020,74.2,12669302
Zambia,ZMB,2022,71.66,20152938
Central African Republic,CAF,2021,71.62,5112100
Madagascar,MDG,2021,69.17,30250716
Niger,NER,2021,60.49,24907056
Uganda,UGA,2023,54.36,48887544
Papua New Guinea,PNG,2009,52.21,7558584
Tanzania,TZA,2018,51.35,57294404
Zimbabwe,ZWE,2019,49.22,15271368
Kenya,KEN,2022,45.48,54980444
Eswatini,SWZ,2016,44.53,1150983
Timor-Leste,TLS,2014,44.03,1189103
Burkina Faso,BFA,2021,42.06,22339485
Lesotho,LSO,2017,41.86,2160819
Nigeria,NGA,2022,41.82,226510650
Sierra Leone,SLE,2018,41.49,7554563
Haiti,HTI,2012,40.41,10069771
Solomon Islands,SLB,2012,40.3,590463
Guinea-Bissau,GNB,2021,39.86,2093857
Chad,TCD,2022,39.48,18455316
Angola,AGO,2018,39.29,31480496
"Congo, Rep.",COG,2011,39.22,4697310
Ghana,GHA,2016,39.03,29845451
Ethiopia,ETH,2021,38.64,122138588
Rwanda,RWA,2023,38.55,14187084
Mali,MLI,2021,36.1,22778515
Turkmenistan,TKM,1998,35.08,4410507
Togo,TGO,2021,34.66,9011535
Liberia,LBR,2016,33.56,4755608
"Yemen, Rep.",YEM,2014,33.3,30226309
Benin,BEN,2021,27.22,13672980
Cameroon,CMR,2021,26.69,27396156
"Micronesia, Fed. Sts.",FSM,2013,26.15,108121
Djibouti,DJI,2017,25.36,1054841
Pakistan,PAK,2024,22.96,253639397
Namibia,NAM,2015,22.86,2391826
"Gambia, The",GMB,2020,22.0,2520555
Botswana,BWA,2015,21.37,2230050
Côte d'Ivoire,CIV,2021,20.83,30206185
Vanuatu,VUT,2019,19.5,293428
Syrian Arab Republic,SYR,2022,17.96,22462173
Senegal,SEN,2021,17.89,17526334
South Africa,ZAF,2022,17.44,63087287
Honduras,HND,2024,15.72,10825703
Cabo Verde,CPV,2015,14.6,512394
Guyana,GUY,1998,13.01,763586
São Tomé and Príncipe,STP,2017,13.01,206970
Guinea,GIN,2018,11.65,12869560
Philippines,PHL,2023,11.53,114891199
Myanmar,MMR,2017,10.27,51894938
Mauritania,MRT,2019,10.22,4547161
Sudan,SDN,2014,10.1,38823318
Kosovo,XKX,2022,9.98,1768096
Nauru,NRU,2012,9.72,10439
"Venezuela, RB",VEN,2006,9.71,27224686
Guatemala,GTM,2023,9.66,18124838
Tuvalu,TUV,2010,8.99,10614
Equatorial Guinea,GNQ,2022,8.79,1830387
Colombia,COL,2024,8.5,52886363
Lao PDR,LAO,2024,7.13,7769819
Nicaragua,NIC,2014,6.57,6066492
Tajikistan,TJK,2024,6.13,10590927
Bangladesh,BGD,2022,5.91,169384897
Lebanon,LBN,2022,5.78,5767692
Peru,PER,2024,5.14,34217848
Comoros,COM,2024,5.07,866628
Fiji,FJI,2019,4.65,914908
El Salvador,SLV,2023,4.64,6309624
Samoa,WSM,2013,4.46,198710
Georgia,GEO,2024,4.23,3699557
North Macedonia,MKD,2019,3.94,1876262
Gabon,GAB,2017,3.81,2156900
Indonesia,IDN,2025,3.69,285721236
Morocco,MAR,2013,3.68,33996175
Ecuador,ECU,2025,3.42,18289896
Trinidad and Tobago,TTO,1992,3.24,1271674
Panama,PAN,2024,3.13,4515577
Brazil,BRA,2024,3.01,211998573
Sri Lanka,LKA,2019,2.71,21803000
India,IND,2023,2.57,1445531989
Montenegro,MNE,2021,2.49,625053
"Iran, Islamic Rep.",IRN,2023,2.49,90829284
Nepal,NPL,2022,2.44,29705025
Uzbekistan,UZB,2025,2.3,37053428
Kyrgyz Republic,KGZ,2024,2.19,7221868
Suriname,SUR,2022,2.18,623164
Paraguay,PRY,2024,2.11,6929153
Marshall Islands,MHL,2019,2.1,43356
West Bank and Gaza,PSE,2023,2.07,5165775
Bolivia,BOL,2024,2.05,12413315
Barbados,BRB,2016,1.68,279598
Mexico,MEX,2024,1.65,130861007
Viet Nam,VNM,2022,1.6,99680655
Jamaica,JAM,2021,1.39,2837682
"Egypt, Arab Rep.",EGY,2021,1.37,112236164
Japan,JPN,2020,1.2,126261000
United States,USA,2024,1.1,340110988
Lithuania,LTU,2023,1.1,2871585
Serbia,SRB,2023,1.09,6623183
Belize,BLZ,2018,1.04,381346
Bulgaria,BGR,2023,1.01,6446596
Kiribati,KIR,2023,0.93,133364
Italy,ITA,2023,0.93,58984216
Hungary,HUN,2017,0.92,9726756
Australia,AUS,2020,0.9,25649248
Sweden,SWE,2023,0.84,10536632
Spain,ESP,2023,0.81,48352528
Armenia,ARM,2024,0.78,3033500
Dominican Republic,DOM,2024,0.78,11427557
Grenada,GRD,2018,0.77,115795
Costa Rica,CRI,2025,0.75,5152950
Romania,ROU,2023,0.7,19061062
Germany,DEU,2022,0.7,83177813
Seychelles,SYC,2018,0.67,96831
Tunisia,TUN,2021,0.65,12064885
Greece,GRC,2023,0.59,10407351
Iraq,IRQ,2023,0.55,45074049
Mauritius,MUS,2017,0.54,1264887
Austria,AUT,2023,0.53,9131761
Slovak Republic,SVK,2023,0.45,5426740
Latvia,LVA,2023,0.44,1883710
Mongolia,MNG,2022,0.44,3433748
Portugal,PRT,2023,0.41,10578174
Tonga,TON,2021,0.41,105490
Israel,ISR,2022,0.4,9557500
United Kingdom,GBR,2021,0.4,66984000
Chile,CHL,2024,0.4,19764771
Malta,MLT,2023,0.39,552747
Denmark,DNK,2023,0.36,5946952
Albania,ALB,2020,0.34,2528480
Estonia,EST,2023,0.32,1370286
Canada,CAN,2022,0.3,38935934
Bosnia and Herzegovina,BIH,2021,0.27,3244907
Croatia,HRV,2023,0.26,3859686
Poland,POL,2023,0.24,36687353
Norway,NOR,2023,0.2,5519601
Finland,FIN,2023,0.2,5583911
Türkiye,TUR,2023,0.18,85325965
Uruguay,URY,2024,0.17,3386588
Jordan,JOR,2010,0.1,7341054
"Taiwan, China",TWN,2021,0.1,23487509
"Korea, Rep.",KOR,2021,0.1,51769539
Netherlands,NLD,2021,0.1,17533044
Russian Federation,RUS,2023,0.09,143826130
Belgium,BEL,2023,0.09,11779946
Luxembourg,LUX,2023,0.09,666430
St. Lucia,LCA,2015,0.08,175482
Ireland,IRL,2023,0.08,5311538
Iceland,ISL,2019,0.08,360563
France,FRA,2023,0.07,68372286
Switzerland,CHE,2023,0.07,8888822
Kazakhstan,KAZ,2021,0.04,19743603
Ukraine,UKR,2020,0.03,44680014
Thailand,THA,2024,0.01,71668011
Cyprus,CYP,2023,0.01,1344976
Malaysia,MYS,2021,0.01,34472422
Bhutan,BTN,2022,0.01,780914
Azerbaijan,AZE,2005,0.0,8391850
Algeria,DZA,2011,0.0,37029650
United Arab Emirates,ARE,2018,0.0,9346701
Qatar,QAT,2017,0.0,2563277
Maldives,MDV,2019,0.0,496363
Belarus,BLR,2020,0.0,9379952
China,CHN,2022,0.0,1412175000
Slovenia,SVN,2023,0.0,2120461
Czechia,CZE,2023,0.0,10864042
Moldova,MDA,2024,0.0,2402306
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
CLASS = [(50, "50 or more (12 economies)", RED), (25, "25 to 50 (26)", GOLD), (10, "10 to 25 (18)", SKY), (0, "Under 10 (115)", NAVY)]
#          name in the data: label, offset of the label in billions of people and points
MARK = {"COD": ("DR Congo 85%", 0.35, 6), "NGA": ("Nigeria 42%", 0.45, 11), "ETH": ("Ethiopia 39%", 0.75, 7), "PAK": ("Pakistan 23%", 0.55, 9), "IND": ("India 3%", 0.3, 12), "CHN": ("China 0%", 0.0, 12)}

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True); left = 0.0
    for r in sorted(ROWS, key=lambda r: -float(r["headcount_pct"])):
        p, w = float(r["headcount_pct"]), float(r["population"]) / 1e9; c = next(k for lo, _, k in CLASS if p >= lo)
        ax.bar(left, p, w, align="edge", color=c, edgecolor="white", lw=0.35 if w > 0.004 else 0, zorder=3)
        if r["code"] in MARK:
            s, dx, dy = MARK[r["code"]]; x = left + w / 2; ax.plot([x, x + dx], [p + 0.6, p + dy], color=INK, lw=1.8, zorder=4); T(ax, x + dx, p + dy + 0.8, s, INK, S_VALUE, "left" if dx > 0.3 else "center", "bottom")
        left += w
    ax.set_xlim(0, left); ax.set_ylim(0, 100); ax.set_yticks(range(0, 101, 25)); ax.set_xticks(range(0, 8)); ax.set_xlabel("Billions of people, from the highest to the lowest poverty rate", fontfamily=ARIAL, fontweight="bold", fontsize=46 * PX, color=INK, labelpad=16)
    key(ax, [(l, c, "s") for _, l, c in CLASS], y=1.03, step=36)

compose(plot, "In 12 economies most people live on less than $3.00 a day; in 56, at least one in ten does", "Percent of the population living on less than $3.00 a day, latest survey",
        "Source: World Bank, Poverty and Inequality Platform, March 2026 release.\n"
        "Note: 171 economies with 7.7 billion people. Surveys run from 1992 to 2025 (median 2021), so the area of the bars, about 730 million people, is below the current World Bank count.\n"
        "Read more: movingfrontiers.substack.com",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
