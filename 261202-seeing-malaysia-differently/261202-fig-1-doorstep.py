# 261202-fig-1-doorstep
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
NAME = "261202-fig-1-doorstep"
import matplotlib.patheffects as pe
# Runs from upper-middle to high income, economies of 10 million people or more.
# EMBED_THR_H: World Bank OGHIST, FY27 classification (July 2026), high-income threshold by data year.
# EMBED_GNI: World Bank WDI, GNI per capita, Atlas method, current US$ (update of 13 July 2026).
# EMBED_RUNS: start and end of each run under the episode rules of "Retire the Middle-Income Trap":
# a run starts when an economy enters upper-middle income from below and completes when it reaches
# high income; the new category must hold for two periods.
EMBED_RUNS = {'comp': [{'code': 'RUS', 'name': 'Russian Federation', 'start': 2004, 'end': 2012, 'status': 'completed'}, {'code': 'POL', 'name': 'Poland', 'start': 1996, 'end': 2009, 'status': 'completed'}, {'code': 'CHL', 'name': 'Chile', 'start': 1993, 'end': 2012, 'status': 'completed'}, {'code': 'ROU', 'name': 'Romania', 'start': 2005, 'end': 2021, 'status': 'completed'}, {'code': 'CZE', 'name': 'Czechia', 'start': 1994, 'end': 2006, 'status': 'completed'}], 'ongo': [{'code': 'CHN', 'name': 'China', 'start': 2010, 'end': 2025, 'status': 'incomplete', 'ratio': 98.99130434782609}, {'code': 'MEX', 'name': 'Mexico', 'start': 1990, 'end': 2025, 'status': 'incomplete', 'ratio': 95.51304347826087}, {'code': 'TUR', 'name': 'Türkiye', 'start': 1997, 'end': 2025, 'status': 'incomplete', 'ratio': 113.3913043478261}, {'code': 'ARG', 'name': 'Argentina', 'start': 1991, 'end': 2025, 'status': 'incomplete', 'ratio': 101.91304347826087}, {'code': 'MYS', 'name': 'Malaysia', 'start': 1992, 'end': 2025, 'status': 'incomplete', 'ratio': 86.12173913043478}, {'code': 'KAZ', 'name': 'Kazakhstan', 'start': 2006, 'end': 2025, 'status': 'incomplete', 'ratio': 95.58260869565217}]}

EMBED_GNI = {'RUS': {2004: 3410.0, 2005: 4450.0, 2006: 5810.0, 2007: 7560.0, 2008: 9580.0, 2009: 9230.0, 2010: 9980.0, 2011: 11060.0, 2012: 13470.0}, 'POL': {1996: 3880.0, 1997: 4270.0, 1998: 4390.0, 1999: 4460.0, 2000: 4690.0, 2001: 4720.0, 2002: 4890.0, 2003: 5510.0, 2004: 6290.0, 2005: 7340.0, 2006: 8450.0, 2007: 9940.0, 2008: 11980.0, 2009: 12520.0}, 'CHL': {1993: 3450.0, 1994: 3740.0, 1995: 4430.0, 1996: 5070.0, 1997: 5580.0, 1998: 5470.0, 1999: 5100.0, 2000: 5030.0, 2001: 4780.0, 2002: 4520.0, 2003: 4570.0, 2004: 5200.0, 2005: 6200.0, 2006: 7350.0, 2007: 8700.0, 2008: 9950.0, 2009: 9880.0, 2010: 10720.0, 2011: 11860.0, 2012: 14170.0}, 'ROU': {2005: 3880.0, 2006: 4900.0, 2007: 6510.0, 2008: 8800.0, 2009: 9220.0, 2010: 8770.0, 2011: 9080.0, 2012: 9260.0, 2013: 9390.0, 2014: 9760.0, 2015: 9610.0, 2016: 9460.0, 2017: 10030.0, 2018: 11490.0, 2019: 12660.0, 2020: 12720.0, 2021: 14180.0}, 'CZE': {1994: 4200.0, 1995: 5170.0, 1996: 6010.0, 1997: 6200.0, 1998: 6140.0, 1999: 6150.0, 2000: 6380.0, 2001: 6380.0, 2002: 6680.0, 2003: 8130.0, 2004: 10280.0, 2005: 12480.0, 2006: 13990.0}, 'CHN': {2010: 4410.0, 2011: 5130.0, 2012: 6010.0, 2013: 6860.0, 2014: 7600.0, 2015: 8040.0, 2016: 8360.0, 2017: 8830.0, 2018: 9720.0, 2019: 10510.0, 2020: 10740.0, 2021: 12220.0, 2022: 13170.0, 2023: 13750.0, 2024: 13660.0, 2025: 14230.0}, 'MEX': {1990: 2820.0, 1991: 3280.0, 1992: 3810.0, 1993: 4640.0, 1994: 5540.0, 1995: 5110.0, 1996: 4900.0, 1997: 4930.0, 1998: 5340.0, 1999: 5850.0, 2000: 6570.0, 2001: 7100.0, 2002: 7490.0, 2003: 7780.0, 2004: 8240.0, 2005: 8490.0, 2006: 9140.0, 2007: 9720.0, 2008: 10260.0, 2009: 9230.0, 2010: 9470.0, 2011: 9760.0, 2012: 10500.0, 2013: 10710.0, 2014: 10950.0, 2015: 10580.0, 2016: 9740.0, 2017: 9270.0, 2018: 9560.0, 2019: 9860.0, 2020: 8920.0, 2021: 9880.0, 2022: 10730.0, 2023: 11990.0, 2024: 12760.0, 2025: 13730.0}, 'TUR': {1997: 4250.0, 1998: 4150.0, 1999: 3930.0, 2000: 4180.0, 2001: 3480.0, 2002: 3500.0, 2003: 3860.0, 2004: 5170.0, 2005: 6710.0, 2006: 7780.0, 2007: 8930.0, 2008: 9830.0, 2009: 9610.0, 2010: 10460.0, 2011: 11260.0, 2012: 11950.0, 2013: 12640.0, 2014: 12670.0, 2015: 12080.0, 2016: 11350.0, 2017: 11140.0, 2018: 10760.0, 2019: 9970.0, 2020: 9330.0, 2021: 10230.0, 2022: 10870.0, 2023: 11980.0, 2024: 13430.0, 2025: 16300.0}, 'ARG': {1991: 3850.0, 1992: 6040.0, 1993: 7080.0, 1994: 7570.0, 1995: 7310.0, 1996: 7680.0, 1997: 8080.0, 1998: 7960.0, 1999: 7510.0, 2000: 7400.0, 2001: 6930.0, 2002: 4010.0, 2003: 3620.0, 2004: 3340.0, 2005: 4230.0, 2006: 5440.0, 2007: 6460.0, 2008: 7600.0, 2009: 7720.0, 2010: 9160.0, 2011: 10590.0, 2012: 11770.0, 2013: 12760.0, 2014: 12240.0, 2015: 12500.0, 2016: 12130.0, 2017: 13070.0, 2018: 12390.0, 2019: 11210.0, 2020: 9040.0, 2021: 10070.0, 2022: 11890.0, 2023: 12920.0, 2024: 13530.0, 2025: 14650.0}, 'MYS': {1992: 2900.0, 1993: 3260.0, 1994: 3630.0, 1995: 4080.0, 1996: 4540.0, 1997: 4660.0, 1998: 3670.0, 1999: 3420.0, 2000: 3490.0, 2001: 3570.0, 2002: 3810.0, 2003: 4170.0, 2004: 4720.0, 2005: 5240.0, 2006: 5790.0, 2007: 6560.0, 2008: 7420.0, 2009: 7500.0, 2010: 8130.0, 2011: 8890.0, 2012: 9980.0, 2013: 10590.0, 2014: 10840.0, 2015: 10350.0, 2016: 9800.0, 2017: 9560.0, 2018: 10200.0, 2019: 10750.0, 2020: 10110.0, 2021: 10520.0, 2022: 11620.0, 2023: 11700.0, 2024: 11650.0, 2025: 12380.0}, 'KAZ': {2006: 3670.0, 2007: 4740.0, 2008: 5870.0, 2009: 6580.0, 2010: 7210.0, 2011: 8030.0, 2012: 9640.0, 2013: 11490.0, 2014: 11720.0, 2015: 11040.0, 2016: 8500.0, 2017: 7780.0, 2018: 7800.0, 2019: 8500.0, 2020: 8380.0, 2021: 8540.0, 2022: 9400.0, 2023: 10710.0, 2024: 12100.0, 2025: 13740.0}}

EMBED_THR_H = {1987: 6000.0, 1988: 6000.0, 1989: 6000.0, 1990: 7620.0, 1991: 7910.0, 1992: 8355.0, 1993: 8625.0, 1994: 8955.0, 1995: 9385.0, 1996: 9645.0, 1997: 9655.0, 1998: 9360.0, 1999: 9265.0, 2000: 9265.0, 2001: 9205.0, 2002: 9075.0, 2003: 9385.0, 2004: 10065.0, 2005: 10725.0, 2006: 11115.0, 2007: 11455.0, 2008: 11905.0, 2009: 12195.0, 2010: 12275.0, 2011: 12475.0, 2012: 12615.0, 2013: 12745.0, 2014: 12735.0, 2015: 12475.0, 2016: 12235.0, 2017: 12055.0, 2018: 12375.0, 2019: 12535.0, 2020: 12695.0, 2021: 13205.0, 2022: 13845.0, 2023: 14005.0, 2024: 13935.0, 2025: 14375.0}

EMBED_POPM = {'RUS': 145.441, 'POL': 38.763, 'CHL': 19.659, 'ROU': 19.06, 'CZE': 10.81, 'CHN': 1422.585, 'MEX': 129.74, 'TUR': 87.271, 'ARG': 45.538, 'MYS': 35.126, 'KAZ': 20.33}

SHORT = {"Russian Federation": "Russia"}
CAP_AT = 125.0
GREY_LINE, GREY_LAB = "#B8B8B8", "#6F6F6F"
comp = EMBED_RUNS["comp"]; ongo = sorted(EMBED_RUNS["ongo"], key=lambda r: -r["ratio"])

assert all(v >= 10 for v in EMBED_POPM.values()), "the note says 10 million people or more"
for r in ongo:                                   # labelled percentages must recompute from the data
    yl = max(y for y in EMBED_GNI[r["code"]] if y <= 2025)
    assert abs(100 * EMBED_GNI[r["code"]][yl] / EMBED_THR_H[yl] - r["ratio"]) < 1e-9

def path(r):
    xs, ys = [], []
    for y in range(r["start"], r["end"] + 1):
        v, t = EMBED_GNI[r["code"]].get(y), EMBED_THR_H.get(y)
        if v and t:
            xs.append(y - r["start"]); ys.append(min(100 * v / t, CAP_AT))
    return np.array(xs), np.array(ys)

# label position relative to the end point: (dx in years, dy in points of the y axis, ha)
POS = {"CZE": (0.7, 0, "left"), "RUS": (-0.5, 2.6, "right"), "POL": (0, 3.9, "center"),
       "ROU": (-0.6, 3.6, "right"), "CHL": (0.7, 0, "left"), "CHN": (-0.6, -2.9, "right"),
       "KAZ": (0.8, -3.2, "left"), "TUR": (0.8, 0, "left"), "ARG": (0.8, 1.2, "left"),
       "MEX": (0.8, -1.6, "left"), "MYS": (0.9, -2.2, "left")}

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax, yticks=True)
    halo = [pe.withStroke(linewidth=5, foreground="white")]
    for r in comp + ongo:
        x, y = path(r); done = r["status"] == "completed"; mys = r["code"] == "MYS"
        col = RED if mys else NAVY if done else GREY_LINE
        ax.plot(x, y, color=col, lw=4.8 if mys else 2.6 if done else 3.4, solid_capstyle="round",
                zorder=5 if mys else 3 if done else 2)
        ax.plot(x[-1], y[-1], "o", ms=14 if mys else 11, mfc=col if done else "white", mec=col,
                mew=3.2 if mys else 2.8, zorder=6)
        dx, dy, ha = POS[r["code"]]
        name = SHORT.get(r["name"], r["name"])
        text = name if done else f"{name} {r['ratio']:.0f}"
        ax.text(x[-1] + dx, y[-1] + dy, text, color=RED if mys else NAVY if done else GREY_LAB,
                fontfamily=CALIBRI, fontweight="bold", fontsize=(50 if mys else 42) * PX, ha=ha, va="center",
                zorder=7, path_effects=halo)
    ax.plot([-0.7, 42], [100, 100], color=INK, lw=2.6, dashes=(1, 1.6), zorder=1)
    ax.text(0.2, 102, "High-income line", color=INK, fontfamily=CALIBRI, fontweight="bold",
            fontsize=42 * PX, ha="left", va="bottom", zorder=7, path_effects=halo)
    ax.text(21.5, 44, "Reached high income", color=NAVY, fontfamily=CALIBRI, fontweight="bold",
            fontsize=S_VALUE, ha="left", va="center")
    ax.text(21.5, 38, "Still on the way, latest percent of the line", color=GREY_LAB, fontfamily=CALIBRI,
            fontweight="bold", fontsize=S_VALUE, ha="left", va="center")
    ax.plot([19.2, 20.8], [44, 44], color=NAVY, lw=2.6); ax.plot(20.8, 44, "o", ms=11, color=NAVY)
    ax.plot([19.2, 20.8], [38, 38], color=GREY_LINE, lw=3.4)
    ax.plot(20.8, 38, "o", ms=11, mfc="white", mec=GREY_LINE, mew=2.8)
    ax.set_xlim(-0.7, 42); ax.set_ylim(30, 130)
    ax.set_xticks(range(0, 36, 5)); ax.set_yticks([50, 75, 100, 125])
    ax.set_xlabel("Years since entering upper-middle income", fontfamily=ARIAL, fontweight="bold",
                  fontsize=46 * PX, color=INK, labelpad=16)

compose(plot, "On the doorstep of high income",
        "GNI per capita as a percent of the high-income threshold of each year",
        "Source: World Bank income classifications and World Development Indicators.\n"
        "Note: Economies of at least 10 million people. Values are capped at 125. An economy can stand above the "
        "line without being reclassified, as Türkiye and Argentina do.\n"
        "Read more: movingfrontiers.substack.com/seeing-malaysia-differently",
        os.path.join(HERE, NAME + ".png"))
rows = []
for r in comp + ongo:
    x, y = path(r)
    for xi, yi in zip(x, y):
        yr = r["start"] + int(xi)
        rows.append([SHORT.get(r["name"], r["name"]), r["code"], r["status"], r["start"], yr, int(xi),
                     EMBED_GNI[r["code"]][yr], EMBED_THR_H[yr], round(float(yi), 2)])
write_csv(os.path.join(HERE, NAME + ".csv"),
          ["economy", "iso3", "run status", "entered upper-middle income", "year", "years since entry",
           "GNI per capita (Atlas US$)", "high-income threshold (US$)", "percent of threshold (capped at 125)"], rows)
