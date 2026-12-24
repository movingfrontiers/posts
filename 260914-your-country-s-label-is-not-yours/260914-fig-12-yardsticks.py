# Figure 12: Label fit under three definitions of the standards, 1990 to 2026
#
# World Bank PIP 1000-bin lined-up distributions (March 2026 vintage, 2021 PPP) and World Bank income classifications (OGHIST, July 2026).
# Standards are separated by the typicality lines of $3.80, $9.21 and $26.86 per person per day, where the welfare curve of one income
# group's population stops being the highest and the next takes over.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2050, 150, 200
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
NAME = "260914-fig-12-yardsticks"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def spread(vals, gap):
    """Move label positions apart until neighbours are at least `gap` apart, keeping their order (high to low)."""
    p = list(vals)
    for _ in range(600):
        moved = False
        for i in range(len(p) - 1):
            d = gap - (p[i] - p[i + 1])
            if d > 1e-9:
                p[i] += d / 2; p[i + 1] -= d / 2; moved = True
        if not moved:
            break
    return p

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

CSV = """\
year,year_lines,fixed_2025_lines,pooled_lines,b1_year,b2_year,b3_year
1990,0.7292430088796976,0.6946943150419586,0.6969335722505057,4.156702647524045,10.472256581102599,19.17929542019457
1991,0.708236559913722,0.6828315295840846,0.6828830846404165,4.140155010454114,10.632408049724726,20.902126947869366
1992,0.717540078708393,0.6697657538609906,0.6667005957836108,4.371567613071468,12.880640617935605,20.26128701127164
1993,0.6833406294234854,0.6399735676515174,0.6365946427178013,4.554665472652082,10.015434261056235,20.05344199628287
1994,0.6843074444094492,0.6363609136184802,0.6323923007617682,4.57202564871778,10.41835429022195,20.707646472022688
1995,0.6853468679020399,0.6303755840443351,0.6268656135091859,4.63715275821689,10.263335540229557,19.446910233644765
1996,0.6804128767532295,0.6225031926388699,0.6197141676629769,4.680486297286367,10.097095965528734,19.069931067549774
1997,0.49543303012169526,0.5172619587106795,0.5129924740506866,5.181061706356156,5.739790462295276,19.973497942584494
1998,0.698749065717861,0.6484137850023158,0.6452756631754323,4.533898186466527,10.825390818368724,22.1726683522012
1999,0.5532457502314291,0.5541957776208624,0.545745487151163,4.867522406231945,6.997417315259831,22.058693604268694
2000,0.5588883266475945,0.5593171422275759,0.5514345553403777,4.776625320890965,7.028310450817032,22.36527871688735
2001,0.5622277869231014,0.5648071813870096,0.5544511408673697,4.80276108093476,7.133395943493296,22.193175419239363
2002,0.5573027485425567,0.567645989174443,0.5517431300252077,4.867283190929771,7.31613349739288,23.180145577072242
2003,0.5405016571269442,0.5589524011735255,0.5402127376764412,4.778186309367484,7.642175980288378,24.050402070351456
2004,0.5493243388991991,0.5610034464449463,0.5462642729259883,4.786537821355434,7.490084383202097,23.324792258587774
2005,0.5517496625843723,0.5605047363469254,0.5445501517939054,4.846255403760764,7.7254821588099745,23.5555615198264
2006,0.5592657953024623,0.5561387096977338,0.5426759260879328,5.007595884604011,7.889573640073722,23.43683905039487
2007,0.48485787836310756,0.5070403818927873,0.48829542943844495,3.6853943952824135,7.290395297693229,24.37135213505856
2008,0.5187225239557915,0.4968119108188925,0.4781926545834347,3.1500392308747944,7.26015443301548,24.249691943920325
2009,0.5215280611697705,0.4976016444284932,0.4788556809191474,3.1500392308747944,7.197777579623555,23.70583159133592
2010,0.522928099732503,0.4782380140954583,0.4871344240811286,3.1500392308747944,6.5862705202347795,20.573447619564337
2011,0.5213350889685819,0.4877744055735762,0.4960949898294232,3.311545195869232,6.635047881222785,20.82049645934477
2012,0.5296927090183731,0.49561402651372066,0.5056022206087194,3.311545195869232,6.68700265745171,19.925133255423336
2013,0.5343304328585478,0.5104576083982574,0.5196754129746006,3.481331748760203,6.6840578910823565,20.697053491334827
2014,0.5808107232759513,0.5254985688717506,0.5318180149916607,2.9964100047397024,6.903876524456892,20.94272431268718
2015,0.6037264970717497,0.5487873308657037,0.5492976546487407,2.9291235239061924,7.3429200459063635,23.307277391994948
2016,0.6065455356113162,0.5609440168936146,0.5575460630381046,3.030358633991134,7.589325138337809,24.104886646547495
2017,0.608493316542859,0.5723440112205763,0.5674538296221382,3.116298085405318,7.841401128427371,24.310701804302244
2018,0.6139771366042615,0.5819428620215977,0.5741069698840003,3.1897464348847695,8.072141314308425,25.340652986310076
2019,0.5997005896752569,0.5735016824122101,0.5673576703141171,3.2660474333339913,8.156433523255105,25.258646696632113
2020,0.6195778535908406,0.5933167958460737,0.5806356310775915,3.2942549235718186,8.020303319869306,26.384960173957776
2021,0.6256084559294368,0.6032564368209804,0.5839515976097432,3.389957107799823,8.516998677404493,27.82361831516471
2022,0.6057933442252244,0.593906970079115,0.5779831702025706,3.542739743814924,8.704075544861356,26.825125447342312
2023,0.6137620638982163,0.6078579493111694,0.5940146367659817,3.6261946168414454,8.732493229818422,26.072273414038467
2024,0.6211855451595156,0.6130700544468701,0.5951153093634397,3.5903060638590234,9.016294892829128,26.656365538346893
2025,0.6104225980575815,0.6104225980575815,0.593658685887858,3.799770203099141,9.213203702450775,26.86097720486171
2026,0.5683095851551865,0.5427316943015416,0.5351832891573922,3.898407215567154,9.223064715509977,18.76009427237973
"""
ROWS = list(csv.DictReader(CSV.splitlines())); X = [int(r["year"]) for r in ROWS]
SER = [("year_lines", "Lines re-estimated\neach year", RED, 0.9), ("fixed_2025_lines", "2025 lines\nheld fixed", NAVY, 0.7), ("pooled_lines", "Lines from all\nyears pooled", GOLD, -1.4)]

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True); ax.fill_between([2025.5, 2026.5], 40, 76, color=BAND, lw=0, zorder=0); T(ax, 2026.4, 75.6, "Nowcast", LABEL, 40 * PX, "right", "top", bold=False)
    end = {}
    for c, lab, col, _ in SER:
        v = [100 * float(r[c]) for r in ROWS]; ax.plot(X, v, color=col, lw=5, solid_capstyle="round", zorder=3); ax.plot(X[-1], v[-1], "o", color=col, ms=12, zorder=4); end[c] = v[-1]
    o = sorted(SER, key=lambda s: -end[s[0]])
    for (c, lab, col, _), p in zip(o, spread([end[s[0]] for s in o], 5.6)): T(ax, 2027.1, p, lab, "#8A6612" if col == GOLD else col, ha="left", linespacing=1.0)
    ax.set_xlim(1989.6, 2026.5); ax.set_ylim(40, 76); ax.set_yticks(range(40, 76, 10)); ax.set_xticks(range(1990, 2026, 5))

compose(plot, "Label fitness varies under alternative definitions of the yardstick", "Percent of people whose label fits their living standard, 1990 to 2026",
        "Source: World Bank Poverty and Inequality Platform and income classifications.\n"
        "Note: Lines re-estimated each year follow whoever is in the group, so that series dips when China moves between low and lower-middle income in 1997 to 1999. The pooled lines are $3.78, $7.72 and $23.29 a day (2021 PPP).\n"
        "Read more: movingfrontiers.substack.com/world-bank-income-classification-living-standards",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
