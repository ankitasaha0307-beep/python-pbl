#!/usr/bin/env python3
"""
Flight / Train Route Finder & Tariff Calculator
================================================
Searches available transit connections across a city network that is mapped in
nested dictionaries, and calculates trip tariffs from conditional booking rules
(class, passenger type, advance purchase, season, group size, round trip,
promo codes, transfer fees and taxes).

Run:   python route_finder.py
Needs: Python 3.8+ (tkinter ships with the standard installer on Windows/macOS)
"""
from __future__ import annotations

import calendar
import tkinter as tk
from dataclasses import dataclass, field
from datetime import date, timedelta
from tkinter import filedialog, messagebox, ttk

# ════════════════════════════════════════════════════════════════════════════
#  1.  NETWORK DATA  –  nested dictionaries
#      NETWORK[city][neighbour][mode] = {"km": .., "hours": .., "fare": ..}
#      "fare" is the base adult fare in the lowest class (Economy / Sleeper).
#      Only one direction is written below; _symmetrize() mirrors the rest.
# ════════════════════════════════════════════════════════════════════════════


def _e(km: int, hours: float, fare: int) -> dict:
    return {"km": km, "hours": hours, "fare": fare}


NETWORK: dict[str, dict[str, dict[str, dict]]] = {
    "Delhi": {
        "Mumbai":    {"flight": _e(1150, 2.1, 5200), "train": _e(1384, 16.0, 1000)},
        "Kolkata":   {"flight": _e(1305, 2.3, 5600), "train": _e(1450, 17.0, 1100)},
        "Jaipur":    {"train": _e(280, 4.5, 400)},
        "Lucknow":   {"flight": _e(420, 1.1, 3600), "train": _e(490, 6.5, 520)},
        "Ahmedabad": {"flight": _e(940, 1.8, 4300), "train": _e(935, 12.5, 850)},
        "Varanasi":  {"flight": _e(820, 1.5, 4100), "train": _e(820, 9.5, 720)},
        "Hyderabad": {"flight": _e(1260, 2.2, 5400), "train": _e(1660, 24.0, 1200)},
        "Bengaluru": {"flight": _e(1740, 2.8, 6200), "train": _e(2150, 34.0, 1500)},
        "Chennai":   {"flight": _e(1760, 2.9, 6300), "train": _e(2180, 28.0, 1450)},
        "Patna":     {"flight": _e(1000, 1.6, 4600), "train": _e(1000, 12.0, 800)},
        "Nagpur":    {"flight": _e(1090, 2.0, 4800), "train": _e(1100, 15.0, 900)},
    },
    "Mumbai": {
        "Pune":      {"train": _e(150, 3.3, 250)},
        "Ahmedabad": {"flight": _e(440, 1.3, 3400), "train": _e(525, 7.0, 520)},
        "Bengaluru": {"flight": _e(840, 1.8, 4200), "train": _e(1000, 24.0, 800)},
        "Hyderabad": {"flight": _e(620, 1.5, 3800), "train": _e(710, 14.0, 650)},
        "Chennai":   {"flight": _e(1030, 2.0, 4800), "train": _e(1280, 24.0, 950)},
        "Kolkata":   {"flight": _e(1660, 2.8, 6000), "train": _e(1960, 32.0, 1250)},
        "Nagpur":    {"flight": _e(690, 1.5, 3900), "train": _e(830, 14.0, 700)},
        "Jaipur":    {"flight": _e(920, 1.9, 4400), "train": _e(1150, 18.0, 850)},
    },
    "Kolkata": {
        "Bhubaneswar": {"flight": _e(440, 1.1, 3300), "train": _e(440, 6.5, 480)},
        "Patna":       {"flight": _e(530, 1.3, 3400), "train": _e(530, 7.5, 520)},
        "Guwahati":    {"flight": _e(530, 1.4, 3600), "train": _e(1000, 18.0, 700)},
        "Varanasi":    {"flight": _e(600, 1.5, 4000), "train": _e(680, 10.0, 600)},
        "Chennai":     {"flight": _e(1380, 2.3, 5000), "train": _e(1660, 26.0, 1100)},
        "Hyderabad":   {"flight": _e(1180, 2.1, 4800), "train": _e(1550, 27.0, 1050)},
        "Bengaluru":   {"flight": _e(1560, 2.6, 5400), "train": _e(1900, 33.0, 1250)},
        "Nagpur":      {"train": _e(1100, 17.0, 800)},
    },
    "Bhubaneswar": {
        "Chennai":   {"flight": _e(1230, 2.0, 4200), "train": _e(1200, 19.0, 850)},
        "Hyderabad": {"flight": _e(1000, 1.8, 3900), "train": _e(1100, 19.0, 800)},
    },
    "Chennai": {
        "Bengaluru": {"flight": _e(290, 1.0, 2800), "train": _e(350, 5.0, 450)},
        "Hyderabad": {"flight": _e(630, 1.4, 3600), "train": _e(780, 12.0, 650)},
    },
    "Bengaluru": {
        "Hyderabad": {"flight": _e(500, 1.3, 3400), "train": _e(570, 11.0, 550)},
        "Pune":      {"flight": _e(735, 1.6, 3800), "train": _e(840, 18.0, 700)},
    },
    "Hyderabad": {
        "Nagpur": {"flight": _e(440, 1.2, 3300), "train": _e(500, 7.5, 480)},
        "Pune":   {"flight": _e(500, 1.2, 3300), "train": _e(560, 10.0, 500)},
    },
    "Ahmedabad": {
        "Jaipur": {"flight": _e(540, 1.4, 3500), "train": _e(660, 9.5, 600)},
    },
    "Lucknow": {
        "Patna":    {"train": _e(530, 7.5, 480)},
        "Varanasi": {"train": _e(320, 5.5, 330)},
    },
    "Varanasi": {
        "Patna": {"train": _e(250, 4.0, 280)},
    },
    "Patna": {
        "Guwahati": {"flight": _e(700, 1.6, 4000), "train": _e(850, 14.0, 650)},
    },
}


def _symmetrize(net: dict) -> None:
    """Make every connection available in both directions."""
    for a in list(net):
        for b, modes in list(net[a].items()):
            net.setdefault(b, {}).setdefault(a, {})
            for m, d in modes.items():
                net[b][a].setdefault(m, dict(d))


_symmetrize(NETWORK)

# (longitude, latitude) – only used to draw the map
COORDS = {
    "Delhi": (77.1, 28.6), "Mumbai": (72.9, 19.1), "Kolkata": (88.4, 22.6),
    "Chennai": (80.3, 13.1), "Bengaluru": (77.6, 13.0), "Hyderabad": (78.5, 17.4),
    "Ahmedabad": (72.6, 23.0), "Pune": (73.9, 18.5), "Jaipur": (75.8, 26.9),
    "Lucknow": (80.9, 26.8), "Patna": (85.1, 25.6), "Bhubaneswar": (85.8, 20.3),
    "Guwahati": (91.7, 26.1), "Nagpur": (79.1, 21.1), "Varanasi": (83.0, 25.3),
}
CITIES = sorted(NETWORK)

# ════════════════════════════════════════════════════════════════════════════
#  2.  BOOKING RULES  (all tariff logic is driven by these tables)
# ════════════════════════════════════════════════════════════════════════════

MODE_NAME = {"flight": "Flight", "train": "Train"}
ICON = {"flight": "✈", "train": "≣"}

# class -> (fare multiplier, GST rate)
FLIGHT_CLASSES = {
    "Economy": (1.0, 0.05),
    "Premium Economy": (1.45, 0.05),
    "Business": (2.6, 0.12),
}
TRAIN_CLASSES = {
    "Sleeper (SL)": (1.0, 0.0),
    "3rd AC (3A)": (2.3, 0.05),
    "2nd AC (2A)": (3.2, 0.05),
    "1st AC (1A)": (5.2, 0.05),
}

# share of the adult fare each passenger type pays
PAX_FACTORS = {
    "flight": {"adult": 1.0, "child": 0.75, "senior": 0.90, "infant": 0.10},
    "train":  {"adult": 1.0, "child": 0.50, "senior": 0.75, "infant": 0.00},
}

# (minimum days before departure, price change) – first match wins
ADVANCE_RULES = {
    "flight": [(60, -0.20), (30, -0.15), (15, -0.10), (7, -0.05), (3, 0.0), (1, 0.15), (0, 0.25)],
    "train":  [(30, -0.05), (4, 0.0), (2, 0.10), (0, 0.30)],
}
PEAK_SURCHARGE = {"flight": 0.12, "train": 0.08}      # festive windows
WEEKEND_SURCHARGE = {"flight": 0.06, "train": 0.03}   # Friday / Sunday departures
GROUP_RULES = [(10, -0.12), (6, -0.08), (4, -0.04)]   # paying passengers
ROUND_TRIP_DISCOUNT = {"flight": -0.08, "train": -0.04}
CONVENIENCE_FEE = {"flight": 300, "train": 40}        # per paying passenger / journey
TRANSFER_FEE_SAME_MODE = 250
TRANSFER_FEE_MIXED_MODE = 400
LAYOVER_SAME_MODE = 2.0                               # hours
LAYOVER_MIXED_MODE = 3.0
BOOKING_WINDOW = {"flight": 330, "train": 120}        # days ahead bookings open
PROMOS = {
    "WELCOME10": "10% off, max ₹600 (pre-tax fare ≥ ₹2,000)",
    "TRAIN15": "15% off train fares, max ₹400 (needs a train leg)",
    "FLYHIGH": "₹500 off flights (Premium/Business, flight fare ≥ ₹8,000)",
    "STUDENT5": "5% off for a solo traveller (1 adult/senior, nobody else)",
}


def is_peak(d: date) -> bool:
    """Festive windows: 10 Oct–15 Nov and 20 Dec–5 Jan."""
    return ((d.month == 10 and d.day >= 10) or (d.month == 11 and d.day <= 15)
            or (d.month == 12 and d.day >= 20) or (d.month == 1 and d.day <= 5))


def tier(table, value):
    for threshold, pct in table:
        if value >= threshold:
            return pct
    return 0.0


def inr(x: float) -> str:
    return f"{'−' if x < 0 else ''}₹{abs(x):,.0f}"


def fmt_h(h: float) -> str:
    m = round(h * 60)
    return f"{m // 60}h {m % 60:02d}m"


def pct_txt(p: float) -> str:
    return f"{abs(p) * 100:g}%"


# ════════════════════════════════════════════════════════════════════════════
#  3.  DOMAIN MODEL  +  ROUTE SEARCH  +  TARIFF CALCULATOR
# ════════════════════════════════════════════════════════════════════════════


@dataclass
class Leg:
    src: str
    dst: str
    mode: str
    km: int
    hours: float
    fare: int


@dataclass
class Route:
    legs: list

    @property
    def cities(self):
        return [self.legs[0].src] + [l.dst for l in self.legs]

    @property
    def stops(self):
        return len(self.legs) - 1

    @property
    def km(self):
        return sum(l.km for l in self.legs)

    @property
    def layovers(self):
        return [LAYOVER_SAME_MODE if a.mode == b.mode else LAYOVER_MIXED_MODE
                for a, b in zip(self.legs, self.legs[1:])]

    @property
    def travel_hours(self):
        return sum(l.hours for l in self.legs) + sum(self.layovers)


@dataclass
class Booking:
    travel_date: date
    return_date: date | None = None
    adults: int = 1
    children: int = 0
    seniors: int = 0
    infants: int = 0
    flight_class: str = "Economy"
    train_class: str = "Sleeper (SL)"
    promo: str = ""
    today: date = field(default_factory=date.today)

    @property
    def paying(self):
        return self.adults + self.children + self.seniors

    @property
    def travellers(self):
        return self.paying + self.infants

    def pax_units(self, mode):
        f = PAX_FACTORS[mode]
        return (self.adults * f["adult"] + self.children * f["child"]
                + self.seniors * f["senior"] + self.infants * f["infant"])

    def cls(self, mode):
        return self.flight_class if mode == "flight" else self.train_class


@dataclass
class Quote:
    lines: list          # (label, amount, kind)
    total: float
    notes: list


def class_mult(mode: str, b: Booking) -> float:
    table = FLIGHT_CLASSES if mode == "flight" else TRAIN_CLASSES
    return table[b.cls(mode)][0]


def price_trip(route: Route, b: Booking) -> Quote:
    lines, notes = [], []
    journeys = [("Outbound", route.legs, b.travel_date)]
    if b.return_date:
        rev = [Leg(l.dst, l.src, l.mode, l.km, l.hours, l.fare) for l in reversed(route.legs)]
        journeys.append(("Return", rev, b.return_date))
    multi = len(journeys) > 1
    cur = {"flight": 0.0, "train": 0.0}

    def adj(label, mode, pct, store, kind="adj"):
        if pct == 0 or store[mode] <= 0:
            return
        amount = store[mode] * pct
        store[mode] += amount
        lines.append((label, amount, kind))

    # ── per-journey rules ────────────────────────────────────────────────
    for jname, legs, d in journeys:
        sfx = f"  · {jname}" if multi else ""
        store = {"flight": 0.0, "train": 0.0}
        for l in legs:
            store[l.mode] += l.fare * class_mult(l.mode, b) * b.pax_units(l.mode)
        for m in ("flight", "train"):
            if store[m] > 0:
                lines.append((f"Base fare – {MODE_NAME[m]} ({b.cls(m)}){sfx}", store[m], "base"))
        days = (d - b.today).days
        for m in ("flight", "train"):
            if store[m] <= 0:
                continue
            p = tier(ADVANCE_RULES[m], days)
            if p < 0:
                adj(f"{MODE_NAME[m]}: early-bird {pct_txt(p)} off ({days} days ahead){sfx}", m, p, store)
            elif p > 0:
                adj(f"{MODE_NAME[m]}: last-minute +{pct_txt(p)} ({days} days ahead){sfx}", m, p, store)
            if is_peak(d):
                adj(f"{MODE_NAME[m]}: peak-season +{pct_txt(PEAK_SURCHARGE[m])}{sfx}", m, PEAK_SURCHARGE[m], store)
            if d.weekday() in (4, 6):
                adj(f"{MODE_NAME[m]}: Fri/Sun departure +{pct_txt(WEEKEND_SURCHARGE[m])}{sfx}", m,
                    WEEKEND_SURCHARGE[m], store)
            cur[m] += store[m]

    # ── whole-booking rules ──────────────────────────────────────────────
    g = tier(GROUP_RULES, b.paying)
    for m in ("flight", "train"):
        adj(f"Group discount {pct_txt(g)} ({b.paying} paying passengers) – {MODE_NAME[m]}", m, g, cur)
    if b.return_date:
        for m in ("flight", "train"):
            adj(f"Round-trip discount {pct_txt(ROUND_TRIP_DISCOUNT[m])} – {MODE_NAME[m]}", m,
                ROUND_TRIP_DISCOUNT[m], cur)

    code = b.promo.strip().upper()
    if code:
        sub = sum(cur.values())
        amount, modes = 0.0, ["flight", "train"]
        if code == "WELCOME10":
            if sub >= 2000:
                amount = min(0.10 * sub, 600)
            else:
                notes.append("WELCOME10 needs a pre-tax fare of at least ₹2,000.")
        elif code == "TRAIN15":
            if cur["train"] > 0:
                amount, modes = min(0.15 * cur["train"], 400), ["train"]
            else:
                notes.append("TRAIN15 only applies when a train leg is booked.")
        elif code == "FLYHIGH":
            if cur["flight"] >= 8000 and b.flight_class != "Economy":
                amount, modes = 500, ["flight"]
            else:
                notes.append("FLYHIGH needs Premium Economy/Business and a flight fare ≥ ₹8,000.")
        elif code == "STUDENT5":
            if b.adults + b.seniors == 1 and b.children == 0 and b.infants == 0:
                amount = 0.05 * sub
            else:
                notes.append("STUDENT5 is only valid for a solo traveller.")
        else:
            notes.append(f"Promo code '{code}' is not recognised.")
        if amount > 0:
            tot = sum(cur[m] for m in modes)
            for m in modes:
                cur[m] -= amount * cur[m] / tot
            lines.append((f"Promo code {code}", -amount, "adj"))

    # ── fees ─────────────────────────────────────────────────────────────
    for jname, legs, _ in journeys:
        sfx = f"  · {jname}" if multi else ""
        for m in sorted({l.mode for l in legs}):
            lines.append((f"{MODE_NAME[m]} convenience fee ({b.paying} pax){sfx}",
                          CONVENIENCE_FEE[m] * b.paying, "fee"))
        fee = sum(TRANSFER_FEE_SAME_MODE if x.mode == y.mode else TRANSFER_FEE_MIXED_MODE
                  for x, y in zip(legs, legs[1:]))
        if fee:
            lines.append((f"Transfer handling fee ({len(legs) - 1} connection(s)){sfx}", fee, "fee"))

    # ── taxes ────────────────────────────────────────────────────────────
    for m in ("flight", "train"):
        table = FLIGHT_CLASSES if m == "flight" else TRAIN_CLASSES
        rate = table[b.cls(m)][1]
        if cur[m] > 0 and rate > 0:
            lines.append((f"GST {rate * 100:g}% – {MODE_NAME[m]} ({b.cls(m)})", cur[m] * rate, "tax"))

    total = sum(a for _, a, _ in lines)
    lines.append(("TOTAL PAYABLE", total, "total"))
    return Quote(lines, total, notes)


def find_routes(src: str, dst: str, allowed: set, max_legs: int, b: Booking):
    """Enumerate simple paths (DFS) and build the useful mode mixes for each."""
    paths = []

    def dfs(city, path):
        if city == dst:
            paths.append(list(path))
            return
        if len(path) - 1 >= max_legs:
            return
        for nb in NETWORK[city]:
            if nb not in path:
                path.append(nb)
                dfs(nb, path)
                path.pop()

    dfs(src, [src])
    results = []
    for p in paths:
        pairs = list(zip(p, p[1:]))
        opts = [[m for m in NETWORK[a][c] if m in allowed] for a, c in pairs]
        if any(not o for o in opts):
            continue

        def pick(keyfn):
            return tuple(min(o, key=lambda m: keyfn(a, c, m)) for o, (a, c) in zip(opts, pairs))

        combos = {
            pick(lambda a, c, m: NETWORK[a][c][m]["fare"] * class_mult(m, b)),
            pick(lambda a, c, m: NETWORK[a][c][m]["hours"]),
        }
        for m in ("flight", "train"):
            if all(m in o for o in opts):
                combos.add(tuple([m] * len(pairs)))
        for combo in combos:
            legs = [Leg(a, c, m, NETWORK[a][c][m]["km"], NETWORK[a][c][m]["hours"], NETWORK[a][c][m]["fare"])
                    for (a, c), m in zip(pairs, combo)]
            route = Route(legs)
            results.append((route, price_trip(route, b)))
    return results


# ════════════════════════════════════════════════════════════════════════════
#  4.  USER INTERFACE
# ════════════════════════════════════════════════════════════════════════════

BG, CARD, NAVY = "#EEF2F8", "#FFFFFF", "#0B1F3A"
ACCENT, ACCENT_DK = "#0FB5A6", "#0A8F84"
TEXT, MUTED, BORDER = "#1B2A41", "#6B7A90", "#D5DDEA"
OK, WARN, AMBER = "#12805C", "#D6393F", "#F2A33A"
FONT = "Segoe UI"


def card(parent, **kw):
    return tk.Frame(parent, bg=CARD, highlightbackground=BORDER, highlightthickness=1, **kw)


class DateField(ttk.Frame):
    MONTHS = list(calendar.month_abbr)[1:]

    def __init__(self, master, initial: date):
        super().__init__(master, style="Card.TFrame")
        y0 = date.today().year
        self.day = tk.IntVar(value=initial.day)
        self.month = tk.StringVar(value=self.MONTHS[initial.month - 1])
        self.year = tk.IntVar(value=initial.year)
        self.sp_day = ttk.Spinbox(self, from_=1, to=31, width=3, textvariable=self.day, wrap=True)
        self.cb_month = ttk.Combobox(self, values=self.MONTHS, width=5, state="readonly", textvariable=self.month)
        self.sp_year = ttk.Spinbox(self, from_=y0, to=y0 + 2, width=5, textvariable=self.year)
        self.wd = ttk.Label(self, style="Muted.TLabel", width=5)
        for w in (self.sp_day, self.cb_month, self.sp_year):
            w.pack(side="left", padx=(0, 6))
        self.wd.pack(side="left")
        for v in (self.day, self.month, self.year):
            v.trace_add("write", self._upd)
        self._upd()

    def _upd(self, *_):
        try:
            self.wd.config(text=self.get().strftime("%a"))
        except ValueError:
            self.wd.config(text="—")

    def get(self) -> date:
        try:
            return date(self.year.get(), self.MONTHS.index(self.month.get()) + 1, self.day.get())
        except (tk.TclError, ValueError):
            raise ValueError("invalid date")

    def set(self, d: date):
        self.day.set(d.day)
        self.month.set(self.MONTHS[d.month - 1])
        self.year.set(d.year)

    def enable(self, on: bool):
        for w in (self.sp_day, self.sp_year):
            w.state(["!disabled"] if on else ["disabled"])
        self.cb_month.configure(state="readonly" if on else "disabled")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Route Finder & Tariff Calculator")
        self.geometry("1360x840")
        self.minsize(1200, 740)
        self.configure(bg=BG)
        self.results: list = []
        self.active = None
        self.last_booking: Booking | None = None
        self.city_xy: dict = {}
        self.anim_job = None
        self.anim_pts: list = []
        self.anim_item = None
        self.anim_t = 0.0

        self._styles()
        self._header()
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=10, pady=(10, 0))
        self.tab_search = tk.Frame(self.nb, bg=BG)
        self.tab_network = tk.Frame(self.nb, bg=BG)
        self.tab_rules = tk.Frame(self.nb, bg=BG)
        self.nb.add(self.tab_search, text="  ✈  Route Finder  ")
        self.nb.add(self.tab_network, text="  ◎  Network Explorer  ")
        self.nb.add(self.tab_rules, text="  ≡  Fare Rules  ")

        self.status = tk.StringVar(value="Ready.")
        tk.Label(self, textvariable=self.status, anchor="w", bg=NAVY, fg="#BFD0EA",
                 font=(FONT, 9), padx=14, pady=5).pack(fill="x", side="bottom")

        self._build_search_tab()
        self._build_network_tab()
        self._build_rules_tab()
        self.protocol("WM_DELETE_WINDOW", self._close)
        self.reset_form()
        self.after(250, self.search)

    # ── styling ─────────────────────────────────────────────────────────
    def _styles(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(".", font=(FONT, 10), background=BG, foreground=TEXT)
        s.configure("TNotebook", background=BG, borderwidth=0)
        s.configure("TNotebook.Tab", padding=(16, 9), font=(FONT, 10, "bold"),
                    background="#D9E2F0", foreground=TEXT, borderwidth=0)
        s.map("TNotebook.Tab", background=[("selected", CARD)], foreground=[("selected", ACCENT_DK)])
        s.configure("Card.TFrame", background=CARD)
        s.configure("Card.TLabel", background=CARD, foreground=TEXT)
        s.configure("Muted.TLabel", background=CARD, foreground=MUTED, font=(FONT, 9))
        s.configure("H.TLabel", background=CARD, foreground=NAVY, font=(FONT, 12, "bold"))
        s.configure("Card.TRadiobutton", background=CARD)
        s.configure("Card.TCheckbutton", background=CARD)
        s.configure("Accent.TButton", background=ACCENT, foreground="white",
                    font=(FONT, 10, "bold"), padding=9, borderwidth=0)
        s.map("Accent.TButton", background=[("active", ACCENT_DK), ("pressed", ACCENT_DK)])
        s.configure("Ghost.TButton", background="#E3EAF5", foreground=NAVY, padding=9, borderwidth=0)
        s.map("Ghost.TButton", background=[("active", "#D3DDEE")])
        s.configure("Treeview", rowheight=28, background=CARD, fieldbackground=CARD,
                    foreground=TEXT, borderwidth=0)
        s.configure("Treeview.Heading", background=NAVY, foreground="white",
                    font=(FONT, 9, "bold"), padding=6, relief="flat")
        s.map("Treeview.Heading", background=[("active", NAVY)])
        s.map("Treeview", background=[("selected", "#CFF3EF")], foreground=[("selected", NAVY)])

        def fixed_map(option):  # Tk 8.6.9 tag-colour bug workaround
            return [e for e in s.map("Treeview", query_opt=option) if e[:2] != ("!disabled", "!selected")]
        s.map("Treeview", foreground=fixed_map("foreground"), background=fixed_map("background"))

    def _header(self):
        h = tk.Frame(self, bg=NAVY)
        h.pack(fill="x")
        left = tk.Frame(h, bg=NAVY)
        left.pack(side="left", padx=20, pady=12)
        tk.Label(left, text="✈  Route Finder  &  Tariff Calculator", bg=NAVY, fg="white",
                 font=(FONT, 18, "bold")).pack(anchor="w")
        tk.Label(left, text="Nested-dictionary city network  •  conditional booking rules  •  live fare quotes",
                 bg=NAVY, fg="#8FB0DD", font=(FONT, 9)).pack(anchor="w")
        tk.Label(h, text=date.today().strftime("Today: %a, %d %b %Y"), bg=NAVY, fg="#BFD0EA",
                 font=(FONT, 10)).pack(side="right", padx=20)
        tk.Frame(self, bg=ACCENT, height=3).pack(fill="x")

    # ── search tab ──────────────────────────────────────────────────────
    def _build_search_tab(self):
        t = self.tab_search
        t.columnconfigure(1, weight=1)
        t.rowconfigure(0, weight=1)
        form = card(t)
        form.grid(row=0, column=0, sticky="ns", padx=(12, 8), pady=12)
        right = tk.Frame(t, bg=BG)
        right.grid(row=0, column=1, sticky="nsew", padx=(0, 12), pady=12)
        self._build_form(form)
        self._build_results(right)

    def _lbl(self, parent, text, muted=False):
        return ttk.Label(parent, text=text, style="Muted.TLabel" if muted else "Card.TLabel")

    def _build_form(self, f):
        p = ttk.Frame(f, style="Card.TFrame", padding=16)
        p.pack(fill="both", expand=True)
        p.columnconfigure(0, weight=1)
        r = 0
        ttk.Label(p, text="Plan your trip", style="H.TLabel").grid(row=r, column=0, sticky="w"); r += 1

        ft = ttk.Frame(p, style="Card.TFrame")
        ft.grid(row=r, column=0, sticky="ew", pady=(10, 0)); r += 1
        ft.columnconfigure(0, weight=1); ft.columnconfigure(2, weight=1)
        self._lbl(ft, "From", True).grid(row=0, column=0, sticky="w")
        self._lbl(ft, "To", True).grid(row=0, column=2, sticky="w")
        self.cb_from = ttk.Combobox(ft, values=CITIES, state="readonly", width=13)
        self.cb_to = ttk.Combobox(ft, values=CITIES, state="readonly", width=13)
        self.cb_from.grid(row=1, column=0, sticky="ew")
        self.cb_to.grid(row=1, column=2, sticky="ew")
        ttk.Button(ft, text="⇄", width=3, style="Ghost.TButton", command=self.swap).grid(row=1, column=1, padx=6)

        self._lbl(p, "Travel mode", True).grid(row=r, column=0, sticky="w", pady=(12, 0)); r += 1
        mf = ttk.Frame(p, style="Card.TFrame")
        mf.grid(row=r, column=0, sticky="w"); r += 1
        self.mode_var = tk.StringVar(value="any")
        for txt, val in (("Any", "any"), ("✈ Flight", "flight"), ("≣ Train", "train")):
            ttk.Radiobutton(mf, text=txt, value=val, variable=self.mode_var,
                            style="Card.TRadiobutton").pack(side="left", padx=(0, 12))

        of = ttk.Frame(p, style="Card.TFrame")
        of.grid(row=r, column=0, sticky="ew", pady=(12, 0)); r += 1
        of.columnconfigure(0, weight=1); of.columnconfigure(1, weight=1)
        self._lbl(of, "Sort by", True).grid(row=0, column=0, sticky="w")
        self._lbl(of, "Max connections", True).grid(row=0, column=1, sticky="w", padx=(8, 0))
        self.cb_opt = ttk.Combobox(of, values=["Cheapest", "Fastest", "Fewest stops"], state="readonly", width=12)
        self.cb_stops = ttk.Combobox(of, values=["Direct only", "Up to 1 stop", "Up to 2 stops", "Up to 3 stops"],
                                     state="readonly", width=12)
        self.cb_opt.grid(row=1, column=0, sticky="ew")
        self.cb_stops.grid(row=1, column=1, sticky="ew", padx=(8, 0))

        self._lbl(p, "Travel date", True).grid(row=r, column=0, sticky="w", pady=(12, 0)); r += 1
        self.dt_travel = DateField(p, date.today() + timedelta(days=21))
        self.dt_travel.grid(row=r, column=0, sticky="w"); r += 1
        self.round_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(p, text="Round trip – return date", variable=self.round_var, style="Card.TCheckbutton",
                        command=self._toggle_return).grid(row=r, column=0, sticky="w", pady=(10, 0)); r += 1
        self.dt_return = DateField(p, date.today() + timedelta(days=26))
        self.dt_return.grid(row=r, column=0, sticky="w"); r += 1

        self._lbl(p, "Passengers", True).grid(row=r, column=0, sticky="w", pady=(12, 0)); r += 1
        pf = ttk.Frame(p, style="Card.TFrame")
        pf.grid(row=r, column=0, sticky="ew"); r += 1
        self.pax = {}
        for i, (key, text, lo, default) in enumerate((("adults", "Adults", 0, 1), ("children", "Child 2–11", 0, 0),
                                                       ("seniors", "Senior 60+", 0, 0), ("infants", "Infant <2", 0, 0))):
            pf.columnconfigure(i, weight=1)
            self._lbl(pf, text, True).grid(row=0, column=i, sticky="w")
            self.pax[key] = tk.IntVar(value=default)
            ttk.Spinbox(pf, from_=lo, to=12, width=4, textvariable=self.pax[key]).grid(row=1, column=i, sticky="w",
                                                                                         padx=(0, 6))

        cf = ttk.Frame(p, style="Card.TFrame")
        cf.grid(row=r, column=0, sticky="ew", pady=(12, 0)); r += 1
        cf.columnconfigure(0, weight=1); cf.columnconfigure(1, weight=1)
        self._lbl(cf, "Flight class", True).grid(row=0, column=0, sticky="w")
        self._lbl(cf, "Train class", True).grid(row=0, column=1, sticky="w", padx=(8, 0))
        self.cb_fcls = ttk.Combobox(cf, values=list(FLIGHT_CLASSES), state="readonly", width=14)
        self.cb_tcls = ttk.Combobox(cf, values=list(TRAIN_CLASSES), state="readonly", width=14)
        self.cb_fcls.grid(row=1, column=0, sticky="ew")
        self.cb_tcls.grid(row=1, column=1, sticky="ew", padx=(8, 0))

        self._lbl(p, "Promo code (optional)", True).grid(row=r, column=0, sticky="w", pady=(12, 0)); r += 1
        self.promo_var = tk.StringVar()
        ttk.Entry(p, textvariable=self.promo_var).grid(row=r, column=0, sticky="ew"); r += 1
        self._lbl(p, "Try: " + ", ".join(PROMOS), True).grid(row=r, column=0, sticky="w"); r += 1

        bf = ttk.Frame(p, style="Card.TFrame")
        bf.grid(row=r, column=0, sticky="ew", pady=(16, 0)); r += 1
        bf.columnconfigure(0, weight=1)
        ttk.Button(bf, text="Find routes  →", style="Accent.TButton", command=self.search).grid(row=0, column=0,
                                                                                                sticky="ew")
        ttk.Button(bf, text="Reset", style="Ghost.TButton", command=self.reset_form).grid(row=0, column=1, padx=(8, 0))

        self.note_lbl = tk.Label(p, text="", bg=CARD, fg="#9A6700", font=(FONT, 9), wraplength=330,
                                 justify="left", anchor="w")
        self.note_lbl.grid(row=r, column=0, sticky="ew", pady=(8, 0))

    def _toggle_return(self):
        self.dt_return.enable(self.round_var.get())

    def swap(self):
        a, b = self.cb_from.get(), self.cb_to.get()
        self.cb_from.set(b)
        self.cb_to.set(a)

    def reset_form(self):
        self.cb_from.set("Kolkata")
        self.cb_to.set("Mumbai")
        self.mode_var.set("any")
        self.cb_opt.set("Cheapest")
        self.cb_stops.set("Up to 2 stops")
        self.dt_travel.set(date.today() + timedelta(days=21))
        self.dt_return.set(date.today() + timedelta(days=26))
        self.round_var.set(False)
        self._toggle_return()
        for k, v in zip(("adults", "children", "seniors", "infants"), (1, 0, 0, 0)):
            self.pax[k].set(v)
        self.cb_fcls.set("Economy")
        self.cb_tcls.set("Sleeper (SL)")
        self.promo_var.set("")

    # results panel
    def _build_results(self, right):
        right.columnconfigure(0, weight=1)
        right.rowconfigure(0, weight=5)
        right.rowconfigure(1, weight=6)

        top = card(right)
        top.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        top.columnconfigure(0, weight=1); top.rowconfigure(1, weight=1)
        self.summary = tk.Label(top, text="No search yet", bg=CARD, fg=NAVY, font=(FONT, 11, "bold"),
                                anchor="w", padx=14, pady=10)
        self.summary.grid(row=0, column=0, columnspan=2, sticky="ew")
        cols = ("rank", "route", "modes", "stops", "km", "time", "fare", "tag")
        self.tree = ttk.Treeview(top, columns=cols, show="headings", selectmode="browse")
        for c, text, w, anchor in (("rank", "#", 40, "center"), ("route", "Route", 330, "w"),
                                   ("modes", "Modes", 90, "center"), ("stops", "Stops", 60, "center"),
                                   ("km", "Distance", 90, "e"), ("time", "Duration", 95, "e"),
                                   ("fare", "Total fare", 110, "e"), ("tag", "Highlights", 170, "w")):
            self.tree.heading(c, text=text)
            self.tree.column(c, width=w, anchor=anchor, stretch=(c == "route"))
        sb = ttk.Scrollbar(top, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.grid(row=1, column=0, sticky="nsew", padx=(1, 0), pady=(0, 1))
        sb.grid(row=1, column=1, sticky="ns", pady=(0, 1))
        self.tree.tag_configure("odd", background="#F6F9FD")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        bottom = tk.Frame(right, bg=BG)
        bottom.grid(row=1, column=0, sticky="nsew")
        bottom.columnconfigure(0, weight=5, uniform="b"); bottom.columnconfigure(1, weight=4, uniform="b")
        bottom.rowconfigure(0, weight=1)

        # details card
        det = card(bottom)
        det.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        det.columnconfigure(0, weight=1); det.rowconfigure(2, weight=1)
        hd = tk.Frame(det, bg=CARD)
        hd.grid(row=0, column=0, sticky="ew", padx=14, pady=(10, 0))
        hd.columnconfigure(0, weight=1)
        self.lbl_route = tk.Label(hd, text="Select a route", bg=CARD, fg=NAVY, font=(FONT, 11, "bold"), anchor="w")
        self.lbl_route.grid(row=0, column=0, sticky="w")
        self.lbl_total = tk.Label(hd, text="", bg=CARD, fg=ACCENT_DK, font=(FONT, 22, "bold"))
        self.lbl_total.grid(row=0, column=1, rowspan=2, sticky="e")
        self.lbl_per = tk.Label(hd, text="", bg=CARD, fg=MUTED, font=(FONT, 9), anchor="w")
        self.lbl_per.grid(row=1, column=0, sticky="w")
        ttk.Button(det, text="Export quote…", style="Ghost.TButton", command=self.export_quote).grid(
            row=3, column=0, sticky="e", padx=14, pady=8)

        dn = ttk.Notebook(det)
        dn.grid(row=2, column=0, sticky="nsew", padx=8, pady=(8, 0))
        fare_f, itin_f = tk.Frame(dn, bg=CARD), tk.Frame(dn, bg=CARD)
        dn.add(fare_f, text=" Fare breakdown ")
        dn.add(itin_f, text=" Itinerary ")
        for fr in (fare_f, itin_f):
            fr.columnconfigure(0, weight=1); fr.rowconfigure(0, weight=1)
        self.fare_tree = ttk.Treeview(fare_f, columns=("item", "amt"), show="headings", selectmode="none")
        self.fare_tree.heading("item", text="Item"); self.fare_tree.heading("amt", text="Amount")
        self.fare_tree.column("item", width=330, anchor="w"); self.fare_tree.column("amt", width=100, anchor="e",
                                                                                    stretch=False)
        fs = ttk.Scrollbar(fare_f, orient="vertical", command=self.fare_tree.yview)
        self.fare_tree.configure(yscrollcommand=fs.set)
        self.fare_tree.grid(row=0, column=0, sticky="nsew"); fs.grid(row=0, column=1, sticky="ns")
        self.fare_tree.tag_configure("neg", foreground=OK)
        self.fare_tree.tag_configure("pos", foreground=WARN)
        self.fare_tree.tag_configure("fee", foreground="#9A6700")
        self.fare_tree.tag_configure("tax", foreground=MUTED)
        self.fare_tree.tag_configure("total", background="#DDF7F3", foreground=NAVY, font=(FONT, 10, "bold"))

        self.itin_tree = ttk.Treeview(itin_f, columns=("leg", "mode", "km", "time", "fare"), show="headings",
                                      selectmode="none")
        for c, text, w, an in (("leg", "Leg", 170, "w"), ("mode", "Mode", 80, "w"), ("km", "Distance", 75, "e"),
                               ("time", "Time", 70, "e"), ("fare", "Fare / adult", 90, "e")):
            self.itin_tree.heading(c, text=text)
            self.itin_tree.column(c, width=w, anchor=an, stretch=(c == "leg"))
        self.itin_tree.grid(row=0, column=0, sticky="nsew")
        self.itin_tree.tag_configure("flight", foreground="#B46A00")
        self.itin_tree.tag_configure("train", foreground=ACCENT_DK)
        self.itin_tree.tag_configure("layover", foreground=MUTED, background="#F6F9FD")

        # map card
        mp = card(bottom)
        mp.grid(row=0, column=1, sticky="nsew")
        mp.columnconfigure(0, weight=1); mp.rowconfigure(1, weight=1)
        tk.Label(mp, text="Network map   (click = set From · right-click = set To)", bg=CARD, fg=NAVY,
                 font=(FONT, 10, "bold"), anchor="w", padx=12, pady=8).grid(row=0, column=0, sticky="ew")
        self.map = tk.Canvas(mp, bg="#0F2747", highlightthickness=0)
        self.map.grid(row=1, column=0, sticky="nsew", padx=1, pady=(0, 1))
        self.map.bind("<Configure>", lambda e: self.redraw_map())
        self.map.bind("<Button-1>", lambda e: self._map_click(e, "from"))
        self.map.bind("<Button-2>", lambda e: self._map_click(e, "to"))
        self.map.bind("<Button-3>", lambda e: self._map_click(e, "to"))

    # ── searching ───────────────────────────────────────────────────────
    def _read_booking(self) -> Booking:
        today = date.today()
        try:
            td = self.dt_travel.get()
        except ValueError:
            raise ValueError("The travel date is not a valid calendar date.")
        if td < today:
            raise ValueError("The travel date is in the past.")
        rd = None
        if self.round_var.get():
            try:
                rd = self.dt_return.get()
            except ValueError:
                raise ValueError("The return date is not a valid calendar date.")
            if rd <= td:
                raise ValueError("The return date must be after the travel date.")
        try:
            n = {k: v.get() for k, v in self.pax.items()}
        except tk.TclError:
            raise ValueError("Passenger counts must be whole numbers.")
        if any(v < 0 for v in n.values()):
            raise ValueError("Passenger counts cannot be negative.")
        if n["adults"] + n["seniors"] < 1:
            raise ValueError("At least one adult or senior must travel (children and infants need an escort).")
        if n["infants"] > n["adults"] + n["seniors"]:
            raise ValueError("Each infant needs its own adult/senior lap – infants cannot exceed adults + seniors.")
        if n["adults"] + n["children"] + n["seniors"] > 12:
            raise ValueError("A single booking can include at most 12 paying passengers.")
        return Booking(td, rd, n["adults"], n["children"], n["seniors"], n["infants"],
                       self.cb_fcls.get(), self.cb_tcls.get(), self.promo_var.get(), today)

    def search(self):
        try:
            b = self._read_booking()
        except ValueError as e:
            messagebox.showerror("Check your inputs", str(e))
            return
        src, dst = self.cb_from.get(), self.cb_to.get()
        if not src or not dst:
            messagebox.showerror("Check your inputs", "Please choose both From and To cities.")
            return
        if src == dst:
            messagebox.showerror("Check your inputs", "From and To must be different cities.")
            return

        wanted = {"flight", "train"} if self.mode_var.get() == "any" else {self.mode_var.get()}
        dates = [b.travel_date] + ([b.return_date] if b.return_date else [])
        allowed, notes = set(), []
        for m in wanted:
            if all((d - b.today).days <= BOOKING_WINDOW[m] for d in dates):
                allowed.add(m)
            else:
                notes.append(f"{MODE_NAME[m]} bookings open only {BOOKING_WINDOW[m]} days ahead – "
                             f"{MODE_NAME[m].lower()} options hidden.")
        if not allowed:
            self.note_lbl.config(text="\n".join(notes))
            messagebox.showwarning("Outside the booking window", "\n".join(notes))
            return

        max_legs = self.cb_stops.current() + 1
        found = find_routes(src, dst, allowed, max_legs, b)
        self.last_booking = b
        opt = self.cb_opt.get()
        key = {"Cheapest": lambda x: (x[1].total, x[0].travel_hours),
               "Fastest": lambda x: (x[0].travel_hours, x[1].total),
               "Fewest stops": lambda x: (x[0].stops, x[1].total)}[opt]
        found.sort(key=key)
        self.results = found[:25]
        if self.results:
            notes += self.results[0][1].notes
        self.note_lbl.config(text="\n".join(notes))

        self.tree.delete(*self.tree.get_children())
        self.active = None
        if not self.results:
            self.summary.config(text=f"No {'/'.join(sorted(allowed))} connection found from {src} to {dst} "
                                     f"within {self.cb_stops.get().lower()}.")
            self.status.set("No routes found – try allowing more connections or another travel mode.")
            self.lbl_route.config(text="No routes"); self.lbl_total.config(text=""); self.lbl_per.config(text="")
            self.fare_tree.delete(*self.fare_tree.get_children()); self.itin_tree.delete(*self.itin_tree.get_children())
            self.redraw_map()
            return

        cheapest = min(self.results, key=lambda x: x[1].total)
        fastest = min(self.results, key=lambda x: x[0].travel_hours)
        for i, (route, q) in enumerate(self.results):
            tags = []
            if route is cheapest[0] and q is cheapest[1]:
                tags.append("★ Cheapest")
            if route is fastest[0] and q is fastest[1]:
                tags.append("⚡ Fastest")
            if route.stops == 0:
                tags.append("Direct")
            self.tree.insert("", "end", iid=str(i), tags=("odd",) if i % 2 else (), values=(
                i + 1, " → ".join(route.cities), " ".join(ICON[l.mode] for l in route.legs), route.stops,
                f"{route.km:,} km", fmt_h(route.travel_hours), inr(q.total), "  ".join(tags)))
        self.summary.config(text=f"{len(self.results)} routes  ·  {src} → {dst}  ·  sorted by {opt.lower()}"
                                 f"  ·  {b.travellers} traveller(s)")
        self.status.set(f"Found {len(found)} option(s); showing the top {len(self.results)}.")
        self.tree.selection_set("0")
        self.tree.focus("0")

    def _on_select(self, _=None):
        sel = self.tree.selection()
        if sel:
            route, quote = self.results[int(sel[0])]
            self.show_details(route, quote)

    def show_details(self, route: Route, quote: Quote):
        b = self.last_booking
        self.active = (route, quote)
        self.lbl_route.config(text=" → ".join(route.cities))
        self.lbl_total.config(text=inr(quote.total))
        self.lbl_per.config(text=f"≈ {inr(quote.total / b.travellers)} per traveller  ·  "
                                 f"{route.stops} stop(s)  ·  {fmt_h(route.travel_hours)}"
                                 f"{'  ·  round trip' if b.return_date else ''}")
        self.fare_tree.delete(*self.fare_tree.get_children())
        for label, amt, kind in quote.lines:
            tag, shown = kind, inr(amt)
            if kind == "adj":
                tag = "neg" if amt < 0 else "pos"
                shown = inr(amt) if amt < 0 else f"+{inr(amt)}"
            elif kind in ("fee", "tax"):
                shown = f"+{inr(amt)}"
            self.fare_tree.insert("", "end", values=(label, shown), tags=(tag,))
        self.itin_tree.delete(*self.itin_tree.get_children())
        for i, l in enumerate(route.legs):
            self.itin_tree.insert("", "end", tags=(l.mode,), values=(
                f"{l.src} → {l.dst}", f"{ICON[l.mode]} {MODE_NAME[l.mode]}", f"{l.km:,} km", fmt_h(l.hours),
                inr(l.fare * class_mult(l.mode, b))))
            if i < len(route.legs) - 1:
                self.itin_tree.insert("", "end", tags=("layover",), values=(
                    f"   ⏱ Transfer at {l.dst}", "", "", fmt_h(route.layovers[i]), ""))
        self.redraw_map()

    # ── map ─────────────────────────────────────────────────────────────
    def redraw_map(self):
        c = self.map
        if self.anim_job:
            self.after_cancel(self.anim_job)
            self.anim_job = None
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        if w < 80 or h < 80:
            return
        pad, lon0, lon1, lat0, lat1 = 44, 68.0, 93.0, 8.0, 32.0
        self.city_xy = {n: (pad + (lon - lon0) / (lon1 - lon0) * (w - 2 * pad),
                            pad + (lat1 - lat) / (lat1 - lat0) * (h - 2 * pad - 14))
                        for n, (lon, lat) in COORDS.items()}
        for a in NETWORK:
            for b, modes in NETWORK[a].items():
                if a < b and a in self.city_xy and b in self.city_xy:
                    x1, y1 = self.city_xy[a]; x2, y2 = self.city_xy[b]
                    c.create_line(x1, y1, x2, y2, fill="#2F4F7F", width=1,
                                  dash=(3, 4) if set(modes) == {"flight"} else None)
        route = self.active[0] if self.active else None
        on_route = set(route.cities) if route else set()
        if route:
            for l in route.legs:
                x1, y1 = self.city_xy[l.src]; x2, y2 = self.city_xy[l.dst]
                c.create_line(x1, y1, x2, y2, fill=AMBER if l.mode == "flight" else "#2EE6D0", width=4,
                              dash=(9, 5) if l.mode == "flight" else None, capstyle="round")
        for name, (x, y) in self.city_xy.items():
            if name in on_route:
                col = "#2ED47A" if name == route.cities[0] else "#FF6B6B" if name == route.cities[-1] else "#FFFFFF"
                c.create_oval(x - 8, y - 8, x + 8, y + 8, fill=col, outline="white", width=2)
                c.create_text(x + 11, y - 11, text=name, fill="white", anchor="w", font=(FONT, 9, "bold"))
            else:
                c.create_oval(x - 4, y - 4, x + 4, y + 4, fill="#7FA6D9", outline="#0F2747")
                c.create_text(x + 8, y - 8, text=name, fill="#9DB4D6", anchor="w", font=(FONT, 8))
        # legend
        ly = h - 14
        c.create_line(12, ly, 38, ly, fill="#2EE6D0", width=4); c.create_text(44, ly, text="Train", fill="#BFD0EA",
                                                                              anchor="w", font=(FONT, 8))
        c.create_line(92, ly, 118, ly, fill=AMBER, width=4, dash=(9, 5)); c.create_text(124, ly, text="Flight",
                                                                                         fill="#BFD0EA", anchor="w",
                                                                                         font=(FONT, 8))
        if route:
            self.anim_pts = [self.city_xy[n] for n in route.cities]
            self.anim_item = c.create_oval(0, 0, 0, 0, fill="white", outline=ACCENT, width=2)
            self.anim_t = 0.0
            self._anim_step()

    def _point_at(self, t):
        pts = self.anim_pts
        seg = [((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5 for (x1, y1), (x2, y2) in zip(pts, pts[1:])]
        total = sum(seg) or 1.0
        dist = t * total
        for (x1, y1), (x2, y2), s in zip(pts, pts[1:], seg):
            if dist <= s:
                f = dist / s if s else 0
                return x1 + (x2 - x1) * f, y1 + (y2 - y1) * f
            dist -= s
        return pts[-1]

    def _anim_step(self):
        if not self.anim_pts or self.anim_item is None:
            return
        self.anim_t = (self.anim_t + 0.008) % 1.0
        x, y = self._point_at(self.anim_t)
        self.map.coords(self.anim_item, x - 6, y - 6, x + 6, y + 6)
        self.anim_job = self.after(30, self._anim_step)

    def _map_click(self, event, which):
        best, dist = None, 18
        for name, (x, y) in self.city_xy.items():
            d = ((x - event.x) ** 2 + (y - event.y) ** 2) ** 0.5
            if d < dist:
                best, dist = name, d
        if best:
            (self.cb_from if which == "from" else self.cb_to).set(best)
            self.status.set(f"{'From' if which == 'from' else 'To'} set to {best}. Press “Find routes”.")

    # ── export ──────────────────────────────────────────────────────────
    def export_quote(self):
        if not self.active:
            messagebox.showinfo("Nothing to export", "Run a search and select a route first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".txt", initialfile="trip_quote.txt",
                                            filetypes=[("Text file", "*.txt")])
        if not path:
            return
        route, q = self.active
        b = self.last_booking
        out = ["TRIP QUOTE", "=" * 60, f"Route      : {' -> '.join(route.cities)}",
               f"Travel     : {b.travel_date:%d %b %Y}" + (f"   Return: {b.return_date:%d %b %Y}" if b.return_date else ""),
               f"Passengers : {b.adults} adult, {b.children} child, {b.seniors} senior, {b.infants} infant",
               f"Duration   : {fmt_h(route.travel_hours)}   Distance: {route.km:,} km", "", "ITINERARY", "-" * 60]
        for i, l in enumerate(route.legs):
            out.append(f"{l.src} -> {l.dst}  [{MODE_NAME[l.mode]}]  {l.km:,} km  {fmt_h(l.hours)}")
            if i < len(route.legs) - 1:
                out.append(f"   transfer at {l.dst}: {fmt_h(route.layovers[i])}")
        out += ["", "FARE BREAKDOWN", "-" * 60]
        out += [f"{label:<48}{inr(a):>12}" for label, a, _ in q.lines]
        try:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("\n".join(out) + "\n")
            self.status.set(f"Quote saved to {path}")
        except OSError as e:
            messagebox.showerror("Could not save", str(e))

    # ── network explorer tab ────────────────────────────────────────────
    def _build_network_tab(self):
        t = self.tab_network
        t.columnconfigure(0, weight=3); t.columnconfigure(1, weight=2); t.rowconfigure(0, weight=1)
        left = card(t)
        left.grid(row=0, column=0, sticky="nsew", padx=(12, 8), pady=12)
        left.columnconfigure(0, weight=1); left.rowconfigure(1, weight=1)
        tk.Label(left, text="Nested dictionary:  NETWORK[city][neighbour][mode]", bg=CARD, fg=NAVY,
                 font=(FONT, 11, "bold"), anchor="w", padx=14, pady=10).grid(row=0, column=0, sticky="ew")
        self.net_tree = ttk.Treeview(left, columns=("km", "hours", "fare"), show="tree headings")
        self.net_tree.heading("#0", text="City  →  Neighbour  →  Mode")
        for c, text in (("km", "Distance"), ("hours", "Time"), ("fare", "Base fare")):
            self.net_tree.heading(c, text=text)
            self.net_tree.column(c, width=100, anchor="e", stretch=False)
        self.net_tree.column("#0", width=300)
        ns = ttk.Scrollbar(left, orient="vertical", command=self.net_tree.yview)
        self.net_tree.configure(yscrollcommand=ns.set)
        self.net_tree.grid(row=1, column=0, sticky="nsew", padx=(1, 0), pady=(0, 1)); ns.grid(row=1, column=1, sticky="ns")

        right = card(t)
        right.grid(row=0, column=1, sticky="nsew", padx=(0, 12), pady=12)
        p = ttk.Frame(right, style="Card.TFrame", padding=16)
        p.pack(fill="both", expand=True)
        p.columnconfigure(0, weight=1); p.columnconfigure(1, weight=1)
        ttk.Label(p, text="Network statistics", style="H.TLabel").grid(row=0, column=0, columnspan=2, sticky="w")
        self.stats_lbl = tk.Label(p, text="", bg=CARD, fg=TEXT, font=(FONT, 10), justify="left", anchor="w")
        self.stats_lbl.grid(row=1, column=0, columnspan=2, sticky="w", pady=(6, 16))
        ttk.Label(p, text="Add / update / remove a connection", style="H.TLabel").grid(row=2, column=0, columnspan=2,
                                                                                         sticky="w")
        self._lbl(p, "City A", True).grid(row=3, column=0, sticky="w", pady=(10, 0))
        self._lbl(p, "City B", True).grid(row=3, column=1, sticky="w", pady=(10, 0), padx=(8, 0))
        self.n_a = ttk.Combobox(p, values=CITIES, state="readonly"); self.n_a.grid(row=4, column=0, sticky="ew")
        self.n_b = ttk.Combobox(p, values=CITIES, state="readonly"); self.n_b.grid(row=4, column=1, sticky="ew", padx=(8, 0))
        self._lbl(p, "Mode", True).grid(row=5, column=0, sticky="w", pady=(10, 0))
        self.n_mode = ttk.Combobox(p, values=["flight", "train"], state="readonly"); self.n_mode.grid(row=6, column=0, sticky="ew")
        self._lbl(p, "Distance (km)", True).grid(row=7, column=0, sticky="w", pady=(10, 0))
        self._lbl(p, "Time (hours)", True).grid(row=7, column=1, sticky="w", pady=(10, 0), padx=(8, 0))
        self.n_km, self.n_hr, self.n_fare = tk.StringVar(), tk.StringVar(), tk.StringVar()
        ttk.Entry(p, textvariable=self.n_km).grid(row=8, column=0, sticky="ew")
        ttk.Entry(p, textvariable=self.n_hr).grid(row=8, column=1, sticky="ew", padx=(8, 0))
        self._lbl(p, "Base fare (₹, Economy / Sleeper)", True).grid(row=9, column=0, columnspan=2, sticky="w", pady=(10, 0))
        ttk.Entry(p, textvariable=self.n_fare).grid(row=10, column=0, columnspan=2, sticky="ew")
        bf = ttk.Frame(p, style="Card.TFrame")
        bf.grid(row=11, column=0, columnspan=2, sticky="ew", pady=(16, 0))
        bf.columnconfigure(0, weight=1)
        ttk.Button(bf, text="Add / update link", style="Accent.TButton", command=self._net_apply).grid(row=0, column=0, sticky="ew")
        ttk.Button(bf, text="Remove", style="Ghost.TButton", command=self._net_remove).grid(row=0, column=1, padx=(8, 0))
        self.n_a.set("Delhi"); self.n_b.set("Pune"); self.n_mode.set("flight")
        self.n_km.set("1200"); self.n_hr.set("2.0"); self.n_fare.set("4800")
        self.refresh_network()

    def refresh_network(self):
        self.net_tree.delete(*self.net_tree.get_children())
        for city in sorted(NETWORK):
            node = self.net_tree.insert("", "end", text=f"{city}   ({len(NETWORK[city])} links)")
            for nb in sorted(NETWORK[city]):
                sub = self.net_tree.insert(node, "end", text=f"→ {nb}")
                for mode, d in NETWORK[city][nb].items():
                    self.net_tree.insert(sub, "end", text=f"{ICON[mode]} {MODE_NAME[mode]}",
                                         values=(f"{d['km']:,} km", fmt_h(d["hours"]), inr(d["fare"])))
        pairs = sum(len(v) for v in NETWORK.values()) // 2
        fl = sum(1 for a in NETWORK for b in NETWORK[a] if "flight" in NETWORK[a][b]) // 2
        tr = sum(1 for a in NETWORK for b in NETWORK[a] if "train" in NETWORK[a][b]) // 2
        self.stats_lbl.config(text=f"Cities: {len(NETWORK)}\nConnected city pairs: {pairs}\n"
                                   f"Flight routes: {fl}\nTrain routes: {tr}")

    def _net_apply(self):
        a, b, m = self.n_a.get(), self.n_b.get(), self.n_mode.get()
        try:
            km, hrs, fare = int(self.n_km.get()), float(self.n_hr.get()), int(self.n_fare.get())
        except ValueError:
            messagebox.showerror("Invalid values", "Distance and fare must be whole numbers; time may be decimal.")
            return
        if not a or not b or not m or a == b:
            messagebox.showerror("Invalid link", "Choose two different cities and a mode.")
            return
        if km <= 0 or hrs <= 0 or fare <= 0:
            messagebox.showerror("Invalid values", "All values must be greater than zero.")
            return
        NETWORK[a].setdefault(b, {})[m] = _e(km, hrs, fare)
        NETWORK[b].setdefault(a, {})[m] = _e(km, hrs, fare)
        self._net_changed(f"{MODE_NAME[m]} link {a} ⇄ {b} saved.")

    def _net_remove(self):
        a, b, m = self.n_a.get(), self.n_b.get(), self.n_mode.get()
        if m in NETWORK.get(a, {}).get(b, {}):
            for x, y in ((a, b), (b, a)):
                del NETWORK[x][y][m]
                if not NETWORK[x][y]:
                    del NETWORK[x][y]
            self._net_changed(f"{MODE_NAME[m]} link {a} ⇄ {b} removed.")
        else:
            messagebox.showinfo("Nothing to remove", f"There is no {m} link between {a} and {b}.")

    def _net_changed(self, msg):
        self.refresh_network()
        self.redraw_map()
        self.status.set(msg + "  Press “Find routes” to refresh results.")

    # ── fare rules tab ──────────────────────────────────────────────────
    def _build_rules_tab(self):
        t = self.tab_rules
        t.columnconfigure(0, weight=1); t.rowconfigure(0, weight=1)
        box = card(t)
        box.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)
        box.columnconfigure(0, weight=1); box.rowconfigure(0, weight=1)
        txt = tk.Text(box, wrap="word", bg=CARD, fg=TEXT, relief="flat", padx=28, pady=20, font=(FONT, 10),
                      spacing1=2, spacing3=2)
        sb = ttk.Scrollbar(box, orient="vertical", command=txt.yview)
        txt.configure(yscrollcommand=sb.set)
        txt.grid(row=0, column=0, sticky="nsew"); sb.grid(row=0, column=1, sticky="ns")
        txt.tag_configure("h1", font=(FONT, 16, "bold"), foreground=NAVY, spacing3=8)
        txt.tag_configure("h2", font=(FONT, 11, "bold"), foreground=ACCENT_DK, spacing1=14)
        txt.tag_configure("mono", font=("Consolas", 10), foreground=TEXT, lmargin1=16, lmargin2=16)
        txt.tag_configure("muted", foreground=MUTED)

        def h1(s): txt.insert("end", s + "\n", "h1")
        def h2(s): txt.insert("end", s + "\n", "h2")
        def p(s): txt.insert("end", s + "\n")
        def m(s): txt.insert("end", s + "\n", "mono")

        h1("How every tariff is calculated")
        p("Rules are applied top to bottom. Each rule is shown as its own line in the fare breakdown.")
        h2("1 · Base fare and class")
        p("Every leg has a base adult fare (Economy / Sleeper) stored in the network dictionary, multiplied by the class factor.")
        for k, (mult, gst) in FLIGHT_CLASSES.items():
            m(f"✈  {k:<18} ×{mult:<5g} GST {gst * 100:g}%")
        for k, (mult, gst) in TRAIN_CLASSES.items():
            m(f"≣  {k:<18} ×{mult:<5g} GST {gst * 100:g}%")
        h2("2 · Passenger type (share of the adult fare)")
        for mode in ("flight", "train"):
            f = PAX_FACTORS[mode]
            m(f"{ICON[mode]}  adult {f['adult']:.0%} · child {f['child']:.0%} · senior {f['senior']:.0%} · infant {f['infant']:.0%}")
        p("An infant needs an adult/senior; children cannot travel alone; at most 12 paying passengers per booking.")
        h2("3 · Advance-purchase rule (days before departure)")
        for mode in ("flight", "train"):
            parts = []
            for i, (days, pct) in enumerate(ADVANCE_RULES[mode]):
                hi = ADVANCE_RULES[mode][i - 1][0] - 1 if i else None
                span = f"{days}+" if hi is None else (f"{days}" if hi == days else f"{days}–{hi}")
                parts.append(f"{span}d: {pct:+.0%}")
            m(f"{ICON[mode]}  " + "  |  ".join(parts))
        h2("4 · Season and weekday")
        p("Peak windows: 10 Oct–15 Nov and 20 Dec–5 Jan. Friday / Sunday departures cost a little more.")
        m(f"✈  peak +{PEAK_SURCHARGE['flight']:.0%}   Fri/Sun +{WEEKEND_SURCHARGE['flight']:.0%}")
        m(f"≣  peak +{PEAK_SURCHARGE['train']:.0%}   Fri/Sun +{WEEKEND_SURCHARGE['train']:.0%}")
        h2("5 · Group and round-trip discounts")
        m("Group (paying passengers): " + "  |  ".join(f"{n}+ → {pct:+.0%}" for n, pct in GROUP_RULES))
        m(f"Round trip: ✈ {ROUND_TRIP_DISCOUNT['flight']:+.0%}   ≣ {ROUND_TRIP_DISCOUNT['train']:+.0%}")
        h2("6 · Promo codes (validated against the running fare)")
        for code, desc in PROMOS.items():
            m(f"{code:<10} {desc}")
        h2("7 · Fees, transfers and taxes")
        m(f"Convenience fee per paying passenger, per journey: ✈ ₹{CONVENIENCE_FEE['flight']}  ≣ ₹{CONVENIENCE_FEE['train']}")
        m(f"Transfer handling fee: ₹{TRANSFER_FEE_SAME_MODE} same mode · ₹{TRANSFER_FEE_MIXED_MODE} mixed flight/train")
        m(f"Layover assumed: {LAYOVER_SAME_MODE:g} h same mode · {LAYOVER_MIXED_MODE:g} h mixed")
        m("GST is charged on the discounted fare, per the class table above.")
        h2("8 · Booking window")
        m(f"✈ opens {BOOKING_WINDOW['flight']} days ahead   ≣ opens {BOOKING_WINDOW['train']} days ahead")
        p("Modes that are not yet open for the chosen date(s) are hidden automatically.")
        p("\nAll fares and rules in this demo are illustrative, not real airline / railway tariffs.")
        txt.configure(state="disabled")

    def _close(self):
        if self.anim_job:
            self.after_cancel(self.anim_job)
        self.destroy()


if __name__ == "__main__":
    App().mainloop()
