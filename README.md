# ✈ Flight / Train Route Finder & Tariff Calculator

A desktop application built with **Python** and **tkinter** that searches transit connections across a city network stored in **nested dictionaries** and calculates trip tariffs using **conditional booking rules**.

> ![Screenshot](screenshot.png)
> *Add a screenshot of the running app here (save it as `screenshot.png` next to this file).*

---

## Features

| Area | What it does |
|------|--------------|
| **Route search** | Finds direct and connecting routes (up to 3 stops) with a depth-first search over the network dictionary |
| **Mode mixing** | Builds cheapest-mix, fastest-mix, all-flight and all-train variants of every path |
| **Sorting** | Cheapest, Fastest, or Fewest stops, with ★ Cheapest / ⚡ Fastest / Direct highlights |
| **Tariff engine** | Class, passenger type, advance purchase, season, weekday, group size, round trip, promo codes, fees and GST |
| **Itinerary** | Leg-by-leg details with transfer times |
| **Fare breakdown** | Every rule shown as its own colour-coded line, plus total and cost per traveller |
| **Network map** | Canvas map with the selected route highlighted and animated; click a city to set From, right-click to set To |
| **Network Explorer** | Browse the nested dictionary as a tree; add, update or remove links live |
| **Fare Rules tab** | Rules shown in the app, generated from the same tables the calculator uses |
| **Export** | Save the selected quote as a text file |

## Requirements

- Python **3.8 or newer**
- `tkinter` (included with the standard Python installers for Windows and macOS)
  - On Debian/Ubuntu: `sudo apt install python3-tk`

No third-party packages are needed.

## Getting started

```bash
git clone https://github.com/YOUR-USERNAME/route-finder-tariff-calculator.git
cd route-finder-tariff-calculator
python route_finder.py
```

## How to use

1. Pick **From** and **To** cities (or click them on the map).
2. Choose the travel mode, sort order and maximum connections.
3. Set the travel date, and tick **Round trip** if needed.
4. Enter the number of adults, children, seniors and infants, and choose the flight and train classes.
5. Optionally enter a promo code.
6. Click **Find routes**, then select any row to see its fare breakdown, itinerary and map.

## How it works

### Network as nested dictionaries

```python
NETWORK = {
    "Delhi": {
        "Mumbai": {
            "flight": {"km": 1150, "hours": 2.1, "fare": 5200},
            "train":  {"km": 1384, "hours": 16.0, "fare": 1000},
        },
        ...
    },
    ...
}
```

`NETWORK[city][neighbour][mode]` holds distance, travel time and the base adult fare (Economy / Sleeper). Only one direction is written by hand; `_symmetrize()` mirrors every link.

### Route search

1. A depth-first search lists every simple path from source to destination within the allowed number of legs.
2. For each path, mode combinations are built: cheapest per leg, fastest per leg, all-flight and all-train.
3. Every candidate is priced by the tariff engine and the list is sorted by the chosen criterion.

### Tariff rules (applied in this order)

1. Base fare × class multiplier × passenger-type share
2. Advance-purchase discount or last-minute surcharge
3. Peak-season surcharge (10 Oct–15 Nov, 20 Dec–5 Jan) and Friday/Sunday surcharge
4. Group discount (4, 6 and 10+ paying passengers)
5. Round-trip discount
6. Promo code (`WELCOME10`, `TRAIN15`, `FLYHIGH`, `STUDENT5`), each with its own conditions
7. Convenience fee per passenger and transfer fee per connection
8. GST by class

Flights open for booking 330 days ahead and trains 120 days ahead; a mode outside its window is hidden automatically. Children and infants must travel with an adult or senior.

> All fares and rules are illustrative and are **not** real airline or railway tariffs.

## Project structure

```
route-finder-tariff-calculator/
├── route_finder.py   # the whole application
├── README.md
├── screenshot.png    # add your own
└── .gitignore
```

Inside `route_finder.py`:

| Section | Contents |
|---------|----------|
| 1 | `NETWORK` nested dictionary, `COORDS`, `_symmetrize()` |
| 2 | Booking-rule tables (classes, passenger shares, advance rules, fees, promos) |
| 3 | `Leg`, `Route`, `Booking`, `Quote`, `price_trip()`, `find_routes()` |
| 4 | tkinter UI: `DateField`, `App` and its tabs |

## Customising

- **Add cities or links:** use the Network Explorer tab, or edit `NETWORK` and `COORDS`.
- **Change tariffs:** edit the constants in section 2 (for example `ADVANCE_RULES`, `GROUP_RULES`, `PROMOS`). The Fare Rules tab updates automatically.

## Limitations

- The network is a small, hand-built sample of 15 cities.
- Fares are static; there is no live availability or seat inventory.
- Network edits made in the app are not saved after closing it.

## Roadmap

- [ ] Save and load the network as JSON
- [ ] Dijkstra mode for large networks
- [ ] Seat-availability simulation
- [ ] PDF ticket export
- [ ] Unit tests for the tariff engine

## Author

**[Your Name]** · [LinkedIn](https://www.linkedin.com/) · [GitHub](https://github.com/)

## License

Released under the MIT License. Add a `LICENSE` file if you want to publish under it.
