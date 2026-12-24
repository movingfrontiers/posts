# Figure 4: Label fit, 1990 to 2025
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

W, H, M, DPI = 2160, 2360, 150, 200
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
NAME = "260914-fig-4-fit-trend"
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
year,status,poorer,matches,richer,population_classified_m
1990,actual,0.12245009878364105,0.6946943150419586,0.18285558617440034,4961.959335098043
1991,actual,0.12931857161276256,0.6828315295840846,0.1878498988031529,5339.472323508933
1992,actual,0.12274990029741192,0.6697657538609906,0.20748434584159745,5458.640821937472
1993,actual,0.15294808584478234,0.6399735676515174,0.20707834650370036,5546.1081516537815
1994,actual,0.14617345389972033,0.6363609136184802,0.21746563248179937,5634.272307006642
1995,actual,0.14782061825310971,0.6303755840443351,0.22180379770255515,5719.70552405715
1996,actual,0.15001126837828957,0.6225031926388699,0.22748553898284052,5805.649667199701
1997,actual,0.305292218625108,0.5172619587106795,0.17744582266421255,5891.319001397118
1998,actual,0.11270380214443909,0.6484137850023158,0.23888241285324507,5976.908505504951
1999,actual,0.2506603302534997,0.5541957776208624,0.19514389212563796,6061.468849347904
2000,actual,0.24147821172896367,0.5593171422275759,0.1992046460434605,6144.902628153563
2001,actual,0.2272598686580181,0.5648071813870096,0.2079329499549723,6228.595435967669
2002,actual,0.20850519798994818,0.567645989174443,0.22384881283560878,6310.739929113537
2003,actual,0.21831240745209557,0.5589524011735255,0.2227351913743789,6392.64062683098
2004,actual,0.21761368978486137,0.5610034464449463,0.22138286377019242,6475.343986114487
2005,actual,0.2047987640665343,0.5605047363469254,0.2346964995865403,6558.077457688749
2006,actual,0.20485084368296314,0.5561387096977338,0.23901044661930304,6649.879821853712
2007,actual,0.3015987600795156,0.5070403818927873,0.1913608580276971,6733.979478605092
2008,actual,0.3272470370089135,0.4968119108188925,0.17594105217219405,6821.376408686861
2009,actual,0.333721518138628,0.4976016444284932,0.16867683743287884,6907.091529161669
2010,actual,0.39658017522081856,0.4782380140954583,0.12518181068372308,6991.483140337281
2011,actual,0.37967202850699583,0.4877744055735762,0.132553565919428,7087.049512411468
2012,actual,0.37423435058932225,0.49561402651372066,0.130151622896957,7176.856429857202
2013,actual,0.35177224110111094,0.5104576083982574,0.13777015050063166,7265.817718782462
2014,actual,0.351501933200465,0.5254985688717506,0.12299949792778436,7353.991534411907
2015,actual,0.31299331289587284,0.5487873308657037,0.13821935623842335,7441.677489861846
2016,actual,0.2919607436325731,0.5609440168936146,0.14709523947381223,7528.879982909188
2017,actual,0.27434885588045,0.5723440112205763,0.15330713289897374,7614.52330835443
2018,actual,0.25767286467182576,0.5819428620215977,0.16038427330657654,7697.233736226335
2019,actual,0.2656486322224549,0.5735016824122101,0.16084968536533506,7778.008711746894
2020,actual,0.2443475716510768,0.5933167958460737,0.1623356325028495,7826.304308152758
2021,actual,0.2194682094776911,0.6032564368209804,0.17727535370132852,7892.276965932921
2022,actual,0.23182683332556356,0.593906970079115,0.17426619659532147,7961.332252239808
2023,actual,0.22889687188151236,0.6078579493111694,0.16324517880731818,8035.757017382421
2024,actual,0.22001314136573522,0.6130700544468701,0.16691680418739466,7981.343645453453
2025,actual,0.2186107775484793,0.6104225980575815,0.17096662439393923,8210.628606565297
2026,nowcast,0.32041210603688486,0.5427316943015416,0.13685619966157359,8280.15836740192
"""
ROWS = [r for r in csv.DictReader(CSV.splitlines()) if int(r["year"]) <= 2025]; X = [int(r["year"]) for r in ROWS]
SER = [("matches", "Label fits", NAVY, NAVY), ("poorer", "Poorer than the label", RED, RED), ("richer", "Richer than the label", GOLD, "#8A6612")]
EVENTS = [(1997, "China to LM", "right"), (1998, "China back to L", "center"), (1999, "China to LM", "left"), (2007, "India to LM", "left"), (2010, "China to UM", "left")]

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True); ends = {}
    for x, s, ha in EVENTS:
        ax.plot([x, x], [0, 100], color=INK, lw=1.6, dashes=(1, 2.2), zorder=1)
        T(ax, x + {"left": 0.18, "right": -0.18, "center": 0}[ha], 99.5, s, LABEL, 38 * PX, ha, "top", bold=False, rotation=90, zorder=2, bbox=dict(facecolor="white", edgecolor="none", pad=0.6) if ha == "center" else None)
    for c, lab, col, tc in SER:
        v = [100 * float(r[c]) for r in ROWS]; ax.plot(X, v, color=col, lw=5.5, solid_capstyle="round", zorder=3); ends[c] = v[-1]
        for y in (1990, 2010, 2025): ax.plot(y, v[X.index(y)], "o", color=col, ms=13, zorder=5, clip_on=False)
        a, b = v[0], v[X.index(2010)]; low = c == "poorer"
        T(ax, 1990.5, a + (-3.2 if low else 3.2), f"{a:.0f}%", tc, ha="left", va="top" if low else "bottom")
        T(ax, 2010.7, b + (-3 if c == "richer" else 3), f"{b:.0f}%", tc, ha="left", va="top" if c == "richer" else "bottom")
        T(ax, 2025.9, ends[c], f"{ends[c]:.0f}%", tc, ha="left")
    ax.set_xlim(1989.6, 2025.4); ax.set_ylim(0, 100); ax.set_yticks(range(0, 101, 20)); ax.set_xticks(range(1990, 2026, 5))
    key(ax, [(lab, col, "l") for _, lab, col, _ in SER], up=62)

compose(plot, "Label fit changes as populous nations are reclassified", "Percent of the world population, by fit of the income label, 1990 to 2025",
        "Source: World Bank Poverty and Inequality Platform and income classifications.\n"
        "Note: L, LM and UM are low, lower-middle and upper-middle income. Standards are held at the 2025 typicality lines; each year uses the income groups published for it. Economies not yet classified are left out (6 percent of people in 1990, none after 2011).\n"
        "Read more: movingfrontiers.substack.com/world-bank-income-classification-living-standards",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
