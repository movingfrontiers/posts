# Figure 1: Words in the titles of the 2026 Annual Meetings events
#
# IMF Connect, calendar of the 2026 Annual Meetings of the IMF and the World Bank Group (Bangkok, 7 to 18 October 2026), read on 25 December 2026.
# Repeated entries (exhibits, overflow rooms listed twice) count once: 174 distinct titles.
# ---- house style (inlined) -------------------------------------------------
import csv, os, re, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont, ImageChops

W, H, M, DPI = 2160, 2529, 150, 200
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
    im = plot_fn(cw, th).convert("RGB"); b = _ink(im); ih = b[3] - b[1]
    canvas.paste(im.crop(b), (M, top))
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
NAME = "261009-fig-1-word-cloud"

# the calendar as listed on imfconnect.org (184 entries, 174 distinct titles)
TITLES = """\
2026 Annual Meetings Curtain Raiser
World Bank Group Philanthropy Forum
Global Parliamentarian Forum
WBG Flagship: Small AI: More and Better Jobs
Overflow: Small AI: More and Better Jobs
IMF Exhibit:Meet the Experts
Youth Dialogue with First Deputy Managing Director
WBG–Thammasat Business School Youth Event: Jobs, AI, and the Next Generation
Shaping the Future of Asia Book Launch
Civil Society Townhall with World Bank Group President Ajay Banga
IMF Exhibit: Meet the Experts
CSO Townhall with the Managing Director
Analytical Corner: Labor Markets in Asia: Challenges and Opportunities in the Age of AI
Analytical Corner: The Coming Great Repression? New Measures and a Century of Evidence
IMF Inspired
WBG-Future of Development Cooperation Coalition Event: What Would It Take? Making Private Capital and AI Work for Countries
Africa Group 1 Constituency Panel Meeting
CSO Roundtable with WBG Executive Directors
Civil Society Policy Forum: The Political Economy Evaluation: The Politics of Successful Economic Reform in Fragile and Conflict-Affected States
Knowledge Café - From Storing Outcomes to Steering Them: Unlocking Private Capital at Scale
Press Briefing: World Economic Outlook
Knowledge Café - Helping Firms Grow: Policies and Private Capital to Unlock Investment and Jobs
Press Briefing: Global Financial Stability Report
New Economy Forum Workshop: From Tax to Treasury: Building Digitally Connected Public Finance
Civil Society Policy Forum: Following the Money: Beneficial Ownership Transparency for Financial Integrity and Competitive Markets in Southeast Asia
CSPF: What is the Value of DPF to Government Policies as Part of the Bank’s Climate Commitments?
IMF Exhibit: Meet the Experts
CSPF: What Future Does the “Jobs Agenda” Bring? Examining World Bank Development Projects in Asia Pacific
WBG Flagship: MSME Finance: Leveraging Data for Jobs
Press Briefing: G-24
Leaders’ Speaker Series | Piyachart Isarabhakdee, CEO of BRANDi and Companies
Organized by EDS21: Insuring Resilient Growth: De-Risking Investment and Creating Jobs
CSPF: Rising Cost of Development Finance: How the Bretton Woods Institutions Can Deliver Development
CSPF: The World Bank and Just Transition in an Era of Rupture
EU Intellectual Property Office (EUIPO): Financing Innovation via Intangible Assets: Unlocking Growth through Intellectual Property-Backed Finance
Capacity Development Talk: Better Data, Better Decisions: How Statistical Innovation is Reshaping the Foundations of Policymaking
Thai Minister of Finance Flagship Event - Building Resilience in a Fragmented World
Knowledge Café - Turning Six Decades of Data into Private Capital
Civil Society Policy Forum: Beyond Disclosure: Making Fiscal Governance Work for People in Asia and Pacific
IMF Exhibit: Meet the Experts
Caribbean Caucus
From Cotton to Capital: Shared Value for Better Jobs
Analytical Corner: Fiscal Drivers of FDI in Low-Income Countries
Africa Group II Constituency
CSPF: Financing Shock-Responsiveness: Maximizing Global and Domestic Resources for Crisis- Ready, State-Led Social Protection Systems
CSPF: Make 'Health Works' Really Work for People’s Health: the Role of Civil Society and Communities
Thailand Special Seminar: Bangkok 1991-2026: Thailand’s Path to Resilient, Inclusive Growth
Knowledge Café - Data Centers: From Reform to Investment
Analytical Corner: Navigating a Shock-Prone World: Lessons from Cost-of-Living Crises
Analytical Corner: Mind the Gaps---Caribbean Trade Patterns and the Connectivity Constraints
Mitigating Sovereign Risks in Market-Access Countries
Organized by EDS25 Unlocking Private Capital Leveraging Food Security And Infrastructure Development - Investors Forum
Organized by EDS15: Xingu Finance Talks High-Level Roundtable
Governor Talks: Korea's Monetary Policy Challenges in the Context of the Combination of the AI Upcycle and Conflict in the Middle East
Knowledge Café - Preparing Tomorrow’s Workforce: AI in Education
The Bretton Woods Committee
New Economy Forum: New Trends in Financial Infrastructure: Tokenization and Agentic AI
Africa's Golden Future
Leaders’ Speaker Series | Ilyas Dawaleh, Minister of Economy and Finance, in Charge of Industry of Djibouti
ASEAN in a Changing Global Landscape
African Governors Meeting with World Bank Group President
Civil Society Policy Forum: The 3-Pillar Approach Turns Two Assessing the IMF-World Bank Response to Debt Liquidity Challenges
CSPF: Better Standards, Better Projects? New Evidence and Real-World Lessons for Successful IFC Investments
CSPF: The Top Line: Measuring Wealth Concentration for Poverty Reduction, Inclusive Development and Democratic Accountability
Press Briefing: Fiscal Monitor
Anti-Money Laundering and Anti-Corruption Thematic Fund (AMLAC)—Broadening Capacity Development Support for IMF Members
IMF Managing Director Press Briefing
WBG Flagship: Unlocking Investment Opportunities in Emerging Markets to Create Jobs
Governor Talks: Beyond Inflation: Europe's Policy Challenges in a Changing World
IMF Exhibit: Meet the Experts
Trade Diversification in Turbulent Times: Implications for Economic Stability and Growth
Civil Society Policy Forum: : Whose Buffers? New Global Evidence on Fiscal Austerity, the Cost of Adjustment and Rearmament
Capacity Development Talk: Leveraging Technology to Strengthen Public Financial Management in South Asia
CSPF: Making Development Accountability Work for Communities in Asia
CSPF: When AI Is the Boss: Platform Work, Social Security, and ILO Convention No. 193
Organized by EDS23: Digital Government for Investment and Growth: Transforming Public Services and Tax Administration
Knowledge Café - Transmission Impossible: Scaling Private Investment in Power Grids
Bangkok Blueprint for Fraud-Resilient Financial Services
IDA Forum: Scaling Innovation to Deliver Impact
Governor Talks: Rwanda - Cross - border Payments, Cyber Security, and AI
Knowledge Café - Investing in Rivers to Unlock Capital Flows
Accelerating Implementation for More and Better Jobs: A Ministerial Dialogue
EDS15 Constituency Meeting
IMF Exhibit: Meet the Experts
Bangkok Blueprint Implementation
CSPF: Surviving the policy pipeline? The treatment of gender equality and macroeconomic reform in World Bank lending
Knowledge Café - What Do Financial Systems Need to Mobilize Private Capital?
Governor Talks: Venezuela Redux: From Crisis Management to Restoring Hope
Investing in Water for Jobs and Prosperity
CSPF: Enhancing Policy and Practice for Development Impact: Labour Rights and Accountability on IFC Projects
Pathways to Resilience: Success Stories in Reform and Partnership
Knowledge Café - Eco-Industrial Parks: Mobilizing Capital for More Competitive, Job-Rich Manufacturing
Organized by EDS21: D20–LTIC Strategic Corridors Dialogue | Unlocking Growth and Job Creation Through Infrastructure and Economic Corridors –– Focus on IMEC
Organized by EDS12: AI and State Capacity
Organized by EDS02: Demographics and Development – Aging Well in a Changing World
New Economy Forum: Rethinking Taxation for the AI Era
CSPF: Progress on preventing Child Sexual Exploitation and Abuse in World Bank operations in Asia
10th Ukraine Ministerial Roundtable
Technology for Prosperity in Emerging and Developing Economies
Knowledge Café - Ready for the Next Crisis: Building Regional Vaccine Manufacturing Capacity
EDS14 Africa Group 1 Constituency Meeting
Nordic-Baltic Constituency Meeting
Civil Society Policy Forum: Making Adaptation Count in Debt Sustainability Analysis: Lessons for the LIC-DSF Review
CSPF: Mission 300 at 50 Million Connections: Assessing Implementation and Impact
Press Briefing: Asia and Pacific Department
Knowledge Café - Can the Private Sector Accelerate Human Development?
Food Security in an Age of Shocks
Investing in AI for Impact: How Venture Capital and Startups Are Driving Innovations Across Emerging Markets
EDS10 Constituency Meeting
Leaders’ Speaker Series | Michael Kremer, WBG Chief Economist
Civil Society Policy Forum: Rethinking IMF Surveillance and Lending in an Era of Overlapping Shocks
IMF Exhibit: Meet the Experts
CSPF: Scaling What Works: How Civil Society and Government Deliver Together
CSPF: Beyond Response: Financing the Humanitarian–Adaptation Nexus with Public and Private Capital in Asia-Pacific
Organized by EDS19 and EDS03: Risk, Return and Reality: What GEMs Data Show About Investments in Emerging Markets
From Ideas to Impact: CGAP’s Financial Literacy Solutions Sprint
Feeding Asia: The Next Trillion-Dollar Investment Opportunity
How Central Banks Decide—Committee Decision-Making and Communication in an Era of Uncertainty
Press Briefing: Middle East and Central Asia Department
Knowledge Café - Creating a Virtuous Circle for Capital: Tools to Strengthen Tax and Mining Policy
Development Committee Ministerial Lunch
CSPF: Green Entrepreneurship for Inclusive Growth: Financing Local Solutions for Women and Youth
Building Fiscal Resilience in a Shock Prone World
CSPF: Addressing Global Inequality through Fair Taxing Rights: The Case for a Progressive UN Tax Convention
Leaders’ Speaker Series | A dialogue with Odile Renaud-Basso, President of EBRD
From Security to Prosperity: The Macroeconomic Case for Commodity Security
IMF Exhibit: Meet the Experts
African Finance Ministers Press Conference
Overflow Room - Development Committee Meeting
Development Committee Meeting
Governor Talks: Central Banking in a Changing World: Perspectives from the National Bank of Georgia
CSPF: Adapting Social Protection Systems to Digital and Green Transitions: A Forward-Looking World of Work
CSPF: What Jobs—and What Rights—Does IFI-Financed Reconstruction Deliver in FCV Contexts?
Debate on the Global Economy: Forging Resilient and Dynamic Economies for the Future
New Economy Forum Workshop: Digital-by-Design: Beyond Technology-Led Digital Reforms
Press Briefing: African Department
Knowledge Café - Mobilizing Local-Currency Capital for Infrastructure
Adapting to a Changing World: How Is the IMF Helping Countries Navigate New Pressures?
EDS24 / OEDSZ Constituency Meeting
Annual Meetings Plenary
OVERFLOW: Annual Meetings Plenary
OVERFLOW: Annual Meetings Plenary
CSPF: Trade Finance and the Energy Transition: Closing the Gap Between Volume and Impact
Civil Society Policy Forum: Debt Governance 2.0: Governing Risk Beyond the Debt Perimeter
CSPF: Does Climate Finance Reach the Vulnerable? Measuring Adaptation Outcomes in Asia-Pacific
Organized by EDS10: Jobs on the Frontlines: Driving MSME development across the FCV Spectrum
Mobilizing Private Capital for Responsible Minerals Development
Knowledge Cafe
OVERFLOW: MD’s Fireside Chat with Federal Reserve Chairman Kevin Warsh
MD’s Fireside Chat with Federal Reserve Chairman Kevin Warsh
Arab Governors Meeting with World Bank Group President
Organized by EDS05 Working Together to Make Cities Investable – Mobilizing Private Capital for Urban and Water Infrastructure.
Civil Society Policy Forum: Rethinking the Impossible Trinity: Managing Financial Openness in the Global South
IMF Exhibit: Meet the Experts
Press Briefing: Western Hemisphere Department
OVERFLOW: AI and the Global Economy: From Risk to Opportunity.
AI and the Global Economy: From Risk to Opportunity.
Small States Forum: Strengthening Private-Sector Growth to Create Jobs
Knowledge Café - Catalytic Equity: A Force Multiplier in Frontier Markets
Knowledge Café - Mining for Jobs: Building the Critical Minerals Workforce
Toronto Centre Executive Panel
Health Works: Private Capital, Public Good
Organized by EDS16: Promoting Higher Productivity through Value-Added Industrial Transformation: Mobilizing Private Capital, Innovation, and Quality Jobs Creation
IMF Exhibit: Meet the Experts
Civil Society Policy Forum: Closing the Gap: Designing and Financing Social Protection Systems for the Most Impacted, Vulnerable Groups
Knowledge Café - One Agent, Thousands of Farmers: Can Small AI Close the Advice Gap?
Deepening Domestic Capital Markets to Unlock Private Capital: High-Level Roundtable on Policy and Market Perspectives
Organized by Thailand: Financing a Resilient Green Economy
Leaders’ Speaker Series | Dr. Muhammad Al Jasser, President of IsDB
Leaders’ Speaker Series | Alexander De Croo, Administrator of UNDP
How to Unlock Private Capital for Skills in the AI Age - Human Capital Ministerial Conclave
OVERFLOW: AI & Cyber Risks
AI & Cyber Risks
Knowledge Café - The Growth Dividend of Reforms in Latin America and the Caribbean
Press Briefing: European Department
IDA Day
Knowledge Café - Building Trust, Attracting and Retaining Investment: The Role of Dispute Resolution and Prevention
Knowledge Café - Pension Fund Reforms and Investment Strategies for Domestic Investments
IMFC Press Briefing
Future of Financial Stability Assessments: Strengthening Agility, Focus, and Impact
Press Briefing: Bangkok Dialogue Notes Host Country Reflections and Contributions to the Global Dialogue
Per Jacobsson Foundation Lecture
2029 Annual Meetings Signing Ceremony
AM29 Signing Ceremony
"""
SERIES = (r"^(overflow( room)?\s*[:-]\s*|civil society policy forum:\s*:?\s*|cspf:\s*|knowledge caf[é e]\s*(-\s*)?|press briefing:\s*|"
          r"analytical corner:\s*|governor talks:\s*|leaders’ speaker series \|\s*|wbg flagship:\s*|new economy forum( workshop)?:\s*|"
          r"capacity development talk:\s*|organized by (thailand|eds\d+( and eds\d+)?):?\s*|imf exhibit:\s*|thailand special seminar:\s*)")
FAMILIES = {"finance": "financing financial financed", "investment": "investments investing investable investors", "jobs": "job", "markets": "market",
            "reform": "reforms", "risks": "risk risking", "shocks": "shock", "countries": "country", "policy": "policies policymaking", "innovation": "innovations",
            "opportunities": "opportunity", "create": "creating creation", "strengthen": "strengthening", "mobilize": "mobilizing", "unlock": "unlocking",
            "resilience": "resilient", "economy": "economies economic", "africa": "african", "adaptation": "adapting", "digital": "digitally",
            "governors": "governor", "scaling": "scale", "measuring": "measures", "transition": "transitions transitioning", "work": "works working",
            "crisis": "crises", "gap": "gaps", "tax": "taxation taxing", "governance": "governing", "impact": "impacted", "people": "peoples", "ministerial": "minister ministers"}
LEMMA = {v: k for k, vs in FAMILIES.items() for v in vs.split()}
# function words, and the words that only name the two institutions and their meetings
STOP = set("""a about across am an and are as at be between beyond by can close closing do does for from how in into is it its led make making more most
need new next no of on one or out through to together two via what when whose with would the well while age era event forum
annual bank briefing eds group imf managing director meeting meetings press wbg world civil society""".split())
MIN = 3          # smallest number of titles shown (poverty, in one title, is added)

def count_words():
    seen, distinct = set(), []
    for t in TITLES.strip().split("\n"):
        k = re.sub(r"\W", "", t.lower())
        if k not in seen:
            seen.add(k); distinct.append(t)
    n = {}
    for t in distinct:
        t = re.sub(SERIES, "", t, flags=re.I).lower().replace("’s", "").replace("'s", "")
        for w in {LEMMA.get(w, w) for w in re.findall(r"[a-z]+", t)} - STOP:
            n[w] = n.get(w, 0) + 1
    return len(distinct), sorted(((w, c) for w, c in n.items() if c >= MIN or w == "poverty"), key=lambda r: (-r[1], r[0]))

N_TITLES, WORDS = count_words()
assert N_TITLES == 174 and dict(WORDS)["poverty"] == 1
GREY = "#8A8F98"
PLACES = {"asia", "africa", "pacific", "caribbean", "bangkok"}

def plot(cw, th):
    """Place the words on an elliptical spiral around an empty centre; the largest go first and end up closest to it."""
    PAD, S = 13, 4                       # white space around a word; the search runs on a grid S times coarser
    BW, BH = cw + 400, th + 700
    im = Image.new("RGB", (BW, BH), "white"); d = ImageDraw.Draw(im); cx, cy = BW / 2, BH / 2
    taken = np.zeros((BH // S + 1, BW // S + 1), bool)
    yy, xx = np.mgrid[0:taken.shape[0], 0:taken.shape[1]] * S
    taken |= ((xx - cx) / 330) ** 2 + ((yy - cy) / 210) ** 2 < 1
    size = lambda c: int(round(52 + 11.5 * (c - 1) ** 0.8))
    ratio = 1.35
    for k, (w, c) in enumerate([r for r in WORDS if r[0] != "poverty"]):
        f = ImageFont.truetype(F_CALB, size(c)); s = "AI" if w == "ai" else w.capitalize() if w in PLACES else w
        x0, y0, x1, y1 = d.textbbox((0, 0), s, font=f); tw, h = x1 - x0, y1 - y0
        col = NAVY if c >= 10 else SKY if c >= 5 else GREY
        a = 2.399963 * k                 # golden angle: neighbours in the ranking start on different sides
        for step in range(60000):
            r = 0.16 * step ** 1.0 / 6; ang = a + step * 0.09
            x, y = cx + r * ratio * np.cos(ang) - tw / 2, cy + r * np.sin(ang) - h / 2
            i0, i1, j0, j1 = int((y - PAD) // S), int((y + h + PAD) // S) + 1, int((x - PAD) // S), int((x + tw + PAD) // S) + 1
            if i0 < 0 or j0 < 0 or i1 > taken.shape[0] or j1 > taken.shape[1] or taken[i0:i1, j0:j1].any():
                continue
            taken[i0:i1, j0:j1] = True; d.text((x - x0, y - y0), s, font=f, fill=col); break
        else:
            raise RuntimeError("no room for " + w)
    f = ImageFont.truetype(F_CALB, size(MIN)); b = d.textbbox((0, 0), "poverty", font=f)
    d.text((cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2), "poverty", font=f, fill=RED)
    b = _ink(im); im = im.crop(b)
    return im.resize((cw, int(round(im.height * cw / im.width))), Image.LANCZOS)

compose(plot, "Poverty appears once in 174 Annual Meetings event titles",
        "Words sized by the number of event titles they appear in, 2026",
        "Source: IMF Connect, calendar of the 2026 Annual Meetings of the IMF and the World Bank Group.\n"
        "Note: Words in at least three titles, plus poverty. Related forms count as one word (job and jobs). Names of event series and of the two institutions are left out.\n"
        "Read more: movingfrontiers.substack.com",
        os.path.join(HERE, NAME + ".png"))
write_csv(os.path.join(HERE, NAME + ".csv"), ["word", "event_titles"], WORDS)
