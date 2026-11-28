"""src/gen/line_area_examples.py - ready-to-run example specs of the line_area family (new data, not gallery data).

    python src/gen/line_area_make.py --example line --out <folder outside the repo>/la_line.json
    python src/gen/line_area_make.py <folder outside the repo>/la_line.json --render
"""
EXAMPLES = {
    'line': {
        "title": "Streaming revenue by service", "subtitle": "Annual revenue, $B", "source": "Source: Company filings",
        "chart": {
            "chart_type": "line",
            "categories": ["2015", "2016", "2017", "2018", "2019", "2020", "2021", "2022"],
            "format": {"prefix": "$", "suffix": "B", "decimals": 1},
            "series": [
                {"name": "Alpha", "values": [3.1, 3.9, 4.8, 6.2, 7.9, 9.0, 10.4, 11.8]},
                {"name": "Beta", "values": [5.0, 5.3, 5.9, 6.1, 6.4, 7.2, 7.5, 8.1]},
                {"name": "Gamma", "values": [1.2, 1.6, 2.4, 3.0, 4.4, 5.2, 6.1, 6.3]},
                {"name": "Delta", "values": [2.0, 2.1, 2.0, 2.4, 2.5, 2.6, 2.5, 2.9]}],
            "labels": "right", "point_labels": "last", "cagr": True, "axis_title": "Revenue ($B)"}},
    'area_stacked': {
        "title": "Energy mix", "subtitle": "Electricity generation, TWh", "source": "Source: Agency",
        "chart": {
            "chart_type": "area_stacked",
            "categories": ["2018", "2019", "2020", "2021", "2022", "2023"],
            "series": [
                {"name": "Coal", "values": [400, 380, 350, 300, 280, 250]},
                {"name": "Gas", "values": [300, 320, 340, 360, 380, 390]},
                {"name": "Wind", "values": [50, 70, 100, 140, 190, 250]},
                {"name": "Solar", "values": [20, 30, 45, 70, 110, 170]},
                {"name": "Hydro", "values": [120, 125, 118, 130, 128, 135]}],
            "labels": "inside", "data_rows": "totals", "axis_title": "TWh"}},
    'area_100': {
        "title": "Market share by region", "subtitle": "Share of units", "source": "Source: Panel",
        "chart": {
            "chart_type": "area_100",
            "categories": ["2018", "2019", "2020", "2021", "2022", "2023"],
            "series": [
                {"name": "North America", "values": [30, 31, 29, 28, 27, 26]},
                {"name": "Europe", "values": [25, 24, 24, 23, 22, 22]},
                {"name": "Asia Pacific", "values": [20, 22, 25, 28, 31, 34]},
                {"name": "Other", "values": [25, 23, 22, 21, 20, 18]}],
            "labels": "legend_right"}},
    'line_negatives': {
        "title": "Profit by division", "subtitle": "Net income, $M", "source": "Source: Company",
        "chart": {
            "chart_type": "line",
            "categories": ["2018", "2019", "2020", "2021", "2022", "2023"],
            "format": {"prefix": "$", "suffix": "M"},
            "series": [
                {"name": "Retail", "values": [120, 80, -30, -60, 20, 90]},
                {"name": "Cloud", "values": [-40, -10, 30, 70, 120, 180]},
                {"name": "Media", "values": [10, 15, 12, -5, -20, -8]}],
            "labels": "legend_bottom", "point_labels": "first_last"}},
    'line_arrow': {
        "title": "Average order value", "subtitle": "Index, 2019 = 100", "source": "Source: Panel",
        "chart": {
            "chart_type": "line",
            "categories": ["2019", "2020", "2021", "2022", "2023"],
            "series": [
                {"name": "Online", "values": [100, 112, 121, 133, 148], "marker": True},
                {"name": "Stores", "values": [100, 96, 101, 104, 103], "marker": True},
                {"name": "Phone", "values": [100, 92, 88, 85, 80], "marker": True}],
            "value_axis": {"min": 60, "gridlines": True}, "point_labels": "all", "axis_title": "Index",
            "diffs": [{"series": 0, "frm": 0, "to": 4, "side": "right", "label": {"lines": ["+48%"]}, "head_pt": 5.0}]}},
    'line_fractions': {
        "title": "Quarterly growth", "subtitle": "Year on year, fractions shown as percent", "source": "Source: Statistics office",
        "chart": {
            "chart_type": "line",
            "categories": ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8"],
            "series": [
                {"name": "Services", "values": [0.012, 0.015, -0.004, 0.02, 0.018, 0.011, 0.007, 0.013]},
                {"name": "Goods", "values": [0.005, 0.002, 0.001, -0.003, 0.004, 0.006, 0.008, 0.009]}],
            "format": {"suffix": "%", "decimals": 1, "scale": 100}, "point_labels": "last"}},
    'lines_many': {
        "title": "Nine markets", "subtitle": "Index, 2015 = 100", "source": "Source: Panel",
        "chart": {
            "chart_type": "line",
            "categories": ["2015", "2016", "2017", "2018", "2019", "2020", "2021", "2022"],
            "series": [{"name": "Market %d" % (i + 1), "values": [round(50 + i * 1.7 + 1.6 * j + (3 if (i + j) % 3 == 0 else -2) * 0.4, 1) for j in range(8)]} for i in range(9)],
            "labels": "legend_right", "cagr": True}},
}
