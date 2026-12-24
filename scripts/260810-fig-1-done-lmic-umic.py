# Figure 1: Completed runs from lower-middle to upper-middle income
#
# Frozen vintage, nothing is read from disk or the network.
#   Income groups and thresholds: World Bank OGHIST and FY27 classification, July 2026.
#   GNI per capita, Atlas method, current US$: World Bank WDI, update of 13 July 2026.
# A run starts in the first year an economy crosses into the bracket from below and completes in the first year it reaches the
# next one; runs under two years, economies already in the bracket in 1987 and Equatorial Guinea (extreme volatility) are left out.
# ---- house style (inlined) -------------------------------------------------
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2890, 150, 200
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
NAME = "260810-fig-1-done-lmic-umic"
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
rank,economy,iso3,status,run_start,run_end,duration_years,tag,year,years_since_entry,gni_per_capita_atlas_usd,umic_entry_threshold_usd,income_pct_of_line,income_pct_censored_100
1,Azerbaijan,AZE,completed,2003,2009,6,fastest,2003,0,840.0,3036.0,27.67,27.67
1,Azerbaijan,AZE,completed,2003,2009,6,fastest,2004,1,960.0,3256.0,29.48,29.48
1,Azerbaijan,AZE,completed,2003,2009,6,fastest,2005,2,1290.0,3466.0,37.22,37.22
1,Azerbaijan,AZE,completed,2003,2009,6,fastest,2006,3,1920.0,3596.0,53.39,53.39
1,Azerbaijan,AZE,completed,2003,2009,6,fastest,2007,4,2740.0,3706.0,73.93,73.93
1,Azerbaijan,AZE,completed,2003,2009,6,fastest,2008,5,3900.0,3856.0,101.14,100.0
1,Azerbaijan,AZE,completed,2003,2009,6,fastest,2009,6,4820.0,3946.0,122.15,100.0
2,Angola,AGO,completed,2004,2011,7,,2004,0,1190.0,3256.0,36.55,36.55
2,Angola,AGO,completed,2004,2011,7,,2005,1,1590.0,3466.0,45.87,45.87
2,Angola,AGO,completed,2004,2011,7,,2006,2,2090.0,3596.0,58.12,58.12
2,Angola,AGO,completed,2004,2011,7,,2007,3,2800.0,3706.0,75.55,75.55
2,Angola,AGO,completed,2004,2011,7,,2008,4,3450.0,3856.0,89.47,89.47
2,Angola,AGO,completed,2004,2011,7,,2009,5,3680.0,3946.0,93.26,93.26
2,Angola,AGO,completed,2004,2011,7,,2010,6,3780.0,3976.0,95.07,95.07
2,Angola,AGO,completed,2004,2011,7,,2011,7,3960.0,4036.0,98.12,98.12
3,China,CHN,completed,1997,2010,13,,1997,0,760.0,3126.0,24.31,24.31
3,China,CHN,completed,1997,2010,13,,1998,1,800.0,3031.0,26.39,26.39
3,China,CHN,completed,1997,2010,13,,1999,2,860.0,2996.0,28.7,28.7
3,China,CHN,completed,1997,2010,13,,2000,3,950.0,2996.0,31.71,31.71
3,China,CHN,completed,1997,2010,13,,2001,4,1020.0,2976.0,34.27,34.27
3,China,CHN,completed,1997,2010,13,,2002,5,1130.0,2936.0,38.49,38.49
3,China,CHN,completed,1997,2010,13,,2003,6,1300.0,3036.0,42.82,42.82
3,China,CHN,completed,1997,2010,13,,2004,7,1530.0,3256.0,46.99,46.99
3,China,CHN,completed,1997,2010,13,,2005,8,1790.0,3466.0,51.64,51.64
3,China,CHN,completed,1997,2010,13,,2006,9,2090.0,3596.0,58.12,58.12
3,China,CHN,completed,1997,2010,13,,2007,10,2550.0,3706.0,68.81,68.81
3,China,CHN,completed,1997,2010,13,,2008,11,3140.0,3856.0,81.43,81.43
3,China,CHN,completed,1997,2010,13,,2009,12,3740.0,3946.0,94.78,94.78
3,China,CHN,completed,1997,2010,13,,2010,13,4410.0,3976.0,110.92,100.0
4,Viet Nam,VNM,completed,2009,2025,16,median,2009,0,1120.0,3946.0,28.38,28.38
4,Viet Nam,VNM,completed,2009,2025,16,median,2010,1,1370.0,3976.0,34.46,34.46
4,Viet Nam,VNM,completed,2009,2025,16,median,2011,2,1630.0,4036.0,40.39,40.39
4,Viet Nam,VNM,completed,2009,2025,16,median,2012,3,1980.0,4086.0,48.46,48.46
4,Viet Nam,VNM,completed,2009,2025,16,median,2013,4,2200.0,4126.0,53.32,53.32
4,Viet Nam,VNM,completed,2009,2025,16,median,2014,5,2390.0,4126.0,57.93,57.93
4,Viet Nam,VNM,completed,2009,2025,16,median,2015,6,2460.0,4036.0,60.95,60.95
4,Viet Nam,VNM,completed,2009,2025,16,median,2016,7,2560.0,3956.0,64.71,64.71
4,Viet Nam,VNM,completed,2009,2025,16,median,2017,8,2680.0,3896.0,68.79,68.79
4,Viet Nam,VNM,completed,2009,2025,16,median,2018,9,3020.0,3996.0,75.58,75.58
4,Viet Nam,VNM,completed,2009,2025,16,median,2019,10,3290.0,4046.0,81.31,81.31
4,Viet Nam,VNM,completed,2009,2025,16,median,2020,11,3400.0,4096.0,83.01,83.01
4,Viet Nam,VNM,completed,2009,2025,16,median,2021,12,3540.0,4256.0,83.18,83.18
4,Viet Nam,VNM,completed,2009,2025,16,median,2022,13,3980.0,4466.0,89.12,89.12
4,Viet Nam,VNM,completed,2009,2025,16,median,2023,14,4140.0,4516.0,91.67,91.67
4,Viet Nam,VNM,completed,2009,2025,16,median,2024,15,4490.0,4496.0,99.87,99.87
4,Viet Nam,VNM,completed,2009,2025,16,median,2025,16,4970.0,4636.0,107.2,100.0
5,Ukraine,UKR,completed,2002,2023,21,,2002,0,780.0,2936.0,26.57,26.57
5,Ukraine,UKR,completed,2002,2023,21,,2003,1,970.0,3036.0,31.95,31.95
5,Ukraine,UKR,completed,2002,2023,21,,2004,2,1250.0,3256.0,38.39,38.39
5,Ukraine,UKR,completed,2002,2023,21,,2005,3,1530.0,3466.0,44.14,44.14
5,Ukraine,UKR,completed,2002,2023,21,,2006,4,1930.0,3596.0,53.67,53.67
5,Ukraine,UKR,completed,2002,2023,21,,2007,5,2560.0,3706.0,69.08,69.08
5,Ukraine,UKR,completed,2002,2023,21,,2008,6,3170.0,3856.0,82.21,82.21
5,Ukraine,UKR,completed,2002,2023,21,,2009,7,2810.0,3946.0,71.21,71.21
5,Ukraine,UKR,completed,2002,2023,21,,2010,8,2990.0,3976.0,75.2,75.2
5,Ukraine,UKR,completed,2002,2023,21,,2011,9,3100.0,4036.0,76.81,76.81
5,Ukraine,UKR,completed,2002,2023,21,,2012,10,3600.0,4086.0,88.11,88.11
5,Ukraine,UKR,completed,2002,2023,21,,2013,11,3900.0,4126.0,94.52,94.52
5,Ukraine,UKR,completed,2002,2023,21,,2014,12,3500.0,4126.0,84.83,84.83
5,Ukraine,UKR,completed,2002,2023,21,,2015,13,2760.0,4036.0,68.38,68.38
5,Ukraine,UKR,completed,2002,2023,21,,2016,14,2330.0,3956.0,58.9,58.9
5,Ukraine,UKR,completed,2002,2023,21,,2017,15,2330.0,3896.0,59.8,59.8
5,Ukraine,UKR,completed,2002,2023,21,,2018,16,2720.0,3996.0,68.07,68.07
5,Ukraine,UKR,completed,2002,2023,21,,2019,17,3270.0,4046.0,80.82,80.82
5,Ukraine,UKR,completed,2002,2023,21,,2020,18,3530.0,4096.0,86.18,86.18
5,Ukraine,UKR,completed,2002,2023,21,,2021,19,4060.0,4256.0,95.39,95.39
5,Ukraine,UKR,completed,2002,2023,21,,2022,20,3930.0,4466.0,88.0,88.0
5,Ukraine,UKR,completed,2002,2023,21,,2023,21,4980.0,4516.0,110.27,100.0
6,Sri Lanka,LKA,completed,1997,2025,28,,1997,0,810.0,3126.0,25.91,25.91
6,Sri Lanka,LKA,completed,1997,2025,28,,1998,1,810.0,3031.0,26.72,26.72
6,Sri Lanka,LKA,completed,1997,2025,28,,1999,2,830.0,2996.0,27.7,27.7
6,Sri Lanka,LKA,completed,1997,2025,28,,2000,3,860.0,2996.0,28.7,28.7
6,Sri Lanka,LKA,completed,1997,2025,28,,2001,4,810.0,2976.0,27.22,27.22
6,Sri Lanka,LKA,completed,1997,2025,28,,2002,5,820.0,2936.0,27.93,27.93
6,Sri Lanka,LKA,completed,1997,2025,28,,2003,6,910.0,3036.0,29.97,29.97
6,Sri Lanka,LKA,completed,1997,2025,28,,2004,7,1030.0,3256.0,31.63,31.63
6,Sri Lanka,LKA,completed,1997,2025,28,,2005,8,1170.0,3466.0,33.76,33.76
6,Sri Lanka,LKA,completed,1997,2025,28,,2006,9,1320.0,3596.0,36.71,36.71
6,Sri Lanka,LKA,completed,1997,2025,28,,2007,10,1500.0,3706.0,40.47,40.47
6,Sri Lanka,LKA,completed,1997,2025,28,,2008,11,1740.0,3856.0,45.12,45.12
6,Sri Lanka,LKA,completed,1997,2025,28,,2009,12,1950.0,3946.0,49.42,49.42
6,Sri Lanka,LKA,completed,1997,2025,28,,2010,13,2360.0,3976.0,59.36,59.36
6,Sri Lanka,LKA,completed,1997,2025,28,,2011,14,2830.0,4036.0,70.12,70.12
6,Sri Lanka,LKA,completed,1997,2025,28,,2012,15,3340.0,4086.0,81.74,81.74
6,Sri Lanka,LKA,completed,1997,2025,28,,2013,16,3630.0,4126.0,87.98,87.98
6,Sri Lanka,LKA,completed,1997,2025,28,,2014,17,3810.0,4126.0,92.34,92.34
6,Sri Lanka,LKA,completed,1997,2025,28,,2015,18,3920.0,4036.0,97.13,97.13
6,Sri Lanka,LKA,completed,1997,2025,28,,2016,19,4020.0,3956.0,101.62,100.0
6,Sri Lanka,LKA,completed,1997,2025,28,,2017,20,4220.0,3896.0,108.32,100.0
6,Sri Lanka,LKA,completed,1997,2025,28,,2018,21,4350.0,3996.0,108.86,100.0
6,Sri Lanka,LKA,completed,1997,2025,28,,2019,22,4220.0,4046.0,104.3,100.0
6,Sri Lanka,LKA,completed,1997,2025,28,,2020,23,3880.0,4096.0,94.73,94.73
6,Sri Lanka,LKA,completed,1997,2025,28,,2021,24,4010.0,4256.0,94.22,94.22
6,Sri Lanka,LKA,completed,1997,2025,28,,2022,25,3620.0,4466.0,81.06,81.06
6,Sri Lanka,LKA,completed,1997,2025,28,,2023,26,3550.0,4516.0,78.61,78.61
6,Sri Lanka,LKA,completed,1997,2025,28,,2024,27,3870.0,4496.0,86.08,86.08
6,Sri Lanka,LKA,completed,1997,2025,28,,2025,28,4670.0,4636.0,100.73,100.0
7,Indonesia,IDN,completed,1993,2022,29,slowest,1993,0,730.0,2786.0,26.2,26.2
7,Indonesia,IDN,completed,1993,2022,29,slowest,1994,1,840.0,2896.0,29.01,29.01
7,Indonesia,IDN,completed,1993,2022,29,slowest,1995,2,970.0,3036.0,31.95,31.95
7,Indonesia,IDN,completed,1993,2022,29,slowest,1996,3,1070.0,3116.0,34.34,34.34
7,Indonesia,IDN,completed,1993,2022,29,slowest,1997,4,1080.0,3126.0,34.55,34.55
7,Indonesia,IDN,completed,1993,2022,29,slowest,1998,5,640.0,3031.0,21.12,21.12
7,Indonesia,IDN,completed,1993,2022,29,slowest,1999,6,560.0,2996.0,18.69,18.69
7,Indonesia,IDN,completed,1993,2022,29,slowest,2000,7,570.0,2996.0,19.03,19.03
7,Indonesia,IDN,completed,1993,2022,29,slowest,2001,8,700.0,2976.0,23.52,23.52
7,Indonesia,IDN,completed,1993,2022,29,slowest,2002,9,780.0,2936.0,26.57,26.57
7,Indonesia,IDN,completed,1993,2022,29,slowest,2003,10,880.0,3036.0,28.99,28.99
7,Indonesia,IDN,completed,1993,2022,29,slowest,2004,11,1060.0,3256.0,32.56,32.56
7,Indonesia,IDN,completed,1993,2022,29,slowest,2005,12,1200.0,3466.0,34.62,34.62
7,Indonesia,IDN,completed,1993,2022,29,slowest,2006,13,1350.0,3596.0,37.54,37.54
7,Indonesia,IDN,completed,1993,2022,29,slowest,2007,14,1570.0,3706.0,42.36,42.36
7,Indonesia,IDN,completed,1993,2022,29,slowest,2008,15,1900.0,3856.0,49.27,49.27
7,Indonesia,IDN,completed,1993,2022,29,slowest,2009,16,2110.0,3946.0,53.47,53.47
7,Indonesia,IDN,completed,1993,2022,29,slowest,2010,17,2490.0,3976.0,62.63,62.63
7,Indonesia,IDN,completed,1993,2022,29,slowest,2011,18,2960.0,4036.0,73.34,73.34
7,Indonesia,IDN,completed,1993,2022,29,slowest,2012,19,3520.0,4086.0,86.15,86.15
7,Indonesia,IDN,completed,1993,2022,29,slowest,2013,20,3670.0,4126.0,88.95,88.95
7,Indonesia,IDN,completed,1993,2022,29,slowest,2014,21,3570.0,4126.0,86.52,86.52
7,Indonesia,IDN,completed,1993,2022,29,slowest,2015,22,3390.0,4036.0,83.99,83.99
7,Indonesia,IDN,completed,1993,2022,29,slowest,2016,23,3370.0,3956.0,85.19,85.19
7,Indonesia,IDN,completed,1993,2022,29,slowest,2017,24,3490.0,3896.0,89.58,89.58
7,Indonesia,IDN,completed,1993,2022,29,slowest,2018,25,3810.0,3996.0,95.35,95.35
7,Indonesia,IDN,completed,1993,2022,29,slowest,2019,26,4020.0,4046.0,99.36,99.36
7,Indonesia,IDN,completed,1993,2022,29,slowest,2020,27,3850.0,4096.0,93.99,93.99
7,Indonesia,IDN,completed,1993,2022,29,slowest,2021,28,4130.0,4256.0,97.04,97.04
7,Indonesia,IDN,completed,1993,2022,29,slowest,2022,29,4520.0,4466.0,101.21,100.0
"""
ROWS = list(csv.DictReader(CSV.splitlines()))
# the completed runs that frame every panel, from figure 1
REF = {
    "fastest": ("Azerbaijan", [27.67, 29.48, 37.22, 53.39, 73.93, 100.0, 100.0]),
    "median": ("Viet Nam", [28.38, 34.46, 40.39, 48.46, 53.32, 57.93, 60.95, 64.71, 68.79, 75.58, 81.31, 83.01, 83.18, 89.12, 91.67, 99.87, 100.0]),
    "slowest": ("Indonesia", [26.2, 29.01, 31.95, 34.34, 34.55, 21.12, 18.69, 19.03, 23.52, 26.57, 28.99, 32.56, 34.62, 37.54, 42.36, 49.27, 53.47, 62.63, 73.34, 86.15, 88.95, 86.52, 83.99, 85.19, 89.58, 95.35, 99.36, 93.99, 97.04, 100.0])}
NCOL, XMAX, LINE, DONE = 3, 33, NAVY, True
KEY = [("Completed run, from entry (open dot)", NAVY, "l"), ("Fastest to slowest run", BAND, "s"), ("Median run", "#8A93A6", "t")]
RUNS, SPAN = {}, {}
for r in ROWS:
    RUNS.setdefault(r["economy"], []).append((int(r["years_since_entry"]), float(r["income_pct_censored_100"])))
    SPAN[r["economy"]] = (int(r["run_start"]), int(r["run_end"]), r["tag"])

def plot(fig):
    n = len(RUNS); nrow = -(-n // NCOL)
    axes = fig.subplots(nrow, NCOL, squeeze=False, gridspec_kw=dict(left=0, right=1, bottom=0, top=1, hspace=0.56, wspace=0.10))
    fast, med, slow = (REF[k][1] for k in ("fastest", "median", "slowest"))
    xb = np.arange(len(slow)); up = np.array([fast[x] if x < len(fast) else 100 for x in xb]); lo = np.minimum(slow, up)
    for k, ax in enumerate(axes.flat):
        if k >= n:
            ax.axis("off"); continue
        name = list(RUNS)[k]; x, y = np.array(RUNS[name]).T; a, b, tag = SPAN[name]
        style_axes(ax, yticks=True)
        ax.fill_between(xb, lo, up, color=BAND, lw=0, zorder=1)
        ax.plot(range(len(med)), med, color="#8A93A6", lw=2.0, zorder=2)
        ax.plot([0, XMAX], [100, 100], color=INK, lw=2.0, dashes=(1, 1.6), zorder=2)
        ax.plot(x, y, color=LINE, lw=5, solid_capstyle="round", zorder=4)
        ax.plot(x[0 if DONE else -1], y[0 if DONE else -1], "o", mfc="white", mec=LINE, mew=3, ms=10, zorder=5, clip_on=False)
        if DONE:
            ax.plot(x[-1], y[-1], "o", color=LINE, ms=11, zorder=5, clip_on=False)
        ax.set_xlim(-0.8, XMAX); ax.set_ylim(10, 106); ax.set_xticks(range(0, XMAX, 10)); ax.set_yticks([25, 50, 75, 100])
        px = 1 / ax.get_window_extent().height
        ax.text(0, 1 + 62 * px, name + (f": {tag}" if tag else ""), transform=ax.transAxes, color=RED if tag else INK, fontfamily=ARIAL,
                fontweight="bold", fontsize=44 * PX, ha="left", va="baseline")
        ax.text(0, 1 + 16 * px, f"{b - a} years, {a} to {b}", transform=ax.transAxes, color=LABEL, fontfamily=CALIBRI, fontsize=38 * PX,
                ha="left", va="baseline")
        if k % NCOL:
            ax.set_yticklabels([])
        if k + NCOL < n:
            ax.set_xticklabels([])
    key(axes[0][0], KEY, y=1 + 168 / axes[0][0].get_window_extent().height)

compose(plot, "Completed runs from LMIC to UMIC",
        "GNI per capita as a percent of the UMIC entry line, by years since entry",
        "Source: World Bank OGHIST and WDI, July 2026 release.\n"
        "Note: LMIC and UMIC are lower-middle- and upper-middle-income countries. Economies of at least 10 million people, fastest to slowest. A run "
        "ends in the first year the next bracket is reached. The entry line is that of each year, and values are capped at 100.\n"
        "Read more: movingfrontiers.substack.com/retire-the-middle-income-trap",
        os.path.join(HERE, NAME + ".png"))
save_csv(CSV)
