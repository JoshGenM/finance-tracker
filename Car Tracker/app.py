from flask import Flask, render_template, request, jsonify
import json, os

app = Flask(__name__)
DATA_FILE = "costs_data.json"
LITRES_PER_GALLON = 4.54609

DEFAULT_DATA = {
    "params": {"mileage": 12500, "mpg": 52, "fuel_price": 1.57, "amortise_years": 5},
    "costs": [
        {"id": 1, "name": "Car purchase",        "amount": 9985, "icon": "car",    "is_capital": True},
        {"id": 2, "name": "Insurance",            "amount": 1002, "icon": "shield", "is_capital": False},
        {"id": 3, "name": "Road tax (VED)",        "amount": 200,  "icon": "road",   "is_capital": False},
        {"id": 4, "name": "Petrol fills logged",  "amount": 145,  "icon": "fuel",   "is_capital": False},
        {"id": 5, "name": "Roof box",             "amount": 120,  "icon": "box",    "is_capital": False},
    ]
}

@app.template_filter("format_number")
def format_number(value):
    try:
        return f"{float(value):,.0f}"
    except (TypeError, ValueError):
        return value

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            return json.load(f)
    return DEFAULT_DATA.copy()

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def calculate_metrics(data):
    p = data["params"]
    mileage, mpg, fuel_price, years = float(p["mileage"]), float(p["mpg"]), float(p["fuel_price"]), float(p["amortise_years"])
    fuel_annual    = mileage * (1 / mpg) * LITRES_PER_GALLON * fuel_price
    capital_annual = sum(c["amount"] / years for c in data["costs"] if c.get("is_capital"))
    other_annual   = sum(c["amount"] for c in data["costs"] if not c.get("is_capital"))
    total_annual   = capital_annual + other_annual + fuel_annual
    return {
        "fuel_cpm":       round(fuel_annual / mileage * 100, 2),
        "running_cpm":    round((other_annual + fuel_annual) / mileage * 100, 2),
        "all_in_cpm":     round(total_annual / mileage * 100, 2),
        "fuel_annual":    round(fuel_annual, 2),
        "capital_annual": round(capital_annual, 2),
        "other_annual":   round(other_annual, 2),
        "total_annual":   round(total_annual, 2),
        "total_monthly":  round(total_annual / 12, 2),
    }

@app.route("/")
def index():
    data = load_data()
    return render_template("index.html", data=data, metrics=calculate_metrics(data))

@app.route("/api/data")
def get_data():
    data = load_data()
    return jsonify({"data": data, "metrics": calculate_metrics(data)})

@app.route("/api/costs", methods=["POST"])
def add_cost():
    body = request.get_json()
    name = body.get("name", "").strip()
    amount = float(body.get("amount", 0))
    if not name or amount < 0:
        return jsonify({"error": "Invalid input"}), 400
    data = load_data()
    new_id = max((c["id"] for c in data["costs"]), default=0) + 1
    data["costs"].append({"id": new_id, "name": name, "amount": amount,
                           "icon": body.get("icon", "receipt"), "is_capital": bool(body.get("is_capital", False))})
    save_data(data)
    return jsonify({"metrics": calculate_metrics(data), "costs": data["costs"]}), 201

@app.route("/api/costs/<int:cost_id>", methods=["DELETE"])
def delete_cost(cost_id):
    data = load_data()
    data["costs"] = [c for c in data["costs"] if c["id"] != cost_id]
    save_data(data)
    return jsonify({"metrics": calculate_metrics(data), "costs": data["costs"]})

@app.route("/api/costs/<int:cost_id>", methods=["PATCH"])
def update_cost(cost_id):
    body = request.get_json()
    data = load_data()
    for c in data["costs"]:
        if c["id"] == cost_id:
            if "amount" in body: c["amount"] = float(body["amount"])
            if "name"   in body: c["name"]   = body["name"].strip()
    save_data(data)
    return jsonify({"metrics": calculate_metrics(data), "costs": data["costs"]})

@app.route("/api/params", methods=["PATCH"])
def update_params():
    body = request.get_json()
    data = load_data()
    for k in {"mileage", "mpg", "fuel_price", "amortise_years"} & body.keys():
        data["params"][k] = float(body[k])
    save_data(data)
    return jsonify({"metrics": calculate_metrics(data), "params": data["params"]})

if __name__ == "__main__":
    app.run(debug=True)
