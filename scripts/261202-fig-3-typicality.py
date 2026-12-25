# 261202-fig-3-typicality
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
GREEN, ORANGE = "#00897B", "#F9A825"          # upper-middle and lower-middle income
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
NAME = "261202-fig-3-typicality"
import matplotlib.patheffects as pe
# Density of daily welfare (consumption or income per person, 2021 PPP dollars) of the people living in
# each World Bank income group, 2025. World Bank PIP 1000-bin lined-up distributions (March 2026 vintage)
# and OGHIST classification (July 2026). Each curve is population-weighted within its group and scaled to
# the same area; Gaussian smoothing with a bandwidth of 0.2 in log welfare. "lines" holds the three
# crossings of the upper envelope: the typicality lines. Frozen 12 September 2026.
DATA = {'welfare': [0.308, 0.3238, 0.3404, 0.3579, 0.3762, 0.3955, 0.4158, 0.4371, 0.4595, 0.4831, 0.5078, 0.5339, 0.5613, 0.59, 0.6203, 0.6521, 0.6855, 0.7207, 0.7576, 0.7965, 0.8373, 0.8802, 0.9253, 0.9728, 1.0227, 1.0751, 1.1302, 1.1882, 1.2491, 1.3131, 1.3805, 1.4512, 1.5256, 1.6039, 1.6861, 1.7725, 1.8634, 1.959, 2.0594, 2.165, 2.276, 2.3927, 2.5154, 2.6443, 2.7799, 2.9224, 3.0723, 3.2298, 3.3954, 3.5695, 3.7525, 3.9449, 4.1471, 4.3598, 4.5833, 4.8183, 5.0653, 5.325, 5.598, 5.885, 6.1868, 6.504, 6.8375, 7.188, 7.5566, 7.944, 8.3513, 8.7795, 9.2296, 9.7028, 10.2003, 10.7233, 11.273, 11.851, 12.4586, 13.0974, 13.7689, 14.4749, 15.217, 15.9972, 16.8174, 17.6797, 18.5861, 19.539, 20.5408, 21.594, 22.7011, 23.865, 25.0886, 26.375, 27.7272, 29.1488, 30.6433, 32.2144, 33.8661, 35.6025, 37.4278, 39.3468, 41.3642, 43.485, 45.7145, 48.0583, 50.5223, 53.1126, 55.8358, 58.6985, 61.7081, 64.8719, 68.198, 71.6946, 75.3704, 79.2347, 83.2972, 87.5679, 92.0576, 96.7775, 101.7394, 106.9557, 112.4395, 118.2044, 124.2648, 130.636, 137.3339, 144.3751, 151.7774, 159.5592, 167.74, 176.3402, 185.3813, 194.886, 204.878, 215.3824, 226.4253, 238.0343, 250.2386, 263.0686, 276.5564, 290.7358, 305.6421, 321.3127, 337.7868, 355.1055, 373.3121, 392.4523, 412.5737, 433.7268, 455.9645, 479.3423, 503.9187, 529.7551, 556.9163, 585.47], 'density_L': [0.0171, 0.0192, 0.0212, 0.0231, 0.0253, 0.0277, 0.0307, 0.0341, 0.0382, 0.043, 0.0484, 0.0545, 0.0611, 0.0684, 0.0764, 0.085, 0.0945, 0.1046, 0.1157, 0.1275, 0.1403, 0.1539, 0.1684, 0.1838, 0.2, 0.217, 0.2348, 0.2533, 0.2725, 0.2922, 0.3122, 0.3325, 0.3529, 0.3732, 0.3933, 0.4129, 0.4317, 0.4495, 0.4661, 0.4811, 0.4943, 0.5055, 0.5145, 0.5213, 0.5257, 0.5279, 0.5276, 0.525, 0.5198, 0.5121, 0.5019, 0.4892, 0.4741, 0.4568, 0.4378, 0.4173, 0.3957, 0.3734, 0.3509, 0.3283, 0.3059, 0.284, 0.2628, 0.2423, 0.2228, 0.2043, 0.1868, 0.1704, 0.155, 0.1407, 0.1272, 0.1147, 0.1031, 0.0923, 0.0823, 0.0732, 0.0649, 0.0574, 0.0507, 0.0446, 0.0392, 0.0345, 0.0302, 0.0265, 0.0232, 0.0203, 0.0177, 0.0154, 0.0135, 0.0117, 0.0102, 0.0089, 0.0078, 0.0069, 0.006, 0.0053, 0.0046, 0.0041, 0.0036, 0.0032, 0.0028, 0.0024, 0.0021, 0.0018, 0.0016, 0.0014, 0.0011, 0.001, 0.0008, 0.0007, 0.0006, 0.0005, 0.0004, 0.0004, 0.0003, 0.0003, 0.0002, 0.0002, 0.0002, 0.0002, 0.0002, 0.0002, 0.0002, 0.0002, 0.0002, 0.0002, 0.0002, 0.0001, 0.0001, 0.0001, 0.0001, 0.0001, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], 'density_LM': [0.0012, 0.0013, 0.0015, 0.0016, 0.0018, 0.002, 0.0023, 0.0026, 0.0029, 0.0034, 0.0038, 0.0043, 0.0049, 0.0056, 0.0064, 0.0073, 0.0083, 0.0095, 0.0108, 0.0123, 0.0141, 0.0161, 0.0184, 0.021, 0.024, 0.0274, 0.0313, 0.0357, 0.0408, 0.0465, 0.0529, 0.0602, 0.0682, 0.0773, 0.0874, 0.0987, 0.1112, 0.1253, 0.1409, 0.1582, 0.1773, 0.1985, 0.2218, 0.2474, 0.2755, 0.306, 0.339, 0.3742, 0.4113, 0.4499, 0.489, 0.5278, 0.5654, 0.6004, 0.6317, 0.6583, 0.6791, 0.6935, 0.7009, 0.7011, 0.6942, 0.6806, 0.6609, 0.6359, 0.6063, 0.5733, 0.5377, 0.5004, 0.4624, 0.4244, 0.3871, 0.3512, 0.317, 0.285, 0.2553, 0.2281, 0.2034, 0.1811, 0.161, 0.143, 0.1269, 0.1125, 0.0997, 0.0883, 0.0782, 0.0693, 0.0615, 0.0546, 0.0485, 0.0431, 0.0384, 0.0341, 0.0303, 0.0269, 0.0237, 0.0209, 0.0184, 0.0161, 0.0141, 0.0124, 0.011, 0.0098, 0.0087, 0.0078, 0.0069, 0.0062, 0.0055, 0.0048, 0.0042, 0.0037, 0.0032, 0.0027, 0.0023, 0.002, 0.0017, 0.0014, 0.0012, 0.0011, 0.0009, 0.0008, 0.0007, 0.0006, 0.0005, 0.0004, 0.0004, 0.0003, 0.0003, 0.0003, 0.0002, 0.0002, 0.0002, 0.0001, 0.0001, 0.0001, 0.0001, 0.0001, 0.0001, 0.0001, 0.0001, 0.0001, 0.0001, 0.0001, 0.0001, 0.0001, 0.0001, 0.0001, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], 'density_UM': [0.0007, 0.0007, 0.0006, 0.0006, 0.0005, 0.0004, 0.0004, 0.0004, 0.0003, 0.0003, 0.0003, 0.0004, 0.0004, 0.0005, 0.0006, 0.0007, 0.0008, 0.0009, 0.001, 0.0012, 0.0013, 0.0015, 0.0018, 0.002, 0.0023, 0.0027, 0.0031, 0.0036, 0.0042, 0.0049, 0.0058, 0.0068, 0.008, 0.0095, 0.0112, 0.0133, 0.0156, 0.0184, 0.0216, 0.0253, 0.0295, 0.0343, 0.0397, 0.0458, 0.0526, 0.0603, 0.0689, 0.0785, 0.0893, 0.1014, 0.1152, 0.1306, 0.1477, 0.1666, 0.187, 0.2086, 0.231, 0.2538, 0.2764, 0.2986, 0.3201, 0.3408, 0.3607, 0.3798, 0.3982, 0.4159, 0.4329, 0.4491, 0.4643, 0.4783, 0.4909, 0.5019, 0.511, 0.518, 0.5228, 0.5253, 0.5254, 0.5231, 0.5184, 0.5114, 0.5021, 0.4906, 0.477, 0.4616, 0.4444, 0.4258, 0.4059, 0.3852, 0.3638, 0.3421, 0.3204, 0.299, 0.2779, 0.2575, 0.2378, 0.219, 0.2011, 0.1843, 0.1684, 0.1536, 0.1398, 0.127, 0.1153, 0.1045, 0.0946, 0.0857, 0.0775, 0.0701, 0.0634, 0.0573, 0.0517, 0.0466, 0.0419, 0.0377, 0.0338, 0.0302, 0.027, 0.024, 0.0214, 0.019, 0.0168, 0.0148, 0.0131, 0.0115, 0.0101, 0.0088, 0.0077, 0.0066, 0.0056, 0.0048, 0.0041, 0.0034, 0.0029, 0.0025, 0.0021, 0.0018, 0.0016, 0.0014, 0.0012, 0.0011, 0.0009, 0.0008, 0.0008, 0.0007, 0.0006, 0.0006, 0.0005, 0.0005, 0.0005, 0.0004, 0.0004, 0.0004], 'density_H': [0.0042, 0.0038, 0.0033, 0.0027, 0.0022, 0.0019, 0.0016, 0.0015, 0.0014, 0.0013, 0.0012, 0.0011, 0.0011, 0.001, 0.0009, 0.0009, 0.0008, 0.0009, 0.0009, 0.0009, 0.001, 0.001, 0.0011, 0.0011, 0.0011, 0.0011, 0.0012, 0.0013, 0.0014, 0.0015, 0.0016, 0.0018, 0.0019, 0.0021, 0.0022, 0.0024, 0.0025, 0.0026, 0.0027, 0.0028, 0.0029, 0.003, 0.0032, 0.0034, 0.0036, 0.0038, 0.004, 0.0043, 0.0046, 0.005, 0.0053, 0.0057, 0.0062, 0.0068, 0.0074, 0.0082, 0.0091, 0.0101, 0.0112, 0.0125, 0.014, 0.0157, 0.0175, 0.0195, 0.0218, 0.0242, 0.0269, 0.0299, 0.0333, 0.0372, 0.0416, 0.0468, 0.0528, 0.0597, 0.0676, 0.0766, 0.0867, 0.0979, 0.1104, 0.1241, 0.1391, 0.1554, 0.1729, 0.1916, 0.2115, 0.2326, 0.2546, 0.2775, 0.3011, 0.3253, 0.3498, 0.3744, 0.399, 0.4232, 0.4466, 0.469, 0.49, 0.5091, 0.5261, 0.5406, 0.5524, 0.5613, 0.5672, 0.5699, 0.5694, 0.5656, 0.5587, 0.5486, 0.5356, 0.5199, 0.5017, 0.4814, 0.4593, 0.4359, 0.4115, 0.3866, 0.3613, 0.336, 0.3111, 0.2867, 0.263, 0.2403, 0.2187, 0.1983, 0.1792, 0.1613, 0.1446, 0.1292, 0.1151, 0.1021, 0.0904, 0.0797, 0.0702, 0.0617, 0.0541, 0.0474, 0.0415, 0.0363, 0.0316, 0.0275, 0.0239, 0.0207, 0.0179, 0.0154, 0.0133, 0.0115, 0.0099, 0.0085, 0.0074, 0.0064, 0.0055, 0.0048], 'lines': [3.7998, 9.2132, 26.861], 'pop': [767.4901599884033, 2946.3684966266155, 3077.902253531851, 1418.867696418427]}

MYS_MEDIAN = 34.4578          # Malaysia's median daily welfare, same source and vintage
GROUPS = [("L", "LOW", RED), ("LM", "LOWER\nMIDDLE", ORANGE), ("UM", "UPPER\nMIDDLE", GREEN), ("H", "HIGH", NAVY)]
CSV_NAME = {"L": "Low income", "LM": "Lower-middle income", "UM": "Upper-middle income", "H": "High income"}
THICK, THIN = 5.5, 2.8             # the upper contour keeps its weight; the rest of each curve is lighter
X = np.array(DATA["welfare"]); D = {g: np.array(DATA["density_" + g]) for g, _, _ in GROUPS}
Z = DATA["lines"]
XLIM, YTOP, STRIP = (0.3, 600), 0.98, (0.8585, 0.96)

assert [round(z, 2) for z in Z] == [3.80, 9.21, 26.86], "the post quotes $3.80, $9.21 and $26.86"
assert MYS_MEDIAN > Z[2], "the chart places Malaysia's median person above the high-income line"

def plot(fig):
    ax = fig.add_subplot(111); style_axes(ax)
    halo = [pe.withStroke(linewidth=5, foreground="white")]
    edges = [XLIM[0]] + list(Z) + [XLIM[1]]
    for k, (g, name, col) in enumerate(GROUPS):
        ax.plot(X, D[g], color=col, lw=THIN, solid_capstyle="round", zorder=3)
        lo, hi = edges[k], edges[k + 1]; on = (X > lo) & (X < hi)      # where this group is the most typical
        xs = np.concatenate([[lo], X[on], [hi]])
        ys = np.concatenate([[np.interp(lo, X, D[g])], D[g][on], [np.interp(hi, X, D[g])]])
        ax.plot(xs, ys, color=col, lw=THICK, solid_capstyle="round", zorder=3.2)
    for k, (g, name, col) in enumerate(GROUPS):
        ax.fill_between([edges[k], edges[k + 1]], STRIP[0], STRIP[1], color=col, lw=0, zorder=2)
        ax.text(np.sqrt(edges[k] * edges[k + 1]), sum(STRIP) / 2, name, color="white",
                fontfamily=CALIBRI, fontweight="bold", fontsize=41 * PX, ha="center", va="center", linespacing=0.92, zorder=4)
    for z in Z:
        ax.plot([z, z], [0, STRIP[1]], color="white", lw=5, zorder=3.5)
        ax.plot([z, z], [0, STRIP[0]], color=INK, lw=2.6, dashes=(1, 1.6), zorder=4)
        ax.text(z, 0.79, f"${z:.2f}", color=INK, fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE,
                ha="center", va="center", zorder=5,
                bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor=INK, lw=1.6))
    ax.text(XLIM[0], STRIP[1] + 0.012, "Most typical living standard at each level of welfare", color=LABEL,
            fontfamily=CALIBRI, fontsize=40 * PX, ha="left", va="bottom")
    # Malaysia's median person
    ax.plot([MYS_MEDIAN] * 2, [0, 0.655], color=RED, lw=2.6, zorder=4)
    ax.plot(MYS_MEDIAN, 0, "o", ms=17, color=RED, zorder=6, clip_on=False)
    ax.text(MYS_MEDIAN * 1.12, 0.655, f"Malaysia's median\nperson: ${MYS_MEDIAN:.0f} a day", color=RED,
            fontfamily=CALIBRI, fontweight="bold", fontsize=S_VALUE, ha="left", va="center", linespacing=1.05,
            zorder=6, path_effects=halo)
    ax.set_xscale("log"); ax.set_xlim(*XLIM); ax.set_ylim(0, YTOP)
    ticks = [0.5, 1, 2, 5, 10, 20, 50, 100, 300]
    ax.set_xticks(ticks); ax.set_xticklabels([f"{t:g}" for t in ticks]); ax.minorticks_off()
    ax.set_xlabel("Dollars per person per day, 2021 PPP, log scale", fontfamily=ARIAL, fontweight="bold",
                  fontsize=46 * PX, color=INK, labelpad=16)

compose(plot, "Where the typicality lines come from",
        "Distribution of daily welfare of the people living in each income group, 2025",
        "Source: World Bank Poverty and Inequality Platform and income classifications.\n"
        "Note: Each curve is scaled to the same area, so the curves compare shapes, not group sizes. The lines "
        "fall where the highest curve changes.\n"
        "movingfrontiers.substack.com/seeing-malaysia-differently",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"),
          ["daily welfare (2021 PPP $)"] + ["density " + CSV_NAME[g].lower() for g, _, _ in GROUPS],
          [[x] + [D[g][i] for g, _, _ in GROUPS] for i, x in enumerate(X)])
