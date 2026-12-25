# Figure 6: Sri Lanka's GNI per capita extrapolated to 2050 on the median growth of two successive decades
#
# Nothing is read from disk or the network. Sources and method are in the comment lines of the data below.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 1910, 150, 200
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
NAME = "260906-fig-6-path-to-high"
def T(ax, x, y, s, color=LABEL, size=S_VALUE, ha="center", va="center", bold=True, **k):
    """Label inside the plot, in the house label font."""
    return ax.text(x, y, s, color=color, fontfamily=CALIBRI, fontweight="bold" if bold else "normal", fontsize=size,
                   ha=ha, va=va, **k)

def save_csv(text):
    """Write the embedded data next to the figure."""
    with open(os.path.join(HERE, NAME + ".csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

import matplotlib.patheffects as pe
CSV = """\
# chart,"Sri Lanka: GNI per capita extrapolated to 2050 on the median growth of two successive decades (current US$, Atlas)"
# source,"World Bank OGHIST and World Development Indicators, July 2026 release: income classifications, official operational thresholds, and GNI per capita (Atlas method, current US$)."
# vintage,"Frozen 1 July 2026. Values are embedded in the build script, not fetched; do not refresh against a live API."
# method,"History (1990-2025) is the published GNI per capita series and is identical in both panels. From 2026 each panel compounds the 2025 actual at a single constant rate, the median of Sri Lanka annual growth in GNI per capita over the decade named in the panel: 0.0282 (2.8 percent) for Last decade, 2016 to 2025 and 0.1323 (13.2 percent) for Previous decade, 2006 to 2015. Thresholds through 2025 are the official operational values as published; beyond 2025 they rise at 0.01244 (1.244 percent) a year, the median annual increase of the past decade."
# note,"This is not a forecast. Neither path makes any allowance for policy, demography, technology or shocks. The classification column is the group as published in OGHIST, which the World Bank assigns on the GNI estimate available at the time; later revisions can move the plotted line across a threshold without changing the classification, as they do in 2016, 2017 and 2019. Sri Lanka held upper-middle income for a single year, 2018, fell back to lower-middle in 2019, and regained upper-middle in 2025."
# crossing,"Last decade, 2016 to 2025 does not reach the high-income threshold by 2050 (extending the same rate puts it at 2098). Previous decade, 2006 to 2015 crosses in 2036."
# units,"GNI per capita and thresholds in current US$; classification in OGHIST codes L, LM, UM, H."

year,period,gni_per_capita_usd,oghist_class,is_transition_year,threshold_basis,threshold_low_to_lm_usd,threshold_lm_to_um_usd,threshold_um_to_high_usd,path_last_decade_2016_2025_usd,path_previous_decade_2006_2015_usd
1990,actual,490.0,L,no,official,610.0,2465.0,7620.0,490.00,490.00
1991,actual,530.0,L,no,official,635.0,2555.0,7910.0,530.00,530.00
1992,actual,580.0,L,no,official,675.0,2695.0,8355.0,580.00,580.00
1993,actual,630.0,L,no,official,695.0,2785.0,8625.0,630.00,630.00
1994,actual,670.0,L,no,official,725.0,2895.0,8955.0,670.00,670.00
1995,actual,720.0,L,no,official,765.0,3035.0,9385.0,720.00,720.00
1996,actual,760.0,L,no,official,785.0,3115.0,9645.0,760.00,760.00
1997,actual,810.0,LM,yes,official,785.0,3125.0,9655.0,810.00,810.00
1998,actual,810.0,LM,no,official,760.0,3030.0,9360.0,810.00,810.00
1999,actual,830.0,LM,no,official,755.0,2995.0,9265.0,830.00,830.00
2000,actual,860.0,LM,no,official,755.0,2995.0,9265.0,860.00,860.00
2001,actual,810.0,LM,no,official,745.0,2975.0,9205.0,810.00,810.00
2002,actual,820.0,LM,no,official,735.0,2935.0,9075.0,820.00,820.00
2003,actual,910.0,LM,no,official,765.0,3035.0,9385.0,910.00,910.00
2004,actual,1030.0,LM,no,official,825.0,3255.0,10065.0,1030.00,1030.00
2005,actual,1170.0,LM,no,official,875.0,3465.0,10725.0,1170.00,1170.00
2006,actual,1320.0,LM,no,official,905.0,3595.0,11115.0,1320.00,1320.00
2007,actual,1500.0,LM,no,official,935.0,3705.0,11455.0,1500.00,1500.00
2008,actual,1740.0,LM,no,official,975.0,3855.0,11905.0,1740.00,1740.00
2009,actual,1950.0,LM,no,official,995.0,3945.0,12195.0,1950.00,1950.00
2010,actual,2360.0,LM,no,official,1005.0,3975.0,12275.0,2360.00,2360.00
2011,actual,2830.0,LM,no,official,1025.0,4035.0,12475.0,2830.00,2830.00
2012,actual,3340.0,LM,no,official,1035.0,4085.0,12615.0,3340.00,3340.00
2013,actual,3630.0,LM,no,official,1045.0,4125.0,12745.0,3630.00,3630.00
2014,actual,3810.0,LM,no,official,1045.0,4125.0,12735.0,3810.00,3810.00
2015,actual,3920.0,LM,no,official,1025.0,4035.0,12475.0,3920.00,3920.00
2016,actual,4020.0,LM,no,official,1005.0,3955.0,12235.0,4020.00,4020.00
2017,actual,4220.0,LM,no,official,995.0,3895.0,12055.0,4220.00,4220.00
2018,actual,4350.0,UM,yes,official,1025.0,3995.0,12375.0,4350.00,4350.00
2019,actual,4220.0,LM,yes,official,1035.0,4045.0,12535.0,4220.00,4220.00
2020,actual,3880.0,LM,no,official,1045.0,4095.0,12695.0,3880.00,3880.00
2021,actual,4010.0,LM,no,official,1085.0,4255.0,13205.0,4010.00,4010.00
2022,actual,3620.0,LM,no,official,1135.0,4465.0,13845.0,3620.00,3620.00
2023,actual,3550.0,LM,no,official,1145.0,4515.0,14005.0,3550.00,3550.00
2024,actual,3870.0,LM,no,official,1135.0,4495.0,13935.0,3870.00,3870.00
2025,actual,4670.0,UM,yes,official,1175.0,4635.0,14375.0,4670.00,4670.00
2026,extrapolated,,,no,projected,1189.6,4692.7,14553.8,4801.50,5287.77
2027,extrapolated,,,no,projected,1204.4,4751.0,14734.9,4936.70,5987.26
2028,extrapolated,,,no,projected,1219.4,4810.1,14918.2,5075.71,6779.28
2029,extrapolated,,,no,projected,1234.6,4870.0,15103.8,5218.63,7676.07
2030,extrapolated,,,no,projected,1249.9,4930.6,15291.6,5365.57,8691.49
2031,extrapolated,,,no,projected,1265.5,4991.9,15481.9,5516.66,9841.24
2032,extrapolated,,,no,projected,1281.2,5054.0,15674.5,5671.99,11143.09
2033,extrapolated,,,no,projected,1297.2,5116.9,15869.5,5831.71,12617.14
2034,extrapolated,,,no,projected,1313.3,5180.5,16066.9,5995.91,14286.19
2035,extrapolated,,,no,projected,1329.6,5245.0,16266.8,6164.75,16176.03
2036,extrapolated,,,no,projected,1346.2,5310.2,16469.1,6338.33,18315.87
2037,extrapolated,,,no,projected,1362.9,5376.3,16674.0,6516.81,20738.77
2038,extrapolated,,,no,projected,1379.9,5443.2,16881.4,6700.31,23482.19
2039,extrapolated,,,no,projected,1397.0,5510.9,17091.4,6888.97,26588.52
2040,extrapolated,,,no,projected,1414.4,5579.4,17304.0,7082.95,30105.76
2041,extrapolated,,,no,projected,1432.0,5648.8,17519.3,7282.40,34088.29
2042,extrapolated,,,no,projected,1449.8,5719.1,17737.2,7487.45,38597.63
2043,extrapolated,,,no,projected,1467.9,5790.2,17957.9,7698.28,43703.50
2044,extrapolated,,,no,projected,1486.1,5862.3,18181.3,7915.05,49484.79
2045,extrapolated,,,no,projected,1504.6,5935.2,18407.5,8137.92,56030.85
2046,extrapolated,,,no,projected,1523.3,6009.0,18636.4,8367.07,63442.86
2047,extrapolated,,,no,projected,1542.3,6083.8,18868.3,8602.67,71835.36
2048,extrapolated,,,no,projected,1561.5,6159.5,19103.0,8844.90,81338.05
2049,extrapolated,,,no,projected,1580.9,6236.1,19340.6,9093.96,92097.81
2050,extrapolated,,,no,projected,1600.6,6313.7,19581.2,9350.03,104280.91
"""
ROWS = list(csv.DictReader(l for l in CSV.splitlines() if l and not l.startswith("#"))); X = [int(r["year"]) for r in ROWS]
TH = [[float(r[c]) for r in ROWS] for c in ("threshold_low_to_lm_usd", "threshold_lm_to_um_usd", "threshold_um_to_high_usd")]
PANELS = [("path_last_decade_2016_2025_usd", "As in 2016 to 2025", "2.8 percent a year"), ("path_previous_decade_2006_2015_usd", "As in 2006 to 2015", "13.2 percent a year")]
YLO, YHI = 400, 120000

def plot(fig):
    axes = fig.subplots(1, 2, gridspec_kw=dict(left=0, right=1, bottom=0, top=1, wspace=0.06))
    for k, (ax, (c, head, rate)) in enumerate(zip(axes, PANELS)):
        style_axes(ax, yticks=True); ax.set_yscale("log"); v = {x: float(r[c]) for x, r in zip(X, ROWS)}
        edges = [[YLO] * len(X)] + TH + [[YHI] * len(X)]
        for col, lo, hi in zip((RED, ORANGE, GREEN, NAVY), edges, edges[1:]): ax.fill_between(X, lo, hi, color=col, lw=0, zorder=0)
        for e in TH: ax.plot(X, e, color="white", lw=2, alpha=0.85, dashes=(4, 2), zorder=2)
        ax.plot([2025.5] * 2, [YLO, YHI], color="white", lw=2.6, dashes=(1, 1.6), zorder=2)
        halo = [pe.Stroke(linewidth=9, foreground=INK), pe.Normal()]; a, p = [x for x in X if x <= 2025], [x for x in X if x >= 2025]
        ax.plot(a, [v[x] for x in a], color="white", lw=5, solid_capstyle="round", path_effects=halo, zorder=5)
        ax.plot(p, [v[x] for x in p], color="white", lw=5, dashes=(3, 1.6), dash_capstyle="butt", path_effects=halo, zorder=5)
        def tag(x, y, s, ha="center"):
            T(ax, x, y, s, INK, 42 * PX, ha, zorder=8, linespacing=1.0, bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor="none"))
        marks = [1997, 2018, 2019, 2025]; tag(1999.5, 560, "1997", "left"); tag(2015.5, 8000, "2018", "right"); tag(2019.5, 2350, "2019"); tag(2027.6, 3000, "2025", "left")
        if k:
            hit = next(x for x in X if v[x] >= TH[2][X.index(x)]); assert hit == 2036; marks.append(hit); tag(hit - 1.8, 24500, str(hit), "right")
        else:
            assert v[2050] < TH[2][-1]; tag(1992, 60000, "High income\nnot until 2098", "left")
        for x in marks: ax.plot(x, v[x], "o", mfc="white", mec=INK, mew=3.5, ms=13, zorder=7)
        ax.set_xlim(1990, 2050); ax.set_ylim(YLO, YHI); ax.set_xticks([2000, 2020, 2040]); t = [500, 1000, 2000, 5000, 10000, 20000, 50000, 100000]
        ax.set_yticks(t); ax.set_yticklabels([f"{q:,}" for q in t] if k == 0 else []); ax.minorticks_off(); ax.tick_params(axis="y", which="both", length=0)
        px = 1 / ax.get_window_extent().height
        ax.text(0, 1 + 72 * px, head, transform=ax.transAxes, color=INK, fontfamily=ARIAL, fontweight="bold", fontsize=46 * PX, ha="left", va="baseline")
        T(ax, 0, 1 + 20 * px, rate, LABEL, 44 * PX, "left", "baseline", bold=False, transform=ax.transAxes)
    for s, col, lo, hi in (("High", NAVY, TH[2][-1], YHI), ("Upper-\nmiddle", GREEN, TH[1][-1], TH[2][-1]), ("Lower-\nmiddle", "#B8860B", TH[0][-1], TH[1][-1]), ("Low", RED, YLO, TH[0][-1])):
        T(axes[1], 2051.5, (lo * hi) ** 0.5, s, col, ha="left", linespacing=1.0)

compose(plot, "Sri Lanka’s path to high income", "GNI per capita extrapolated on past growth, US dollars, log scale",
        "Source: World Bank OGHIST and WDI, July 2026 release.\n"
        "Note: Atlas method. Not a forecast. From 2026 each panel compounds the 2025 value at Sri Lanka's median growth rate of the decade named; thresholds rise 1.244 "
        "percent a year. Sri Lanka was upper-middle income in 2018, fell back in 2019 and regained the group in 2025.\n"
        "movingfrontiers.substack.com/sri-lankas-opportunity",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
