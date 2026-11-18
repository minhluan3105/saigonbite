"""Source of every diagram in TeamXX_BRS_SRS_for_SaigonBite (Part 2 / Sprint 1).

Run:  python3 build_diagrams.py   -> ../diagrams/<name>.svg (+ .png via render.sh)
Each diagram carries its author ID. Drafts were produced with AI assistance
(Claude) and reviewed by the author; see Appendix 5 of the report.
"""
import os
from uml import SVG, sequence, classes, states, activity, usecases, wrap, FILL, FILL2, INK, GREY

OUT = os.path.join(os.path.dirname(__file__), "..", "diagrams")
os.makedirs(OUT, exist_ok=True)

LUAN = "Author: 523V0010 (Võ Minh Luân) · AI-assisted draft, reviewed by author"
DUY = "UC owner: 523K0036 (Nguyễn Khánh Duy) · drafted by 523V0010 · AI-assisted"
TEAM = "Team 09 · prepared by 523V0010 · AI-assisted draft"

DIAGRAMS = {}


def save(name, g):
    DIAGRAMS[name] = g
    with open(os.path.join(OUT, name + ".svg"), "w") as f:
        f.write(g.render())


# =============================================================== Section I
def org_chart():
    g = SVG(1200, 520, "Figure 1.2a — SaigonBite stakeholder chart and project team", TEAM)

    def box(x, y, w, title, sub, fill=FILL, dash=None):
        g.rect(x, y, w, 52, fill=fill, rx=6, dash=dash)
        g.text(x + w / 2, y + 21, title, 12, "middle", "bold")
        g.text(x + w / 2, y + 39, sub, 10.5, "middle", color="#4b5563")
        return (x + w / 2, y, y + 52)

    def link(a, b):
        g.poly([(a[0], a[2]), (a[0], (a[2] + b[1]) / 2), (b[0], (a[2] + b[1]) / 2), (b[0], b[1])])

    g.text(20, 58, "Client organisation (SaigonBite)", 12.5, weight="bold", color="#1f3a5f")
    own = box(330, 70, 240, "Owner / Executive", "growth, opening new hubs", FILL2)
    ops = box(40, 170, 210, "Operations manager", "reads reports (UC16)")
    it = box(280, 170, 200, "Administrator", "catalogue, hubs (UC14)")
    off = box(510, 170, 190, "Office staff", "complaints, refunds")
    for b in (ops, it, off):
        link(own, b)
    hm = box(40, 270, 210, "Hub manager (×n hubs)", "capacity, busy hub")
    link(ops, hm)
    ks = box(40, 370, 210, "Kitchen staff", "confirm/reject (UC7)")
    link(hm, ks)
    sh = box(280, 370, 200, "Shipper (partner fleet)", "pick up, deliver, cash", dash="5,3")
    link(hm, sh)
    g.text(20, 470, "External", 12.5, weight="bold", color="#1f3a5f")
    box(110, 450, 200, "Local customer", "VN phone, cash / e-wallet")
    box(330, 450, 200, "Foreign tourist", "passport, intl card, hotel")
    box(550, 450, 170, "Payment provider", "simulated (AS-04)", dash="5,3")
    # project team
    g.rect(760, 50, 420, 390, fill="#fbfcfe", stroke="#9aa4ae")
    g.text(775, 74, "Project organisation (Scrum, Sprint 1)", 12.5, weight="bold", color="#1f3a5f")
    po = box(830, 90, 280, "Product Owner — lecturer", "client voice, Client Q&A, feedback", FILL2)
    sm = box(790, 200, 175, "Võ Minh Luân", "523V0010 · Scrum Master S1")
    dv = box(985, 200, 175, "Nguyễn Khánh Duy", "523K0036 · Dev team")
    link(po, sm)
    link(po, dv)
    g.text(800, 290, "Luân: UC3 Place an order, UC7 Confirm/reject;", 11)
    g.text(800, 307, "Order state machine; report integration.", 11)
    g.text(800, 331, "Duy: UC14 Manage brands and menu items,", 11)
    g.text(800, 348, "UC16 Management reports; menu item lifecycle.", 11)
    g.text(800, 372, "Scrum Master rotates: S2 = Duy, S3 = Luân.", 11, style="italic")
    g.text(800, 396, "Dashed boxes: outside the system we build.", 10.5, style="italic", color="#4b5563")
    save("i_org_chart", g)


def gantt():
    W = 1200
    g = SVG(W, 430, "Figure 1.2b — Gantt chart: six iterations in three sprints (revised 18 Nov 2026)", TEAM)
    from datetime import date
    d0, d1 = date(2026, 10, 26), date(2026, 12, 13)
    span = (d1 - d0).days
    x0, x1 = 300, W - 20

    def X(d):
        return x0 + (x1 - x0) * (d - d0).days / span
    # weeks
    from datetime import timedelta
    d = d0
    while d <= d1:
        g.line(X(d), 44, X(d), 400, color="#d5dbe1", sw=1)
        g.text(X(d) + 3, 56, d.strftime("%d/%m"), 10, color="#4b5563")
        d += timedelta(days=7)
    rows = [
        ("Sprint 1 (Part 2): understand + design", date(2026, 10, 26), date(2026, 11, 18), "#9ec5e8", True),
        ("  I1 Foundation, backlog, domain model", date(2026, 10, 26), date(2026, 11, 8), "#d6e6f5", False),
        ("  I2 Analysis + design UC3, UC7, UC14, UC16", date(2026, 11, 9), date(2026, 11, 18), "#d6e6f5", False),
        ("Part 2 submission (report I–III, pptx, log)", date(2026, 11, 18), date(2026, 11, 18), "#c0392b", False),
        ("Sprint review (online)", date(2026, 11, 23), date(2026, 11, 23), "#c0392b", False),
        ("Sprint 2 (Part 3): build, test, deploy", date(2026, 11, 19), date(2026, 11, 29), "#a8d5a2", True),
        ("  I3 Build UC3 + UC7 (Order lifecycle)", date(2026, 11, 19), date(2026, 11, 24), "#d9eed6", False),
        ("  I4 Build UC14 + UC16, tests, release", date(2026, 11, 25), date(2026, 11, 29), "#d9eed6", False),
        ("Sprint 3 (Final): integrate + present", date(2026, 11, 30), date(2026, 12, 7), "#f3c98b", True),
        ("  I5 Integrate, UI in Figma, feedback", date(2026, 11, 30), date(2026, 12, 4), "#fbe6c6", False),
        ("  I6 Final report + 15-min video", date(2026, 12, 5), date(2026, 12, 7), "#fbe6c6", False),
    ]
    y = 74
    for lab, a, b, col, bold in rows:
        g.text(20, y + 14, lab, 11.5, weight="bold" if bold else "normal")
        if a == b:
            cx = X(a) + 6
            g.add(f'<path d="M{cx},{y+2} l8,8 l-8,8 l-8,-8 z" fill="{col}"/>')
            g.text(cx + 12, y + 14, a.strftime("%d/%m"), 10.5, color=col)
        else:
            g.rect(X(a), y + 3, max(X(b + timedelta(days=1)) - X(a), 4), 16, fill=col, stroke="#7b8794", rx=3)
        y += 28
    g.text(20, 410, "Dates from the lecturer's mail of 3 Nov 2026 and the eLearning schedule (Part 3 due 29 Nov, final due 7 Dec). "
           "Sprint 1 slipped: most analysis/design was compressed into 16–18 Nov (see retrospective).",
           10.5, style="italic", color="#4b5563")
    save("i_gantt", g)


def business_flow():
    lanes = ["SaigonBite business process — order to settlement"]
    W = 900
    n = {
        "s": dict(lane=0, y=80, kind="start"),
        "a0": dict(lane=0, y=125, label="Admin maintains hubs, brands, menus, vouchers"),
        "a1": dict(lane=0, y=185, label="Customer browses a hub's available menu"),
        "a2": dict(lane=0, y=245, label="Customer places a priced order (voucher, payment)"),
        "d0": dict(lane=0, y=305, kind="decision", label="hub busy?"),
        "b0": dict(lane=0, y=305, dx=270, label="Steer customer to a quieter hub", w=200),
        "a3": dict(lane=0, y=365, label="Kitchen confirms or rejects the order"),
        "d1": dict(lane=0, y=425, kind="decision", label="confirmed?"),
        "b1": dict(lane=0, y=425, dx=270, label="Order rejected; refund if paid online", w=200),
        "a4": dict(lane=0, y=485, label="Kitchen prepares, marks ready"),
        "a5": dict(lane=0, y=545, label="Shipper picks up and delivers", dashed=True),
        "d2": dict(lane=0, y=605, kind="decision", label="delivered?"),
        "b2": dict(lane=0, y=605, dx=270, label="Failure reported; order fails", w=200, dashed=True),
        "a6": dict(lane=0, y=665, label="Payment settled (online or cash), receipt"),
        "a7": dict(lane=0, y=725, label="Customer rates, or complains → refund decision", dashed=True),
        "a8": dict(lane=0, y=785, label="Manager reviews sales and hub workload reports"),
        "e": dict(lane=0, y=840, kind="end"),
        "e2": dict(lane=0, y=840, dx=270, kind="end"),
    }
    e = [("s", "a0"), ("a0", "a1"), ("a1", "a2"), ("a2", "d0"), ("d0", "b0", "[yes]"),
         ("b0", "a1", "", [(10 + 450 + 270, 185)]),
         ("d0", "a3", "[no]"), ("a3", "d1"), ("d1", "b1", "[no]"), ("d1", "a4", "[yes]"), ("a4", "a5"),
         ("a5", "d2"), ("d2", "b2", "[no]"), ("d2", "a6", "[yes]"), ("a6", "a7"), ("a7", "a8"), ("a8", "e"),
         ("b1", "e2", "", [(730, 470), (790, 470), (790, 840)]), ("b2", "e2")]
    g = activity("Figure 1.5 — Business process flowchart (dashed = modelled, not built by Team 09)", TEAM,
                 lanes, n, e, W, 880, legend=None)
    save("i_business_flow", g)


def swimlane():
    lanes = ["Customer", "OFDH Platform", "Kitchen staff", "Shipper", "Office / Manager"]
    W = 1300
    n = {
        "s": dict(lane=0, y=90, kind="start"),
        "c1": dict(lane=0, y=140, label="Browse hubs, brands, menus"),
        "c2": dict(lane=0, y=210, label="Place order: items, address, voucher, payment"),
        "p1": dict(lane=1, y=210, label="Price order; check hub load"),
        "pd": dict(lane=1, y=280, kind="decision", label="hub busy?"),
        "p1b": dict(lane=0, y=280, label="See quieter hubs suggested"),
        "p2": dict(lane=1, y=350, label="Create order (PLACED), notify hub"),
        "k1": dict(lane=2, y=350, label="Confirm or reject order"),
        "kd": dict(lane=2, y=420, kind="decision", label="accepted?"),
        "p3": dict(lane=1, y=420, label="Record rejection; refund if paid"),
        "k2": dict(lane=2, y=490, label="Prepare; mark ready; update availability"),
        "h1": dict(lane=3, y=560, label="Pick up and deliver", dashed=True),
        "hd": dict(lane=3, y=630, kind="decision", label="ok?"),
        "h2": dict(lane=3, y=700, label="Collect cash / report failure", dashed=True),
        "p4": dict(lane=1, y=700, label="Settle payment; issue receipt"),
        "c3": dict(lane=0, y=770, label="Receive order; rate or complain"),
        "o1": dict(lane=4, y=770, label="Decide refund (complaint)", dashed=True),
        "o2": dict(lane=4, y=850, label="View sales and hub workload reports"),
        "e": dict(lane=4, y=910, kind="end"),
        "e1": dict(lane=1, y=490, dx=-90, kind="end"),
    }
    e = [("s", "c1"), ("c1", "c2"), ("c2", "p1"), ("p1", "pd"), ("pd", "p1b", "[yes]"),
         ("p1b", "c1", "", [(10 + 0.5 * 258 - 110, 280), (10 + 0.5 * 258 - 110, 140)]),
         ("pd", "p2", "[no]"), ("p2", "k1"), ("k1", "kd"), ("kd", "p3", "[no]"), ("p3", "e1"),
         ("kd", "k2", "[yes]"), ("k2", "h1"), ("h1", "hd"), ("hd", "h2", "[no]", None), ("hd", "p4", "[yes]", [(10 + 1.5 * 258 + 60, 630)]),
         ("h2", "p4"), ("p4", "c3"), ("c3", "o1"), ("o1", "o2"), ("o2", "e")]
    g = activity("Figure 1.6 — Swim-lane activity diagram of the SaigonBite business process", TEAM,
                 lanes, n, e, W, 960, lane_w=256,
                 legend=None)
    save("i_swimlane", g)


# =============================================================== Section II
def use_case_diagram():
    actors = {
        "cust": ("Customer", 60, 250), "loc": ("Local\ncustomer", 30, 470), "tour": ("Tourist", 120, 470),
        "kit": ("Kitchen\nstaff", 60, 640),
        "adm": ("Administrator", 1130, 40), "man": ("Manager", 1130, 610), "pay": ("«system»\nPayment\nservice", 1130, 420),
    }
    ucs = {
        "u3": ("UC3 Place an order\n523V0010", 470, 230, 230, True),
        "u7": ("UC7 Confirm or reject\nan incoming order · 523V0010", 470, 660, 270, True),
        "u14": ("UC14 Manage brands\nand menu items · 523K0036", 820, 160, 250, True),
        "u16": ("UC16 Produce management\nreports · 523K0036", 820, 560, 260, True),
        "vou": ("Apply voucher", 330, 120, 150),
        "pr": ("Price order", 620, 330, 140),
        "u1": ("UC1 Register, manage\naddresses (support)", 300, 380, 200),
        "u5": ("UC5 Cancel order\n(support)", 300, 520, 170),
        "u9": ("UC9 Manage item\navailability (support)", 690, 760, 210),
        "u13": ("UC13 Manage hubs\n(support)", 830, 275, 170),
        "u15": ("UC15 Manage vouchers\n(support)", 980, 60, 190),
        "u8": ("UC8 Prepare, mark\nready (support)", 470, 790, 180),
        "u17": ("Manage staff accounts\n(support)", 980, 335, 190),
    }
    links = [("cust", "u3", "assoc"), ("cust", "u1", "assoc"), ("cust", "u5", "assoc"),
             ("loc", "cust", "gen"), ("tour", "cust", "gen"),
             ("vou", "u3", "extend"), ("u3", "pr", "include"),
             ("kit", "u7", "assoc"), ("kit", "u9", "assoc"), ("kit", "u8", "assoc"),
             ("adm", "u14", "assoc"), ("adm", "u13", "assoc"), ("adm", "u15", "assoc"), ("adm", "u17", "assoc"),
             ("man", "u16", "assoc"), ("u3", "pay", "assoc")]
    g = usecases("Figure 2.1.6 — Use case diagram: four main use cases (bold) and supporting use cases", TEAM,
                 actors, ucs, links, (180, 30, 920, 830, "OFDH Platform — SaigonBite"), 1220, 880,
                 legend=["Supporting use cases are built only to close the CRUD matrix (2.3). "
                         "Shipper and Office staff use cases are outside our subsystem (see 2.1.4)."])
    save("ii_use_case_diagram", g)


def domain_model():
    C = {
        "da": dict(name="DeliveryAddress", pos=(20, 50), attrs=["label", "addressLine", "district", "latitude", "longitude",
                                                            "addressType {home, office, hotel}", "hotelName [0..1]"]),
        "voucher": dict(name="Voucher", pos=(600, 50), attrs=["code {unique}", "percentOff", "maxDiscount", "minOrderValue",
                                                         "validFrom", "validTo", "status"]),
        "osc": dict(name="OrderStatusChange", pos=(930, 50), attrs=["fromStatus", "toStatus", "changedAt", "changedBy", "reason [0..1]"]),
        "cust": dict(name="Customer", abstract=True, pos=(250, 230), attrs=["customerId", "fullName", "email", "preferredLanguage {vi, en}", "createdAt"]),
        "loc": dict(name="LocalCustomer", pos=(20, 460), attrs=["phoneVN {unique}"]),
        "tour": dict(name="Tourist", pos=(250, 460), attrs=["passportNo", "nationality"]),
        "order": dict(name="Order", pos=(590, 270), attrs=["orderNo {unique}", "placedAt", "status", "deliveryAddressText", "distanceKm",
                                                       "subtotal", "deliveryFee", "surcharge", "quietHubDiscount", "voucherDiscount",
                                                       "total", "paymentMethod", "rejectReason [0..1]"]),
        "line": dict(name="OrderLine", pos=(620, 600), attrs=["quantity", "unitPrice", "lineTotal", "note [0..1]"]),
        "pay": dict(name="Payment", abstract=True, pos=(1000, 560), attrs=["paymentNo", "amount", "status", "paidAt [0..1]"]),
        "onl": dict(name="OnlinePayment", pos=(900, 780), attrs=["provider", "method {VN wallet, intl card}", "transactionRef"]),
        "cash": dict(name="CashPayment", pos=(1180, 780), attrs=["collectedBy", "collectedAt"]),
        "staff": dict(name="Staff", abstract=True, pos=(1360, 40), attrs=["staffId", "fullName", "username", "status"]),
        "ks": dict(name="KitchenStaff", pos=(1240, 250), attrs=["shiftRole"]),
        "adm": dict(name="Administrator", pos=(1390, 250), attrs=["—"]),
        "man": dict(name="Manager", pos=(1530, 250), attrs=["reportScope"]),
        "hub": dict(name="Hub", pos=(250, 790), attrs=["hubCode", "name", "district", "address", "capacityUnits",
                                                   "busyThreshold", "status"]),
        "brand": dict(name="Brand", pos=(20, 640), attrs=["brandCode", "name", "cuisine", "status"]),
        "item": dict(name="MenuItem", pos=(640, 820), attrs=["itemCode", "name", "nameEn", "description", "basePrice", "status"]),
        "hmi": dict(name="HubMenuItem", pos=(430, 990), attrs=["isAvailable", "priceOverride [0..1]", "updatedAt"]),
    }
    R = [
        ("loc", "cust", "gen"), ("tour", "cust", "gen"),
        ("da", "cust", "comp", "", "0..*", "1"),
        ("cust", "order", "assoc", "places", "1", "0..*"),
        ("voucher", "order", "assoc", "applied to", "0..1", "0..*"),
        ("osc", "order", "comp", "history", "1..*", "1"),
        ("line", "order", "comp", "", "1..*", "1"),
        ("line", "item", "assoc", "of", "0..*", "1"),
        ("order", "pay", "assoc", "settled by", "1", "0..1"),
        ("onl", "pay", "gen"), ("cash", "pay", "gen"),
        ("ks", "staff", "gen"), ("adm", "staff", "gen"), ("man", "staff", "gen"),
        ("order", "hub", "assoc", "cooked at", "0..*", "1"),
        ("brand", "hub", "assoc", "offered at", "1..*", "1..*"),
        ("item", "brand", "comp", "", "1..*", "1"),
        ("hub", "item", "assoc", "sells", "0..*", "0..*"),
        ("hub|item", "hmi", "assoc_class"),
        ("ks", "order", "assoc", "confirms / rejects", "0..1", "0..*", [(1250, 430), (900, 430)]),
        ("ks", "hub", "assoc", "works at", "1..*", "1", [(1430, 330), (1600, 330), (1600, 1150), (330, 1150)]),
    ]
    g = classes("Figure 2.1.7 — Domain model class diagram (persistent classes of the OFDH subsystem)", LUAN, C, R, 1700, 1190,
                legend=["Order keeps a text snapshot of the delivery address, so later edits of DeliveryAddress do not change past orders (AS-15).",
                        "HubMenuItem is an association class: availability and price are per hub. Generalization: Customer, Payment, Staff. Whole-part: Order◆OrderLine, Brand◆MenuItem, Customer◆DeliveryAddress."])
    save("ii_domain_model", g)


# ---- UC3 ------------------------------------------------------------
def uc3():
    lanes = ["Customer", "OFDH System", "Payment service"]
    L = 330
    n = {
        "s": dict(lane=0, y=85, kind="start"),
        "a1": dict(lane=0, y=130, label="Choose hub and brand"),
        "a2": dict(lane=1, y=130, label="Show items available at this hub"),
        "a3": dict(lane=0, y=195, label="Add items and quantities to cart"),
        "a4": dict(lane=0, y=260, label="Enter or pick delivery address"),
        "a5": dict(lane=1, y=260, label="Compute distance and delivery fee"),
        "d1": dict(lane=1, y=325, kind="decision", label="≤ 10 km?"),
        "x1": dict(lane=1, y=325, dx=125, label="Tell: outside area", w=120),
        "a6": dict(lane=0, y=390, label="Enter voucher code (optional)"),
        "a7": dict(lane=1, y=390, label="Validate voucher; apply hub incentive or surcharge"),
        "a8": dict(lane=1, y=455, label="Show full price breakdown"),
        "a9": dict(lane=0, y=455, label="Choose payment method; confirm"),
        "d2": dict(lane=1, y=525, kind="decision", label="hub busy?"),
        "x2": dict(lane=1, y=525, dx=125, label="Suggest quieter hubs", w=120),
        "a10": dict(lane=1, y=595, label="Create order PLACED with lines"),
        "d3": dict(lane=1, y=660, kind="decision", label="online?"),
        "a11": dict(lane=2, y=660, label="Authorize amount"),
        "d4": dict(lane=2, y=725, kind="decision", label="approved?"),
        "x4": dict(lane=1, y=760, dx=120, label="Cancel order; ask for other method", w=130),
        "a12": dict(lane=1, y=820, label="Notify hub; show order number and ETA"),
        "a13": dict(lane=0, y=820, label="See confirmation"),
        "e": dict(lane=0, y=880, kind="end"),
    }
    cx = lambda lane, dx=0: 10 + (lane + 0.5) * L + dx
    e = [("s", "a1"), ("a1", "a2"), ("a2", "a3", "", [(cx(1), 195)]), ("a3", "a4"), ("a4", "a5"), ("a5", "d1"),
         ("d1", "x1", "[no]"), ("x1", "a4", "", [(cx(1, 125), 240), (cx(0) + 60, 240)]),
         ("d1", "a6", "[yes]", [(cx(1), 355), (cx(0), 355)]), ("a6", "a7"), ("a7", "a8"), ("a8", "a9"),
         ("a9", "d2", "", [(cx(0), 525)]), ("d2", "x2", "[yes]"), ("x2", "a1", "", [(cx(1, 125), 110), (cx(0) + 80, 110)]),
         ("d2", "a10", "[no]"), ("a10", "d3"), ("d3", "a11", "[yes]"), ("a11", "d4"),
         ("d4", "x4", "[no]", [(cx(2), 760)]), ("x4", "a9", "", [(cx(1, 120), 480), (cx(0) + 100, 480)]),
         ("d4", "a12", "[yes]", [(cx(2, 60), 725), (cx(2, 60), 820)]),
         ("d3", "a12", "[no: cash]"), ("a12", "a13"), ("a13", "e")]
    save("uc3_activity", activity("Figure 2.2.1-ii — Activity diagram: UC3 Place an order", LUAN, lanes, n, e, 1010, 920, lane_w=L))

    P = [("c", "Customer"), ("s", ":System"), ("p", "Payment service")]
    S = [("msg", "c", "s", "selectHub(hubId, brandId)"), ("ret", "s", "c", "available menu items"),
         ("frame", "loop", "for each item wanted"), ("msg", "c", "s", "addItem(menuItemId, quantity)"),
         ("ret", "s", "c", "cart lines, subtotal"), ("end",),
         ("msg", "c", "s", "enterDeliveryAddress(address)"), ("ret", "s", "c", "distanceKm, deliveryFee"),
         ("frame", "opt", "customer has a voucher"), ("msg", "c", "s", "applyVoucher(code)"),
         ("ret", "s", "c", "voucherDiscount or reason refused"), ("end",),
         ("msg", "c", "s", "choosePayment(method)"),
         ("ret", "s", "c", "breakdown: subtotal, fee, surcharge, discounts, total"),
         ("msg", "c", "s", "confirmOrder()"),
         ("frame", "alt", "hub load ≥ busy threshold"), ("ret", "s", "c", "hubBusy, quieter hubs"),
         ("else", "hub accepts orders"),
         ("frame", "opt", "method is online"), ("msg", "s", "p", "authorize(amount, method)"), ("ret", "p", "s", "authRef / declined"), ("end",),
         ("ret", "s", "c", "orderNo, status = PLACED, ETA"), ("end",)]
    save("uc3_ssd", sequence("Figure 2.2.1-iii — System sequence diagram: UC3 Place an order", LUAN, P, S, width=820,
                             actor_kinds={"c": "actor", "p": "actor"}))

    N = {
        "i": dict(kind="init", pos=(60, 150)),
        "placed": dict(label="PLACED", pos=(220, 150), sub=["entry / reserve hub capacity"], w=200),
        "conf": dict(label="CONFIRMED", pos=(500, 150), w=150),
        "prep": dict(label="PREPARING", pos=(760, 150), w=150),
        "ready": dict(label="READY", pos=(1000, 150), sub=["entry / release capacity"], w=190),
        "deliv": dict(label="DELIVERING", pos=(1000, 360), w=160),
        "done": dict(label="DELIVERED", pos=(760, 360), sub=["entry / settle payment,", "issue receipt"], w=170),
        "fail": dict(label="FAILED", pos=(1000, 540), sub=["entry / log reason"], w=160),
        "rej": dict(label="REJECTED", pos=(220, 380), sub=["entry / refund if paid", "online; notify customer"], w=200),
        "canc": dict(label="CANCELLED", pos=(500, 380), sub=["entry / refund if paid"], w=170),
        "f1": dict(kind="final", pos=(220, 530)), "f2": dict(kind="final", pos=(500, 530)),
        "f3": dict(kind="final", pos=(760, 530)), "f4": dict(kind="final", pos=(1180, 540)),
    }
    T = [("i", "placed", "confirmOrder() [priced,\nhub not busy]", None, (140, 108)),
         ("placed", "conf", "confirm(estPrep)\n[kitchen]", None, (395, 128)),
         ("conf", "prep", "startPreparing()", None, (630, 140)),
         ("prep", "ready", "markReady()", None, (880, 140)),
         ("ready", "deliv", "pickUp() [shipper]", None, (1075, 260)),
         ("deliv", "done", "confirmDelivery()\n/ collect cash if COD", None, (880, 330)),
         ("deliv", "fail", "reportFailure(reason)", None, (1080, 455)),
         ("placed", "rej", "reject(reason) [kitchen]", None, (160, 280)),
         ("placed", "canc", "cancel() [customer]", None, (395, 255)),
         ("conf", "canc", "cancel()\n[customer, before\npreparing]", None, (565, 260)),
         ("rej", "f1", ""), ("canc", "f2", ""), ("done", "f3", ""), ("fail", "f4", "")]
    save("uc3_state", states("Figure 2.2.1-iv — State machine diagram: Order (shared by UC3 and UC7)", LUAN, N, T, 1240, 600,
                             legend=["Post-condition of UC3 = Order in PLACED. AS-08: customer may cancel only in PLACED or CONFIRMED."]))


# ---- UC7 ------------------------------------------------------------
def uc7():
    lanes = ["Kitchen staff", "OFDH System"]
    L = 400
    cx = lambda lane, dx=0: 10 + (lane + 0.5) * L + dx
    n = {
        "s": dict(lane=1, y=85, kind="start"),
        "a1": dict(lane=1, y=130, label="New order PLACED appears in hub queue; alert"),
        "a2": dict(lane=0, y=195, label="Open the oldest incoming order"),
        "a3": dict(lane=1, y=195, label="Show lines, notes, availability, order age"),
        "d1": dict(lane=0, y=265, kind="decision", label="can cook all items?"),
        "a4": dict(lane=0, y=335, label="Enter estimated prep time; confirm"),
        "a5": dict(lane=1, y=335, label="Check transition PLACED→CONFIRMED; save; log change"),
        "a6": dict(lane=1, y=405, label="Notify customer: confirmed, ETA"),
        "b1": dict(lane=0, y=480, label="Choose reject reason"),
        "d2": dict(lane=0, y=545, kind="decision", label="item sold out?"),
        "b2": dict(lane=0, y=610, label="Mark item unavailable at hub"),
        "b3": dict(lane=1, y=610, label="Hide item from menu at this hub"),
        "b4": dict(lane=1, y=680, label="Set REJECTED + reason; log change"),
        "d3": dict(lane=1, y=745, kind="decision", label="paid online?"),
        "b5": dict(lane=1, y=745, dx=130, label="Request refund", w=110),
        "b6": dict(lane=1, y=815, label="Notify customer: rejected, reason"),
        "e": dict(lane=1, y=880, kind="end"),
    }
    e = [("s", "a1"), ("a1", "a2", "", [(cx(1), 165), (cx(0), 165)]), ("a2", "a3"), ("a3", "d1", "", [(cx(1), 265)]),
         ("d1", "a4", "[yes]"), ("a4", "a5"), ("a5", "a6"), ("a6", "e", "", [(cx(1, 160), 405), (cx(1, 160), 880)]),
         ("d1", "b1", "[no]", [(cx(0, -150), 265), (cx(0, -150), 480)]), ("b1", "d2"), ("d2", "b2", "[yes]"),
         ("d2", "b4", "[no]", [(cx(0, 150), 545), (cx(0, 150), 680)]),
         ("b2", "b3"), ("b3", "b4"), ("b4", "d3"), ("d3", "b5", "[yes]"), ("b5", "b6", "", [(cx(1, 130), 815)]),
         ("d3", "b6", "[no]"), ("b6", "e")]
    save("uc7_activity", activity("Figure 2.2.2-ii — Activity diagram: UC7 Confirm or reject an incoming order", LUAN, lanes, n, e, 820, 920, lane_w=L))

    P = [("k", "Kitchen staff"), ("s", ":System"), ("c", "Customer")]
    S = [("msg", "k", "s", "viewIncomingOrders(hubId)"), ("ret", "s", "k", "PLACED orders: orderNo, age, lines"),
         ("msg", "k", "s", "openOrder(orderNo)"), ("ret", "s", "k", "order details, item availability"),
         ("frame", "alt", "all items can be cooked"),
         ("msg", "k", "s", "confirmOrder(orderNo, estPrepMinutes)"), ("ret", "s", "k", "status = CONFIRMED"),
         ("msg", "s", "c", "notifyConfirmed(orderNo, ETA)"),
         ("else", "cannot cook"),
         ("frame", "opt", "an item has run out"), ("msg", "k", "s", "markItemUnavailable(itemCode)"),
         ("ret", "s", "k", "item hidden at this hub"), ("end",),
         ("msg", "k", "s", "rejectOrder(orderNo, reason)"), ("ret", "s", "k", "status = REJECTED, refund requested?"),
         ("msg", "s", "c", "notifyRejected(orderNo, reason)"), ("end",)]
    save("uc7_ssd", sequence("Figure 2.2.2-iii — System sequence diagram: UC7 Confirm or reject an incoming order", LUAN, P, S,
                             width=820, actor_kinds={"k": "actor", "c": "actor"}))

    N = {
        "i": dict(kind="init", pos=(70, 200)),
        "wait": dict(label="Waiting for kitchen", pos=(300, 200), sub=["entry / alert hub queue", "do / show order age"], w=210),
        "over": dict(label="Overdue", pos=(300, 420), sub=["entry / alert hub manager"], w=210),
        "conf": dict(label="CONFIRMED", pos=(720, 120), sub=["entry / notify customer, ETA"], w=230),
        "rej": dict(label="REJECTED", pos=(720, 300), sub=["entry / refund if online,", "notify customer"], w=230),
        "canc": dict(label="CANCELLED", pos=(720, 470), w=170),
        "f1": dict(kind="final", pos=(940, 300)), "f2": dict(kind="final", pos=(940, 470)),
    }
    T = [("i", "wait", "order placed\n(UC3)", None, (150, 165)),
         ("wait", "over", "after(5 min)\n[not answered]", None, (360, 315)),
         ("wait", "conf", "confirm(estPrep)\n[all items available]", None, (520, 120)),
         ("over", "conf", "", [(470, 420), (540, 160)]),
         ("wait", "rej", "reject(reason)", None, (520, 245)),
         ("over", "rej", "reject(reason)", None, (520, 380)),
         ("wait", "canc", "cancel()\n[customer]", [(250, 510), (600, 510)], (430, 525)),
         ("rej", "f1", ""), ("canc", "f2", "")]
    g = states("Figure 2.2.2-iv — State machine diagram: Order intake at the hub (PLACED sub-states, UC7)", LUAN, N, T, 1000, 580,
               legend=["Waiting and Overdue are sub-states of PLACED in Figure 2.2.1-iv. AS-09: 5-minute confirm limit, escalation only (no auto-reject)."])
    g.parts.insert(0, f'<rect x="170" y="80" width="300" height="400" rx="14" fill="none" stroke="{GREY}" stroke-dasharray="6,4"/>'
                      f'<text x="180" y="98" font-family="Arial" font-size="11" font-weight="bold" fill="{GREY}">PLACED</text>')
    save("uc7_state", g)


# ---- UC14 -----------------------------------------------------------
def uc14():
    lanes = ["Administrator", "OFDH System"]
    L = 400
    cx = lambda lane, dx=0: 10 + (lane + 0.5) * L + dx
    n = {
        "s": dict(lane=0, y=85, kind="start"),
        "a1": dict(lane=0, y=130, label="Open catalogue"),
        "a2": dict(lane=1, y=130, label="List brands, items, hubs, status"),
        "d1": dict(lane=0, y=200, kind="decision", label="which task?"),
        "c1": dict(lane=0, y=280, dx=-110, label="Enter brand or item data", w=150),
        "u1": dict(lane=0, y=280, dx=60, label="Edit item fields / hub list", w=150),
        "r1": dict(lane=0, y=360, dx=110, label="Choose item to archive", w=150),
        "c2": dict(lane=1, y=280, label="Validate: unique name, price > 0, ≥ 1 hub"),
        "dv": dict(lane=1, y=350, kind="decision", label="valid?"),
        "c3": dict(lane=1, y=420, label="Save brand / item; create HubMenuItem rows"),
        "r2": dict(lane=1, y=500, label="Check open orders using the item"),
        "dr": dict(lane=1, y=570, kind="decision", label="open orders?"),
        "r3": dict(lane=1, y=640, label="Set status ARCHIVED; hide from menus"),
        "rx": dict(lane=1, y=570, dx=130, label="Refuse; show orders", w=120),
        "a9": dict(lane=1, y=720, label="Show updated catalogue"),
        "d9": dict(lane=0, y=720, kind="decision", label="more?"),
        "e": dict(lane=0, y=800, kind="end"),
    }
    e = [("s", "a1"), ("a1", "a2"), ("a2", "d1", "", [(cx(1), 200)]),
         ("d1", "c1", "[create]"), ("d1", "u1", "[update]"), ("d1", "r1", "[archive]", [(cx(0, 110), 200)]),
         ("c1", "c2", "", [(cx(0, -110), 250), (cx(1), 250)]), ("u1", "c2"), ("c2", "dv"),
         ("dv", "c1", "[no]", [(cx(1, -110), 350), (cx(0, -110), 350)]), ("dv", "c3", "[yes]"), ("c3", "a9", "", [(cx(1, -150), 420), (cx(1, -150), 720)]),
         ("r1", "r2", "", [(cx(0, 110), 500)]), ("r2", "dr"), ("dr", "r3", "[no]"), ("dr", "rx", "[yes]"),
         ("r3", "a9"), ("rx", "a9", "", [(cx(1, 130), 700)]), ("a9", "d9"), ("d9", "a1", "[yes]", [(cx(0, -170), 720), (cx(0, -170), 130)]),
         ("d9", "e", "[no]")]
    save("uc14_activity", activity("Figure 2.2.3-ii — Activity diagram: UC14 Manage brands and menu items", DUY, lanes, n, e, 820, 840, lane_w=L))

    P = [("a", "Administrator"), ("s", ":System")]
    S = [("msg", "a", "s", "listCatalogue(filter)"), ("ret", "s", "a", "brands, items, hubs, status"),
         ("frame", "alt", "create"),
         ("msg", "a", "s", "createBrand(name, cuisine, hubIds)"), ("ret", "s", "a", "brandCode"),
         ("msg", "a", "s", "addMenuItem(brandCode, name, nameEn, basePrice, description)"), ("ret", "s", "a", "itemCode, status = DRAFT"),
         ("msg", "a", "s", "assignToHubs(itemCode, hubIds, priceOverride)"), ("ret", "s", "a", "status = ACTIVE"),
         ("else", "update"),
         ("msg", "a", "s", "updateMenuItem(itemCode, changes)"), ("ret", "s", "a", "updated item or validation errors"),
         ("else", "archive"),
         ("msg", "a", "s", "archiveMenuItem(itemCode)"),
         ("ret", "s", "a", "status = ARCHIVED, or refused: open orders"), ("end",)]
    save("uc14_ssd", sequence("Figure 2.2.3-iii — System sequence diagram: UC14 Manage brands and menu items", DUY, P, S,
                              width=720, actor_kinds={"a": "actor"}))

    N = {
        "i": dict(kind="init", pos=(60, 180)),
        "draft": dict(label="DRAFT", pos=(200, 180), sub=["not visible to customers"], w=180),
        "f0": dict(kind="final", pos=(200, 390)),
        "arch": dict(label="ARCHIVED", pos=(880, 400), sub=["hidden; kept for old orders"], w=210),
    }
    T = [("i", "draft", "addMenuItem()", None, (120, 160)),
         ("draft", "f0", "delete()\n[never ordered]", None, (250, 300)),
         ]
    g = states("Figure 2.2.3-iv — State machine diagram: MenuItem lifecycle (UC14)", DUY, N, T, 1040, 520,
               legend=["AS-07: items referenced by orders are archived, never deleted. Availability is per hub (HubMenuItem.isAvailable), changed by UC9 and UC7."])
    # composite ACTIVE state drawn by hand
    g.add(f'<rect x="370" y="90" width="430" height="220" rx="16" fill="{FILL}" stroke="{INK}" stroke-width="1.3"/>')
    g.text(585, 112, "ACTIVE (visible on menus of assigned hubs)", 12, "middle", "bold")
    g.add(f'<circle cx="400" cy="200" r="8" fill="{INK}"/>')
    g.rect(440, 175, 120, 48, rx=12)
    g.text(500, 204, "Available", 12, "middle", "bold")
    g.rect(650, 175, 120, 48, rx=12)
    g.text(710, 204, "Sold out", 12, "middle", "bold")
    g.line(408, 200, 440, 200, end="open")
    g.poly([(560, 190), (650, 190)], end="open")
    g.text(605, 182, "markUnavailable()", 10.5, "middle", style="italic", color="#1f3a5f")
    g.poly([(650, 212), (560, 212)], end="open")
    g.text(605, 234, "markAvailable()", 10.5, "middle", style="italic", color="#1f3a5f")
    g.text(585, 290, "per hub: HubMenuItem.isAvailable", 10.5, "middle", style="italic", color="#4b5563")
    g.poly([(290, 180), (370, 180)], end="open")
    g.text(330, 150, "assignToHubs()", 10.5, "middle", style="italic", color="#1f3a5f")
    g.text(330, 163, "[price > 0, ≥ 1 hub]", 10.5, "middle", style="italic", color="#1f3a5f")
    g.poly([(760, 310), (820, 380)], end="open")
    g.text(840, 335, "archive() [no open orders]", 10.5, style="italic", color="#1f3a5f")
    g.poly([(900, 370), (900, 300), (800, 260)], end="open")
    g.text(910, 290, "restore()", 10.5, style="italic", color="#1f3a5f")
    g.poly([(640, 90), (640, 55), (530, 55), (530, 89)], end="open")
    g.text(585, 48, "updateMenuItem() / log change", 10.5, "middle", style="italic", color="#1f3a5f")
    save("uc14_state", g)


# ---- UC16 -----------------------------------------------------------
def uc16():
    lanes = ["Manager", "OFDH System"]
    L = 400
    cx = lambda lane, dx=0: 10 + (lane + 0.5) * L + dx
    n = {
        "s": dict(lane=0, y=85, kind="start"),
        "a1": dict(lane=0, y=130, label="Choose report type, date range, hubs"),
        "a2": dict(lane=1, y=130, label="Validate range (≤ 92 days, from ≤ to)"),
        "d1": dict(lane=1, y=200, kind="decision", label="valid?"),
        "x1": dict(lane=1, y=200, dx=130, label="Show error", w=100),
        "d2": dict(lane=1, y=270, kind="decision", label="type?"),
        "s1": dict(lane=1, y=350, dx=-95, label="Sum DELIVERED orders by hub, brand, item", w=170),
        "w1": dict(lane=1, y=350, dx=95, label="Count orders/hour, busy minutes, rejections per hub", w=170),
        "j": dict(lane=1, y=430, kind="decision"),
        "a3": dict(lane=1, y=490, label="Render table and chart with totals"),
        "a4": dict(lane=0, y=490, label="Read report"),
        "d3": dict(lane=0, y=560, kind="decision", label="export?"),
        "a5": dict(lane=1, y=630, label="Generate CSV file"),
        "a6": dict(lane=0, y=630, label="Save file"),
        "e": dict(lane=0, y=710, kind="end"),
    }
    e = [("s", "a1"), ("a1", "a2"), ("a2", "d1"), ("d1", "x1", "[no]"), ("x1", "a1", "", [(cx(1, 130), 105), (cx(0) + 60, 105)]),
         ("d1", "d2", "[yes]"), ("d2", "s1", "[sales]"), ("d2", "w1", "[workload]"), ("s1", "j", "", [(cx(1, -95), 430)]),
         ("w1", "j", "", [(cx(1, 95), 430)]), ("j", "a3"), ("a3", "a4"), ("a4", "d3"), ("d3", "a5", "[yes]", [(cx(0), 630)]),
         ("a5", "a6", "", None), ("a6", "e"), ("d3", "e", "[no]", [(cx(0, -110), 560), (cx(0, -110), 710)])]
    save("uc16_activity", activity("Figure 2.2.4-ii — Activity diagram: UC16 Produce management reports", DUY, lanes, n, e, 820, 750, lane_w=L))

    P = [("m", "Manager"), ("s", ":System")]
    S = [("msg", "m", "s", "requestReport(type, fromDate, toDate, hubIds)"),
         ("frame", "alt", "range invalid"), ("ret", "s", "m", "validation error"),
         ("else", "type = SALES"), ("ret", "s", "m", "rows: hub, brand, item, orders, revenue, avg order value"),
         ("else", "type = HUB_WORKLOAD"), ("ret", "s", "m", "rows: hub, orders/hour, peak load %, busy minutes, rejections"), ("end",),
         ("frame", "opt", "manager wants a file"), ("msg", "m", "s", "exportReport(format = CSV)"), ("ret", "s", "m", "CSV file"), ("end",)]
    save("uc16_ssd", sequence("Figure 2.2.4-iii — System sequence diagram: UC16 Produce management reports", DUY, P, S,
                              width=720, actor_kinds={"m": "actor"}))

    N = {
        "i": dict(kind="init", pos=(60, 110)),
        "closed": dict(label="Closed", pos=(200, 110), w=130),
        "normal": dict(label="Normal", pos=(500, 110), sub=["accepts orders"], w=170),
        "busy": dict(label="Busy", pos=(830, 110), sub=["entry / stop new orders,", "suggest other hubs"], w=200),
        "quiet": dict(label="Quiet", pos=(500, 330), sub=["entry / enable quiet-hub", "discount (AS-06)"], w=200),
        "paused": dict(label="Paused", pos=(830, 330), sub=["manual stop by manager"], w=200),
    }
    T = [("i", "closed", ""), ("closed", "normal", "opening time", [(280, 95), (415, 95)], (345, 85)),
         ("normal", "closed", "closing time", [(415, 128), (265, 128)], (345, 145)),
         ("normal", "busy", "when load ≥ 80%", [(585, 95), (730, 95)], (660, 85)),
         ("busy", "normal", "when load < 60%", [(730, 128), (585, 128)], (660, 148)),
         ("normal", "quiet", "when load < 30%", [(470, 160), (470, 290)], (410, 225)),
         ("quiet", "normal", "when load ≥ 30%", [(530, 290), (530, 160)], (590, 225)),
         ("busy", "paused", "pause()", [(800, 165), (800, 290)], (775, 230)),
         ("paused", "normal", "resume()", [(730, 330), (620, 160)], (700, 260))]
    save("uc16_state", states("Figure 2.2.4-iv — State machine diagram: Hub load status (read by the workload report, UC16)", DUY, N, T, 1000, 440,
                              legend=["load = active orders (PLACED, CONFIRMED, PREPARING) / capacityUnits. Thresholds AS-02 and AS-06, pending client confirmation.",
                                      "The hub-workload report sums the minutes each hub spends in Busy, Quiet and Paused."]))


# =============================================================== Section III — design
def layered(title, author, cols, rels, W, H, legend=None):
    """cols: list of (layer label, x, [class dicts with key])"""
    C = {}
    for label, x, items in cols:
        y = 70
        for c in items:
            c = dict(c)
            c["pos"] = (x, y)
            from uml import class_box_size
            _, h = class_box_size(c)
            C[c.pop("key")] = c
            y += h + 34
    from uml import class_box_size as cbs
    H = int(max(c["pos"][1] + cbs(c)[1] for c in C.values()) + 40 + 16 * len(legend or []))
    g = classes(title, author, C, rels, W, H, legend=legend)
    # layer captions under the title
    for label, x, items in cols:
        g.parts.insert(0, f'<text x="{x}" y="58" font-family="Arial" font-size="11.5" font-weight="bold" fill="#1f3a5f">{label}</text>')
    return g


def design(name, title, author, cols_full, rels, W, H, final=False, legend=None):
    cols = []
    for label, x, items in cols_full:
        its = []
        for c in items:
            c = dict(c)
            if not final:
                c["ops"] = [o for o in c.get("ops", []) if o.startswith("«")] or None
                if c["ops"] is None:
                    c.pop("ops")
            its.append(c)
        cols.append((label, x, its))
    save(name, layered(title, author, cols, rels, W, H, legend=legend))


def design_uc3():
    cols = [
        ("i. UI (view)", 20, [dict(key="v", name="PlaceOrderView", stereo="view", attrs=["- cart: CartLine[*]", "- breakdown: PriceBreakdown"],
                                     ops=["+ showMenu(items)", "+ showBreakdown(b)", "+ showHubBusy(hubs)", "+ showConfirmation(order)"])]),
        ("ii. Controller", 300, [dict(key="c", name="OrderController", stereo="controller", attrs=["- service: PlaceOrderService"],
                                      ops=["+ getMenu(hubId): MenuItem[*]", "+ postQuote(request): PriceBreakdown", "+ postPlaceOrder(request): Order"])]),
        ("iii. Domain", 620, [dict(key="s", name="PlaceOrderService", stereo="domain service",
                                   attrs=["- busyThreshold: Decimal = 0.8"],
                                   ops=["+ quote(hubId, items, distanceKm, code): PriceBreakdown", "+ place(customer, hubId, items, address,", "     distanceKm, code, method): Order"]),
                              dict(key="pp", name="PricingPolicy", stereo="domain",
                                   attrs=["- feeBands: (km, VND)[*]", "- maxDistanceKm: Decimal = 10"],
                                   ops=["+ deliveryFee(distanceKm): Integer", "+ discount(subtotal, voucher): Integer", "+ priceOrder(lines, km, voucher, load): PriceBreakdown"]),
                              dict(key="o", name="Order", stereo="entity",
                                   attrs=["- orderNo: String", "- status: OrderStatus", "- subtotal, deliveryFee, surcharge: Integer",
                                          "- quietHubDiscount, voucherDiscount, total: Integer", "- deliveryAddressText: String", "- paymentMethod: PaymentMethod"],
                                   ops=["+ addLine(item, qty)", "+ changeStatus(to, by, reason)"])]),
        ("iv. Data access", 1080, [dict(key="hr", name="HubRepository", stereo="data access", attrs=[], ops=["+ get(hubId): Hub", "+ activeOrderCount(hubId): Integer"]),
                                   dict(key="mr", name="MenuItemRepository", stereo="data access", attrs=[], ops=["+ availableAtHub(hubId): MenuItem[*]"]),
                                   dict(key="vr", name="VoucherRepository", stereo="data access", attrs=[], ops=["+ getActive(code): Voucher"]),
                                   dict(key="or", name="OrderRepository", stereo="data access", attrs=[], ops=["+ createWithLines(order, lines): Order"]),
                                   dict(key="pg", name="PaymentGateway", stereo="interface", attrs=[], ops=["+ authorize(amount, method): AuthResult"])]),
    ]
    rels = [("v", "c", "dep"), ("c", "s", "nav"), ("s", "pp", "nav"), ("s", "o", "dep"), ("s", "hr", "nav"), ("s", "mr", "nav"),
            ("s", "vr", "nav"), ("s", "or", "nav"), ("s", "pg", "nav")]
    for final, nm, tt in [(False, "uc3_dcd", "Figure 3.1.2 — Design class diagram (first cut, all layers): UC3 Place an order"),
                          (True, "uc3_dcd_final", "Figure 3.1.5 — Final design class diagram with methods: UC3 Place an order")]:
        design(nm, tt, LUAN, cols, rels, 1400, 900 if final else 700, final,
               legend=["Matches the code skeleton in github.com/minhluan3105/saigonbite: views.py (controller), ordering/domain (domain), ordering/data/repositories.py (data access)."])

    P = [("c", "Customer"), ("v", ":PlaceOrderView"), ("ct", ":OrderController"), ("s", ":PlaceOrderService"), ("hr", ":HubRepository"),
         ("mr", ":MenuItemRepository"), ("pp", ":PricingPolicy"), ("or", ":OrderRepository"), ("pg", ":PaymentGateway")]
    S = [("msg", "c", "v", "confirm order"), ("msg", "v", "ct", "POST /orders(request)"),
         ("msg", "ct", "s", "place(customer, hubId, items, ...)"),
         ("msg", "s", "hr", "get(hubId)"), ("ret", "hr", "s", "hub"),
         ("msg", "s", "hr", "activeOrderCount(hubId)"), ("ret", "hr", "s", "n"),
         ("frame", "alt", "n ≥ hub.capacityUnits × busyThreshold"),
         ("ret", "s", "ct", "HubTooBusy"), ("msg", "ct", "v", "showHubBusy(quieterHubs)"),
         ("else", "hub accepts orders"),
         ("msg", "s", "mr", "availableAtHub(hubId)"), ("ret", "mr", "s", "items"),
         ("self", "s", "check every line is available"),
         ("msg", "s", "pp", "priceOrder(lines, km, voucher, load)"), ("ret", "pp", "s", "PriceBreakdown"),
         ("msg", "s", "or", "createWithLines(order PLACED, lines)"), ("ret", "or", "s", "order"),
         ("frame", "opt", "paymentMethod is online"), ("msg", "s", "pg", "authorize(total, method)"), ("ret", "pg", "s", "authRef"), ("end",),
         ("ret", "s", "ct", "order"), ("msg", "ct", "v", "showConfirmation(order)"), ("end",)]
    save("uc3_sequence", sequence("Figure 3.1.4 — Sequence diagram (three layers): UC3 Place an order", LUAN, P, S, width=1500,
                                  actor_kinds={"c": "actor"}, note="Voucher lookup (VoucherRepository.getActive) happens inside quote(), omitted here for space; see 3.1.3."))


def design_uc7():
    cols = [
        ("i. UI (view)", 20, [dict(key="v", name="KitchenQueueView", stereo="view", attrs=["- hubId: Integer"],
                                     ops=["+ showQueue(orders)", "+ showOrder(order)", "+ showResult(status)"])]),
        ("ii. Controller", 290, [dict(key="c", name="KitchenController", stereo="controller", attrs=["- service: OrderIntakeService"],
                                      ops=["+ getQueue(hubId): Order[*]", "+ postConfirm(orderNo, estPrep)", "+ postReject(orderNo, reason)"])]),
        ("iii. Domain", 590, [dict(key="s", name="OrderIntakeService", stereo="domain service", attrs=["- confirmLimitMin: Integer = 5"],
                                   ops=["+ incoming(hubId): Order[*]", "+ confirm(orderNo, staff, estPrep): Order", "+ reject(orderNo, staff, reason): Order",
                                        "+ markUnavailable(hubId, itemCode)"]),
                              dict(key="sm", name="OrderStateMachine", stereo="domain", attrs=["- allowed: Map<Status, Status[*]>"],
                                   ops=["+ canTransition(from, to): Boolean", "+ checkTransition(from, to)"]),
                              dict(key="o", name="Order", stereo="entity", attrs=["- status: OrderStatus", "- rejectReason: String", "- estPrepMinutes: Integer"],
                                   ops=["+ changeStatus(to, by, reason)"])]),
        ("iv. Data access", 1010, [dict(key="or", name="OrderRepository", stereo="data access", attrs=[], ops=["+ incomingAtHub(hubId): Order[*]", "+ get(orderNo): Order", "+ save(order)", "+ addStatusChange(change)"]),
                                   dict(key="hr", name="HubMenuItemRepository", stereo="data access", attrs=[], ops=["+ setAvailable(hubId, itemCode, flag)"]),
                                   dict(key="n", name="Notifier", stereo="interface", attrs=[], ops=["+ notify(customer, message)"]),
                                   dict(key="pg", name="PaymentGateway", stereo="interface", attrs=[], ops=["+ refund(paymentNo, amount)"])]),
    ]
    rels = [("v", "c", "dep"), ("c", "s", "nav"), ("s", "sm", "nav"), ("s", "o", "dep"), ("s", "or", "nav"), ("s", "hr", "nav"),
            ("s", "n", "nav"), ("s", "pg", "nav")]
    for final, nm, tt in [(False, "uc7_dcd", "Figure 3.2.2 — Design class diagram (first cut, all layers): UC7 Confirm or reject an order"),
                          (True, "uc7_dcd_final", "Figure 3.2.5 — Final design class diagram with methods: UC7 Confirm or reject an order")]:
        design(nm, tt, LUAN, cols, rels, 1320, 760 if final else 620, final,
               legend=["OrderStateMachine = ordering/domain/order_states.py (ALLOWED_TRANSITIONS, check_transition)."])

    P = [("k", "Kitchen staff"), ("v", ":KitchenQueueView"), ("ct", ":KitchenController"), ("s", ":OrderIntakeService"),
         ("sm", ":OrderStateMachine"), ("or", ":OrderRepository"), ("hr", ":HubMenuItemRepository"), ("n", ":Notifier"), ("pg", ":PaymentGateway")]
    S = [("msg", "k", "v", "open queue"), ("msg", "v", "ct", "GET /kitchen/{hubId}"), ("msg", "ct", "s", "incoming(hubId)"),
         ("msg", "s", "or", "incomingAtHub(hubId)"), ("ret", "or", "s", "orders"), ("ret", "s", "ct", "orders"), ("msg", "ct", "v", "showQueue(orders)"),
         ("frame", "alt", "confirm"),
         ("msg", "v", "ct", "POST confirm(orderNo, estPrep)"), ("msg", "ct", "s", "confirm(orderNo, staff, estPrep)"),
         ("msg", "s", "or", "get(orderNo)"), ("ret", "or", "s", "order"),
         ("msg", "s", "sm", "checkTransition(PLACED, CONFIRMED)"),
         ("msg", "s", "or", "save(order); addStatusChange()"), ("msg", "s", "n", "notify(customer, 'confirmed, ETA')"),
         ("else", "reject"),
         ("msg", "v", "ct", "POST reject(orderNo, reason)"), ("msg", "ct", "s", "reject(orderNo, staff, reason)"),
         ("msg", "s", "sm", "checkTransition(PLACED, REJECTED)"),
         ("frame", "opt", "reason = item sold out"), ("msg", "s", "hr", "setAvailable(hubId, itemCode, false)"), ("end",),
         ("msg", "s", "or", "save(order); addStatusChange()"),
         ("frame", "opt", "paid online"), ("msg", "s", "pg", "refund(paymentNo, total)"), ("end",),
         ("msg", "s", "n", "notify(customer, 'rejected: reason')"), ("end",),
         ("ret", "s", "ct", "order"), ("msg", "ct", "v", "showResult(order.status)")]
    save("uc7_sequence", sequence("Figure 3.2.4 — Sequence diagram (three layers): UC7 Confirm or reject an incoming order", LUAN, P, S, width=1500,
                                  actor_kinds={"k": "actor"}))


def design_uc14():
    cols = [
        ("i. UI (view)", 20, [dict(key="v", name="CatalogueView", stereo="view", attrs=["- filter: CatalogueFilter"],
                                     ops=["+ showCatalogue(rows)", "+ showForm(item)", "+ showErrors(errors)"])]),
        ("ii. Controller", 290, [dict(key="c", name="CatalogueController", stereo="controller", attrs=["- service: CatalogueService"],
                                      ops=["+ getCatalogue(filter)", "+ postBrand(form)", "+ postItem(form)", "+ putItem(itemCode, form)", "+ postArchive(itemCode)"])]),
        ("iii. Domain", 600, [dict(key="s", name="CatalogueService", stereo="domain service", attrs=[],
                                   ops=["+ createBrand(name, cuisine, hubIds): Brand", "+ addItem(brandCode, data): MenuItem", "+ assignToHubs(itemCode, hubIds, price)",
                                        "+ updateItem(itemCode, changes): MenuItem", "+ archiveItem(itemCode)"]),
                              dict(key="b", name="Brand", stereo="entity", attrs=["- brandCode: String", "- name: String", "- cuisine: String", "- status: Status"], ops=["+ archive()"]),
                              dict(key="m", name="MenuItem", stereo="entity", attrs=["- itemCode: String", "- name, nameEn: String", "- basePrice: Integer", "- status: ItemStatus"],
                                   ops=["+ publish()", "+ archive()", "+ restore()"])]),
        ("iv. Data access", 1040, [dict(key="br", name="BrandRepository", stereo="data access", attrs=[], ops=["+ list(filter)", "+ save(brand)", "+ existsName(name): Boolean"]),
                                   dict(key="mr", name="MenuItemRepository", stereo="data access", attrs=[], ops=["+ get(itemCode)", "+ save(item)"]),
                                   dict(key="hr", name="HubMenuItemRepository", stereo="data access", attrs=[], ops=["+ assign(itemCode, hubIds, price)"]),
                                   dict(key="or", name="OrderRepository", stereo="data access", attrs=[], ops=["+ countOpenWithItem(itemCode): Integer"])]),
    ]
    rels = [("v", "c", "dep"), ("c", "s", "nav"), ("s", "b", "dep"), ("s", "m", "dep"), ("s", "br", "nav"), ("s", "mr", "nav"),
            ("s", "hr", "nav"), ("s", "or", "nav")]
    for final, nm, tt in [(False, "uc14_dcd", "Figure 3.3.2 — Design class diagram (first cut, all layers): UC14 Manage brands and menu items"),
                          (True, "uc14_dcd_final", "Figure 3.3.5 — Final design class diagram with methods: UC14 Manage brands and menu items")]:
        design(nm, tt, DUY, cols, rels, 1360, 800 if final else 640, final)

    P = [("a", "Administrator"), ("v", ":CatalogueView"), ("ct", ":CatalogueController"), ("s", ":CatalogueService"),
         ("br", ":BrandRepository"), ("mr", ":MenuItemRepository"), ("hr", ":HubMenuItemRepository"), ("or", ":OrderRepository")]
    S = [("frame", "alt", "create item"),
         ("msg", "a", "v", "fill item form"), ("msg", "v", "ct", "POST /catalogue/items(form)"),
         ("msg", "ct", "s", "addItem(brandCode, data)"), ("self", "s", "validate: name unique in brand, price > 0"),
         ("msg", "s", "mr", "save(item DRAFT)"), ("ret", "mr", "s", "itemCode"),
         ("msg", "s", "hr", "assign(itemCode, hubIds, price)"), ("self", "s", "item.publish() → ACTIVE"),
         ("msg", "s", "mr", "save(item)"),
         ("else", "archive item"),
         ("msg", "a", "v", "click archive"), ("msg", "v", "ct", "POST /catalogue/items/{code}/archive"),
         ("msg", "ct", "s", "archiveItem(itemCode)"), ("msg", "s", "or", "countOpenWithItem(itemCode)"), ("ret", "or", "s", "n"),
         ("frame", "alt", "n > 0"), ("ret", "s", "ct", "refused: open orders"),
         ("else", "n = 0"), ("msg", "s", "mr", "get(itemCode)"), ("ret", "mr", "s", "item"),
         ("self", "s", "item.archive()"), ("msg", "s", "mr", "save(item)"), ("end",), ("end",),
         ("ret", "s", "ct", "result"), ("msg", "ct", "v", "showCatalogue(rows)")]
    save("uc14_sequence", sequence("Figure 3.3.4 — Sequence diagram (three layers): UC14 Manage brands and menu items", DUY, P, S, width=1400,
                                   actor_kinds={"a": "actor"}, note="Create brand and update item follow the same path (controller → service → validate → repository.save)."))


def design_uc16():
    cols = [
        ("i. UI (view)", 20, [dict(key="v", name="ReportView", stereo="view", attrs=["- params: ReportParams"],
                                     ops=["+ showForm()", "+ showReport(report)", "+ download(file)"])]),
        ("ii. Controller", 280, [dict(key="c", name="ReportController", stereo="controller", attrs=["- service: ReportService"],
                                      ops=["+ getReport(type, from, to, hubIds)", "+ getExport(reportId, format)"])]),
        ("iii. Domain", 580, [dict(key="s", name="ReportService", stereo="domain service", attrs=["- maxRangeDays: Integer = 92"],
                                   ops=["+ build(params): Report", "+ export(report, format): File"]),
                              dict(key="r", name="Report", stereo="domain", abstract=True, attrs=["- fromDate, toDate: Date", "- hubIds: Integer[*]", "- rows: ReportRow[*]"],
                                   ops=["+ totals(): ReportRow"]),
                              dict(key="sr", name="SalesReport", stereo="domain", attrs=["- revenue, orders, avgOrderValue"], ops=[]),
                              dict(key="wr", name="HubWorkloadReport", stereo="domain", attrs=["- ordersPerHour, peakLoadPct", "- busyMinutes, rejections"], ops=[])]),
        ("iv. Data access", 1000, [dict(key="q", name="ReportQueryRepository", stereo="data access", attrs=[],
                                        ops=["+ deliveredOrders(from, to, hubIds)", "+ statusChanges(from, to, hubIds)", "+ hubs(hubIds)"]),
                                   dict(key="x", name="CsvExporter", stereo="interface", attrs=[], ops=["+ write(rows): File"])]),
    ]
    rels = [("v", "c", "dep"), ("c", "s", "nav"), ("s", "r", "dep"), ("sr", "r", "gen"), ("wr", "r", "gen"), ("s", "q", "nav"), ("s", "x", "nav")]
    for final, nm, tt in [(False, "uc16_dcd", "Figure 3.4.2 — Design class diagram (first cut, all layers): UC16 Produce management reports"),
                          (True, "uc16_dcd_final", "Figure 3.4.5 — Final design class diagram with methods: UC16 Produce management reports")]:
        design(nm, tt, DUY, cols, rels, 1320, 780 if final else 680, final,
               legend=["Reports are not persistent: they are computed on request from Order and OrderStatusChange (read-only)."])

    P = [("m", "Manager"), ("v", ":ReportView"), ("ct", ":ReportController"), ("s", ":ReportService"), ("q", ":ReportQueryRepository"),
         ("r", ":HubWorkloadReport"), ("x", ":CsvExporter")]
    S = [("msg", "m", "v", "choose type, dates, hubs"), ("msg", "v", "ct", "GET /reports?type&from&to&hubs"),
         ("msg", "ct", "s", "build(params)"), ("self", "s", "validate range ≤ 92 days"),
         ("frame", "alt", "type = HUB_WORKLOAD"),
         ("msg", "s", "q", "statusChanges(from, to, hubIds)"), ("ret", "q", "s", "changes"),
         ("msg", "s", "r", "create(changes, hubs)"), ("self", "r", "compute orders/hour, busy minutes"),
         ("ret", "r", "s", "report"),
         ("else", "type = SALES"),
         ("msg", "s", "q", "deliveredOrders(from, to, hubIds)"), ("ret", "q", "s", "orders"), ("self", "s", "new SalesReport(orders)"), ("end",),
         ("ret", "s", "ct", "report"), ("msg", "ct", "v", "showReport(report)"),
         ("frame", "opt", "export"), ("msg", "m", "v", "click Export CSV"), ("msg", "v", "ct", "GET /reports/export"),
         ("msg", "ct", "s", "export(report, CSV)"), ("msg", "s", "x", "write(rows)"), ("ret", "x", "s", "file"), ("ret", "s", "ct", "file"),
         ("msg", "ct", "v", "download(file)"), ("end",)]
    save("uc16_sequence", sequence("Figure 3.4.4 — Sequence diagram (three layers): UC16 Produce management reports", DUY, P, S, width=1300,
                                   actor_kinds={"m": "actor"}))


if __name__ == "__main__":
    for f in [org_chart, gantt, business_flow, swimlane, use_case_diagram, domain_model, uc3, uc7, uc14, uc16,
              design_uc3, design_uc7, design_uc14, design_uc16]:
        f()
    # sizes for the renderer
    with open(os.path.join(OUT, "sizes.txt"), "w") as fh:
        for k, g in DIAGRAMS.items():
            fh.write(f"{k} {int(g.w)} {int(getattr(g, 'rh', g.h))}\n")
    print(len(DIAGRAMS), "diagrams")
