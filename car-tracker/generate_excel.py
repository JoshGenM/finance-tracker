from openpyxl import Workbook
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side, numbers
)
from openpyxl.utils import get_column_letter

wb = Workbook()

# ── Shared styles ──────────────────────────────────────────────────────────────
DARK_BG   = "0D0F14"
HEADER_BG = "141820"
ACCENT    = "00D4AA"
WHITE     = "E2E8F0"
MUTED     = "8892A4"
GREEN     = "22C55E"
GOLD      = "F59E0B"
BLUE      = "3B82F6"
PURPLE    = "A855F7"

def header_font():  return Font(name="Segoe UI", bold=True, color=WHITE, size=11)
def cell_font():    return Font(name="Segoe UI", color=WHITE, size=10)
def muted_font():   return Font(name="Segoe UI", color=MUTED, size=10)
def title_font():   return Font(name="Segoe UI", bold=True, color=ACCENT, size=14)

def hdr_fill():     return PatternFill("solid", fgColor=HEADER_BG)
def dark_fill():    return PatternFill("solid", fgColor=DARK_BG)
def accent_fill():  return PatternFill("solid", fgColor="0A2A25")

def thin_border(color="1E2533"):
    s = Side(style="thin", color=color)
    return Border(left=s, right=s, top=s, bottom=s)

def centre(): return Alignment(horizontal="center", vertical="center", wrap_text=False)
def left():   return Alignment(horizontal="left",   vertical="center", wrap_text=False)

def style_header_row(ws, row, columns):
    for col, (header, width) in enumerate(columns, start=1):
        c = ws.cell(row=row, column=col, value=header)
        c.font      = header_font()
        c.fill      = PatternFill("solid", fgColor="1A2030")
        c.alignment = centre()
        c.border    = thin_border(ACCENT)
        ws.column_dimensions[get_column_letter(col)].width = width

def style_data_cell(c, fmt=None, align=None, color=WHITE):
    c.font      = Font(name="Segoe UI", color=color, size=10)
    c.fill      = dark_fill()
    c.border    = thin_border()
    c.alignment = align or left()
    if fmt:
        c.number_format = fmt

def add_title_row(ws, title, subtitle, ncols):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    t = ws.cell(row=1, column=1, value=title)
    t.font      = title_font()
    t.fill      = PatternFill("solid", fgColor="0A1A16")
    t.alignment = left()
    t.border    = thin_border(ACCENT)

    ws.row_dimensions[1].height = 30

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    s = ws.cell(row=2, column=1, value=subtitle)
    s.font      = Font(name="Segoe UI", color=MUTED, size=9, italic=True)
    s.fill      = PatternFill("solid", fgColor="0D0F14")
    s.alignment = left()
    s.border    = thin_border()

    ws.row_dimensions[2].height = 18

# ── Sheet 1: Vehicles ─────────────────────────────────────────────────────────
ws1 = wb.active
ws1.title = "Vehicles"
ws1.sheet_view.showGridLines = False
ws1.sheet_properties.tabColor = ACCENT

VEHICLE_COLS = [
    ("Registration",   14),
    ("Make",           14),
    ("Model",          16),
    ("Year",            8),
    ("Fuel Type",      12),
    ("MPG",             8),
    ("£ / Litre",      10),
    ("Mileage",        12),
    ("Purchase Price", 16),
]
ncols1 = len(VEHICLE_COLS)
add_title_row(ws1, "Vehicles", "One row per vehicle — update as needed", ncols1)
style_header_row(ws1, 3, VEHICLE_COLS)

example_vehicles = [
    ("AB12 CDE", "Skoda",  "Octavia",  2021, "Petrol", 48.5, 1.52, 32000, 18500),
    ("XY99 ZZZ", "Toyota", "Yaris",    2019, "Petrol", 55.2, 1.49, 41000, 11200),
]
for r, row in enumerate(example_vehicles, start=4):
    for c, val in enumerate(row, start=1):
        cell = ws1.cell(row=r, column=c, value=val)
        fmt = None
        if c == 7:  fmt = "£#,##0.00"
        if c == 8:  fmt = "#,##0"
        if c == 9:  fmt = "£#,##0"
        style_data_cell(cell, fmt=fmt)
    ws1.row_dimensions[r].height = 20

# Leave blank template rows
for r in range(len(example_vehicles) + 4, len(example_vehicles) + 14):
    for c in range(1, ncols1 + 1):
        cell = ws1.cell(row=r, column=c, value=None)
        style_data_cell(cell)
    ws1.row_dimensions[r].height = 20

ws1.freeze_panes = "A4"

# ── Sheet 2: Trips ────────────────────────────────────────────────────────────
ws2 = wb.create_sheet("Trips")
ws2.sheet_view.showGridLines = False
ws2.sheet_properties.tabColor = BLUE

TRIP_COLS = [
    ("Date",            12),
    ("Vehicle",         20),
    ("Description",     28),
    ("From",            24),
    ("To",              24),
    ("Miles",           10),
    ("MPG Used",        10),
    ("£/Litre Used",    12),
    ("Litres",          10),
    ("Fuel Cost (£)",   14),
]
ncols2 = len(TRIP_COLS)
add_title_row(ws2, "Trips", "Log each journey — fuel cost calculated automatically in column J", ncols2)
style_header_row(ws2, 3, TRIP_COLS)

example_trips = [
    ("2026-05-14", "Skoda Octavia",  "Work commute",     "Home",   "Office",  42.0, 48.5, 1.52, None, None),
    ("2026-05-18", "Toyota Yaris",   "Weekend drive",    "Leeds",  "York",    24.5, 55.2, 1.49, None, None),
]
for r, row in enumerate(example_trips, start=4):
    for c, val in enumerate(row, start=1):
        if c == 9 and row[5] and row[6]:
            miles, mpg, fp = row[5], row[6], row[7]
            litres = (miles / mpg) * 4.54609
            val = round(litres, 3)
        if c == 10 and row[5] and row[6] and row[7]:
            miles, mpg, fp = row[5], row[6], row[7]
            litres = (miles / mpg) * 4.54609
            val = round(litres * fp, 2)
        cell = ws2.cell(row=r, column=c, value=val)
        fmt = None
        col_color = WHITE
        if c == 1:  fmt = "YYYY-MM-DD"
        if c == 6:  fmt = "#,##0.0"
        if c == 7:  fmt = "#,##0.0"
        if c == 8:  fmt = "£#,##0.00"
        if c == 9:  fmt = "#,##0.000"; col_color = MUTED
        if c == 10: fmt = "£#,##0.00"; col_color = GREEN
        style_data_cell(cell, fmt=fmt, color=col_color)
    ws2.row_dimensions[r].height = 20

for r in range(len(example_trips) + 4, len(example_trips) + 54):
    for c in range(1, ncols2 + 1):
        cell = ws2.cell(row=r, column=c, value=None)
        col_color = GREEN if c == 10 else (MUTED if c == 9 else WHITE)
        style_data_cell(cell, color=col_color)
    ws2.row_dimensions[r].height = 20

ws2.freeze_panes = "A4"

# ── Sheet 3: Running Costs ────────────────────────────────────────────────────
ws3 = wb.create_sheet("Running Costs")
ws3.sheet_view.showGridLines = False
ws3.sheet_properties.tabColor = GOLD

COST_COLS = [
    ("Date",         12),
    ("Vehicle",      20),
    ("Category",     18),
    ("Description",  32),
    ("Amount (£)",   14),
]
ncols3 = len(COST_COLS)
add_title_row(ws3, "Running Costs",
              "Insurance, Road Tax, MOT, Service, Repair, Tyres, Parking, Other", ncols3)
style_header_row(ws3, 3, COST_COLS)

CATEGORIES = ["Insurance", "Road Tax", "MOT", "Service", "Repair", "Tyres", "Parking", "Other"]
CAT_COLORS = {
    "Insurance": BLUE, "Road Tax": PURPLE, "MOT": GOLD,
    "Service": GREEN,  "Repair": "EF4444", "Tyres": "F97316",
    "Parking": MUTED,  "Other": MUTED,
}

example_costs = [
    ("2026-01-05", "Skoda Octavia", "Insurance",  "Annual renewal",       645.00),
    ("2026-03-12", "Skoda Octavia", "Road Tax",   "6-month DVLA",         105.00),
    ("2026-04-22", "Toyota Yaris",  "MOT",        "Annual MOT + advisors",  55.00),
    ("2026-05-01", "Toyota Yaris",  "Service",    "Full service",          210.00),
    ("2026-05-20", "Skoda Octavia", "Tyres",      "2x front tyres",        180.00),
]
for r, row in enumerate(example_costs, start=4):
    cat = row[2]
    cat_color = CAT_COLORS.get(cat, MUTED)
    for c, val in enumerate(row, start=1):
        cell = ws3.cell(row=r, column=c, value=val)
        fmt = None
        color = WHITE
        if c == 1:  fmt = "YYYY-MM-DD"
        if c == 3:  color = cat_color
        if c == 5:  fmt = "£#,##0.00"; color = GOLD
        style_data_cell(cell, fmt=fmt, color=color)
    ws3.row_dimensions[r].height = 20

for r in range(len(example_costs) + 4, len(example_costs) + 54):
    for c in range(1, ncols3 + 1):
        cell = ws3.cell(row=r, column=c, value=None)
        col_color = GOLD if c == 5 else WHITE
        style_data_cell(cell, color=col_color)
    ws3.row_dimensions[r].height = 20

ws3.freeze_panes = "A4"

# ── Save ───────────────────────────────────────────────────────────────────────
out = r"c:\Users\JGMun\OneDrive\Documents\AI Trading Agent\car-tracker\Car Tracker.xlsx"
wb.save(out)
print(f"Saved: {out}")
