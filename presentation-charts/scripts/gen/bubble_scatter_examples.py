"""src/gen/bubble_scatter_examples.py - ready-made inputs for bubble_scatter.py (new data, never gallery data).
    python src/gen/bubble_scatter.py --example bubble_typical --out <folder outside the repo>\\bs.json
EXAMPLES[name] = {"charts": [ {title, subtitle, source, xy, plot_area?} ]}"""

BUBBLE_TYPICAL = {"charts": [{
    "title": "Market attractiveness", "subtitle": "Bubble size is revenue", "source": "Source: company filings",
    "xy": {"kind": "bubble",
           "series": [{"name": "Software", "color": "43C2D1"}, {"name": "Hardware", "color": "C4EB5E"}, {"name": "Services", "color": "F37021"}],
           "points": [{"x": 12, "y": 24, "size": 900, "series": "Software", "label": "Alpha"},
                      {"x": 25, "y": 14, "size": 450, "series": "Software", "label": "Beta"},
                      {"x": 8, "y": 6, "size": 300, "series": "Hardware", "label": "Gamma"},
                      {"x": 34, "y": 30, "size": 1500, "series": "Hardware", "label": "Delta Corp"},
                      {"x": 20, "y": -4, "size": 120, "series": "Services", "label": "Eps"},
                      {"x": 40, "y": 10, "size": 600, "series": "Services", "label": "Zeta Holdings"}],
           "axes": {"x": {"title": "Market share (%)"}, "y": {"title": "Growth (%)", "format": {"decimals": 0, "suffix": "%"}}},
           "size_key": {"value": 1000, "lines": ["$1,000M", "Revenue"]}}}]}

BUBBLE_QUADRANT = {"charts": [{
    "title": "Portfolio review", "subtitle": "Where to invest, fix or exit", "source": "Source: internal analysis",
    "xy": {"kind": "bubble", "style": {"font": "CENTURY GOTHIC", "label_pt": 10},
           "axes": {"x": {"min": 0, "max": 2, "title": "Cost index"}, "y": {"min": 0, "max": 2, "title": "Revenue index"}},
           "plot_lines": [{"orient": "h", "value": 1}, {"orient": "v", "value": 1}],
           "points": [{"x": 0.5, "y": 1.5, "size": 1700, "color": "2E736C", "label": "North"},
                      {"x": 1.4, "y": 1.7, "size": 1700, "color": "379CB7", "label": "South"},
                      {"x": 0.5, "y": 0.4, "size": 700, "color": "318C7F", "label": "East"},
                      {"x": 1.5, "y": 0.5, "size": 1100, "color": "52C3DD", "label": "West"}],
           "labels": [{"lines": ["Invest"], "at": [[0.05, 1.9]]}, {"lines": ["Fix"], "at": [[1.55, 1.9]]},
                      {"lines": ["Harvest"], "at": [[0.05, 0.1]]}, {"lines": ["Exit"], "at": [[1.7, 0.1]]}],
           "bubble_outline": {"color": "FFFFFF", "width_pt": 1.27},
           "size_key": {"value": 1000, "lines": ["1,000", "Units"]}}}]}

SCATTER_TREND = {"charts": [{
    "title": "Income and life expectancy", "subtitle": "Countries, 2022", "source": "Source: World Bank",
    "xy": {"kind": "scatter", "axes": {"x": {"scale": "log", "title": "GDP per capita ($, log scale)"},
                                       "y": {"title": "Life expectancy (years)"}},
           "points": [{"x": 900, "y": 62, "label": "Chad"}, {"x": 2500, "y": 66, "label": "Kenya"}, {"x": 6000, "y": 71, "label": "Peru"},
                      {"x": 12000, "y": 75, "label": "Mexico"}, {"x": 30000, "y": 80, "label": "Spain"}, {"x": 62000, "y": 79, "label": "USA"},
                      {"x": 3600, "y": 69, "label": "India"}, {"x": 9500, "y": 77, "label": "China"}, {"x": 45000, "y": 83, "label": "Japan"}],
           "trend_lines": [{"fit": "linear", "pen": {"color": "7F7F7F", "width_pt": 2.0}}]}}]}

SCATTER_SERIES = {"charts": [{
    "title": "Cost versus quality by region", "subtitle": "Each dot is a plant", "source": "Source: operations data",
    "xy": {"kind": "scatter",
           "series": [{"name": "Europe", "color": "43C2D1"}, {"name": "Asia", "color": "F37021"}, {"name": "Americas", "color": "A9CF41"}],
           "axes": {"x": {"title": "Unit cost ($)", "format": {"prefix": "$", "decimals": 0}}, "y": {"title": "Defect rate (%)"}},
           "marker": {"shape": "circle", "size_pt": 6},
           "points": [{"x": 12 + (3 * i) % 17, "y": 2 + ((i * 7) % 9) / 2.0, "series": ["Europe", "Asia", "Americas"][i % 3]} for i in range(30)]}}]}

BUBBLE_NEGATIVE = {"charts": [{
    "title": "Growth versus margin", "subtitle": "Bubble size is revenue ($M)", "source": "Source: company reports",
    "xy": {"kind": "bubble",
           "axes": {"x": {"title": "Revenue growth", "format": {"decimals": 0, "suffix": "%"}},
                    "y": {"title": "EBIT margin", "format": {"decimals": 0, "suffix": "%"}}},
           "points": [{"x": -8, "y": -5, "size": 400, "label": "A"}, {"x": 4, "y": 8, "size": 1200, "label": "Bravo Group"},
                      {"x": 15, "y": 12, "size": 800, "label": "C"}, {"x": 22, "y": -2, "size": 250, "label": "Delta"},
                      {"x": -2, "y": 14, "size": 650, "label": "Echo"}],
           "plot_lines": [{"orient": "h", "value": 0}, {"orient": "v", "value": 0}],
           "legend": False}}]}

EXAMPLES = {"bubble_typical": BUBBLE_TYPICAL, "bubble_quadrant": BUBBLE_QUADRANT, "scatter_trend": SCATTER_TREND,
            "scatter_series": SCATTER_SERIES, "bubble_negative": BUBBLE_NEGATIVE}
