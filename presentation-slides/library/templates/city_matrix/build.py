"""Region matrix: seven places side by side on one grid, from hard numbers at the top through short words in the middle to price bands and one
bold remark at the foot. The one idea: each place is a column that can be read from top to bottom, and tinted columns keep the eye in lane."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "tool", "kits")]
from av_slides import *

CONTENT = {
    "title": "Seven Coast Towns Compared for the Next Hotel (2/2)", "sub": "West Bay has the guests and too few good rooms, so it comes first", "no": 16, "report": "Hotels and Travel | Where the Guests Go",
    "source": "Source: add source | (1) Hotels with more than ten rooms (2) Beaches with a lifeguard in the summer, 18 in total",
    "corner": "Town", "places": ["West Bay", "Old Harbour", "Pine Coast", "Salt Lakes", "River Mouth", "High Cliffs", "Fish Island"],
    "blocks": [{"rows": [("Guests a Year (000)", ["540", "910", "320", "275", "460", "380", "145"]), ("Nights per Visit", ["3.1", "1.8", "5.2", "4.4", "2.6", "3.7", "6.0"]), ("Share in Summer (%)", ["61%", "38%", "74%", "55%", "49%", "68%", "82%"]), ("New Rooms in 2026", ["25", "340", "60", "-", "95", "40", "-"])]},
               {"rows": [("Hotels^(1)^", ["48", "77", "31", "19", "36", "28", "8"]), ("Beaches^(2)^", ["4", "1", "6", "-", "2", "-", "5"])]},
               {"rows": [("Strengths", ["The ferry brings new guests every two hours", "Museums fill the rooms on rainy days too", "Families come back to the same beach every year", "Warm salt baths bring guests in the winter", "Cheap trains from two large cities stop here", "Walkers love the paths and stay for long weekends", "Quiet, with no cars, and fish straight from the boat"]),
                         ("Weak Points", ["All car parks are full by ten on a summer morning", "Guests stay for one night and eat somewhere else", "Hotel staff have no work from October to April", "The airport is three hours away by bus, and the last bus leaves at five", "The river smells when the summer is dry", "The paths close as soon as the wind is strong", "In a storm no boat sails, and guests are stuck"])]},
               {"group": "Price\n(Rs 000\na night)", "rows": [("Single", ["3.2 to 4.1", "4.0 to 5.6", "2.4 to 3.0", "2.8 to 3.9", "3.0 to 3.8", "2.6 to 3.4", "2.1 to 2.7"]), ("Double", ["4.5 to 6.0", "5.8 to 8.2", "3.4 to 4.6", "4.0 to 5.5", "4.2 to 5.4", "3.8 to 5.0", "3.0 to 3.9"]),
                                                                    ("Family", ["6.8 to 8.5", "8.0 to 11.0", "5.2 to 6.8", "5.9 to 7.6", "6.1 to 7.8", "5.5 to 7.1", "4.4 to 5.6"]), ("Suite", ["11 to 15", "14 to 22", "8 to 11", "10 to 14", "9 to 13", "9 to 12", "-"])]},
               {"foot": True, "rows": [("Our View", ["Buy the old post office and open 60 rooms there", "It has enough hotels, so we should stay away", "Open from May to September with a small team", "Build the bath house first and the rooms later", "A good place for meetings during the week", "A simple lodge with 30 beds would do well here", "Too small for us, but a fine day trip for guests"])]}]}
ALT = dict(CONTENT, title="Five Regions Compared for the Next Ten Clinics", sub="The river delta offers the best mix of need, staff and rent for the first two sites", report="Health Services | Where to Open Next", no=17, corner="Region",
           source="Source: add source | (1) Within thirty minutes by car (2) Sites that already carry our name", places=["River Delta", "North Plain", "Lake Region", "Central Hills", "East Coast"],
           blocks=[{"rows": [("People (Mn)", ["4.8", "6.1", "2.8", "2.2", "3.4"]), ("People Over 60 (%)", ["14.2%", "11.5%", "16.8%", "15.1%", "12.7%"]), ("Clinics per 100,000 People", ["3.1", "5.8", "4.4", "3.9", "6.2"])]},
                   {"rows": [("Doctors^(1)^", ["1,450", "2,300", "780", "520", "1,260"]), ("Our Sites^(2)^", ["2", "4", "1", "-", "-"])]},
                   {"rows": [("Who is There", ["Two old hospitals and few small clinics", "Many chains, and four opened last year", "One strong local group that owns its sites", "Few sites, and most of them are state run", "Crowded city centre with space in the suburbs"]), ("What is Missing", ["Long waits for scans and small operations", "High use, but patients change clinic often", "Older people who need regular visits", "Patients travel two hours for a scan", "Young families who look for short visits"])]},
                   {"group": "Rent\n(Rs per\nsq ft)", "rows": [("City centre", ["95 to 120", "140 to 180", "85 to 110", "60 to 80", "150 to 190"]), ("Main road", ["70 to 90", "100 to 130", "65 to 80", "45 to 60", "110 to 140"]), ("Suburb", ["50 to 65", "75 to 95", "45 to 60", "35 to 45", "80 to 100"])]},
                   {"foot": True, "rows": [("Next Step", ["First choice for two sites this year", "Add beds to the sites we already have", "Buy or partner with the local group", "Open one scan centre and watch it", "Wait until rents in the suburbs settle"])]}])
STRESS = dict(CONTENT, title="Eight places and longer words test how much this matrix can hold", source=CONTENT["source"].replace("18 in total", "21 in total"), places=CONTENT["places"] + ["Moor End"],
              blocks=[dict(b, rows=[(n, v + [{"Guests a Year (000)": "90", "Nights per Visit": "2.2", "Share in Summer (%)": "41%", "New Rooms in 2026": "15", "Hotels^(1)^": "5", "Beaches^(2)^": "3", "Strengths": "A dark sky brings people who watch the stars",
                      "Weak Points": "There is one road in, and it floods twice a year", "Our View": "Look at it again after the new road is open", "Single": "1.8 to 2.4", "Double": "2.6 to 3.3", "Family": "3.9 to 4.8", "Suite": "-"}.get(n, "3.0 to 4.0")]) for n, v in b["rows"]]) for b in CONTENT["blocks"]])

NOTES = ("places: 4 to 8. blocks: any order, each a list of rows. Short values set a low row, words make a taller one. group: a label that spans the rows of its block on the left. "
         "foot: the closing row, bold and tinted. Words up to 75 letters with 7 places, 60 with 8.")


def draw(s, c):
    g = Stage(s)
    page_glow(g, c, c["no"])
    n = len(c["places"])
    x0, lab, x1 = 39, 188, 1362
    w = (x1 - x0 - lab) / n
    pt = 11.5 if n <= 7 else 10.5
    def rh(b, r):
        big = max(g.height(t, pt, w - 9, .97, bold=b.get("foot", False)) for t in r[1])
        return big + 9 if big > 25 else 0
    fixed = sum(rh(b, r) for b in c["blocks"] for r in b["rows"])
    small = sum(1 for b in c["blocks"] for r in b["rows"] if not rh(b, r))
    gaps = 16 * sum(1 for b in c["blocks"][1:3])
    y1 = 682
    low = min(38, (y1 - 163.5 - fixed - gaps) / max(1, small))
    slack = max(0, y1 - 163.5 - fixed - gaps - small * low) / max(1, sum(1 for b in c["blocks"] for r in b["rows"] if rh(b, r)))
    glow_head(g, x0, 134, lab - 1.5, 29.5)
    g.text(x0 + 5, 134, lab - 10, 29, c["corner"], 12.5, WHITE, True, anchor="m", name="Corner words")
    for k, t in enumerate(c["places"]):
        glow_head(g, x0 + lab + k * w, 134, w - (1.5 if k < n - 1 else 0), 29.5)
        g.text(x0 + lab + k * w, 134, w - 1.5, 29, t, 12.5, WHITE, True, "c", "m", name="Place name")
    y = 163.5
    for bi, b in enumerate(c["blocks"]):
        if bi in (1, 2):
            g.rect(x0, y, x1 - x0, 16, fill=WHITE, line="C9D1DA", lw=.7, name="Gap row")
            y += 16
        foot = b.get("foot")
        top = y
        hs = [rh(b, r) + slack if rh(b, r) else low for r in b["rows"]]
        H = sum(hs)
        g.rect(x0, y, lab - 1.5, H, fill="C3D3F3" if foot else "CBDCF6", name="Label column")
        for k in range(n):
            f = "C3D3F3" if foot else "E3EDF9" if k % 2 == 0 else WHITE if k % 4 == 3 else "F8FAFC"
            g.rect(x0 + lab + k * w, y, w - (1.5 if k < n - 1 else 0), H, fill=f, name="Place column")
        lx = x0 + 68 if b.get("group") else x0
        if b.get("group"):
            g.text(x0 + 5, y, 62, H, b["group"], 11, "1B2530", True, anchor="m", gap=.97, name="Group label")
        for i, (r, h) in enumerate(zip(b["rows"], hs)):
            if i:
                g.line(lx, y, x1, y, "A9B6C6", .7, dash="sysDash" if b.get("group") else None, name="Row rule")
            g.text(lx + 5, y, (lab - 9) if lx == x0 else lab - 74, h, r[0], 11 if lx == x0 else 10.5, "1B2530", True, anchor="m", gap=.95, name="Row label")
            for k, t in enumerate(r[1]):
                g.text(x0 + lab + k * w + 5, y, w - 11.5, h, t, pt if b.get("group") else 12 if len(t) < 9 else pt, "22282F", bool(foot), "c", "m", gap=.97, name="Cell words")
            y += h
        g.line(x0, top, x1, top, "8E99A6" if b.get("group") or foot else "C9D1DA", .8, name="Block rule")
    g.line(x0, y, x1, y, "A9B6C6", .8, name="Block rule")


make("city_matrix", draw, [CONTENT, ALT, STRESS], os.path.dirname(os.path.abspath(__file__)), NOTES)
