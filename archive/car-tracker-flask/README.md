# Skoda Octavia — Cost Per Mile Tracker

A lightweight Flask web app to track and calculate the true running cost per mile of your Skoda Octavia (or any car).

## Features

- **Live cost-per-mile calculation** — fuel only, running costs, all-in (inc. depreciation)
- **Editable parameters** — mileage, MPG, fuel price, amortise years
- **Add / remove costs** — supports both recurring annual costs and capital costs (spread over years)
- **Persistent storage** — costs saved to `costs_data.json`
- **Pure Python logic** — `cost_calculator.py` is framework-free; import it anywhere

---

## Project structure

```
skoda-cost-tracker/
├── app.py                  # Flask routes + data persistence
├── cost_calculator.py      # Pure Python calculation logic (no Flask)
├── costs_data.json         # Auto-created on first run
├── requirements.txt
├── templates/
│   └── index.html          # Jinja2 template
└── static/
    ├── css/style.css
    └── js/calculator.js    # Frontend logic (fetch API)
```

---

## Quick start

```bash
git clone https://github.com/YOUR_USERNAME/skoda-cost-tracker
cd skoda-cost-tracker
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

---

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/data` | Returns all costs, params and computed metrics |
| POST | `/api/costs` | Add a cost `{name, amount, is_capital, icon}` |
| PATCH | `/api/costs/<id>` | Update a cost `{name?, amount?}` |
| DELETE | `/api/costs/<id>` | Remove a cost |
| PATCH | `/api/params` | Update params `{mileage?, mpg?, fuel_price?, amortise_years?}` |

---

## Using the calculation logic standalone

```python
from cost_calculator import calculate_all

params = {
    "mileage": 12500,
    "mpg": 52,
    "fuel_price": 1.57,
    "amortise_years": 5,
}

costs = [
    {"amount": 9985, "is_capital": True},   # Car purchase
    {"amount": 1002, "is_capital": False},  # Insurance
    {"amount": 200,  "is_capital": False},  # Road tax
]

result = calculate_all(params, costs)
print(result["all_in_cpm"], "p/mile")
```

---

## Customising default costs

Edit `DEFAULT_DATA` in `app.py` — changes only apply before `costs_data.json` is created for the first time. To reset, delete `costs_data.json`.
