/* calculator.js — Skoda Cost Tracker frontend logic */

const LITRES_PER_GALLON = 4.54609;

/* ── Helpers ── */
const $ = id => document.getElementById(id);
const fmt = n => Number(n).toLocaleString("en-GB", { maximumFractionDigits: 2 });
const fmtInt = n => Math.round(n).toLocaleString("en-GB");
const debounce = (fn, ms) => { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; };

/* ── State ── */
let state = { costs: [], params: {} };

/* ── Init: fetch server state ── */
async function init() {
  const res = await fetch("/api/data");
  const { data, metrics } = await res.json();
  state = data;
  renderMetrics(metrics);
  renderCosts(data.costs, metrics);
  renderBars(metrics, data.costs, data.params);
  bindParamListeners();
}

/* ── Metrics ── */
function renderMetrics(m) {
  $("m-fuel-cpm").textContent    = m.fuel_cpm + "p";
  $("m-running-cpm").textContent = m.running_cpm + "p";
  $("m-allin-cpm").textContent   = m.all_in_cpm + "p";
  $("m-annual").textContent      = "£" + fmtInt(m.total_annual);
  $("m-monthly").textContent     = "£" + fmtInt(m.total_monthly) + "/mo";
  $("c-total").textContent       = "£" + fmtInt(m.total_annual) + "/yr";
  $("c-fuel-annual").textContent = "£" + fmtInt(m.fuel_annual) + "/yr";
  $("h-mileage").textContent     = fmtInt(state.params.mileage);
  $("h-fuel").textContent        = state.params.fuel_price;
}

/* ── Bar chart ── */
function renderBars(m, costs, params) {
  const years = params.amortise_years;
  const segments = [
    { label: "Fuel (calc.)",   val: m.fuel_annual,    color: "var(--fuel-col)" },
    { label: "Insurance",      val: costs.find(c => c.name.toLowerCase().includes("insur"))?.amount || 0, color: "var(--ins-col)" },
    { label: "Car (amortised)",val: m.capital_annual, color: "var(--cap-col)" },
    { label: "Other",          val: costs.filter(c => !c.is_capital && !c.name.toLowerCase().includes("insur")).reduce((s,c)=>s+c.amount,0), color: "var(--oth-col)" },
  ];
  const max = Math.max(...segments.map(s => s.val), 1);
  $("bar-chart").innerHTML = segments.map(s => `
    <div class="bar-row">
      <span class="bar-row-label">${s.label}</span>
      <div class="bar-track">
        <div class="bar-fill" style="width:${(s.val/max*100).toFixed(1)}%; background:${s.color};"></div>
      </div>
      <span class="bar-val">£${fmtInt(s.val)}</span>
    </div>
  `).join("");
}

/* ── Cost list ── */
function renderCosts(costs, metrics) {
  const list = $("cost-list");
  const fuelRow = $("fuel-row");

  // Remove all existing dynamic rows (keep fuel row)
  [...list.querySelectorAll(".cost-row:not(#fuel-row)")].forEach(el => el.remove());

  costs.forEach(cost => {
    const li = document.createElement("li");
    li.className = "cost-row";
    li.dataset.id = cost.id;
    const iconMap = { car:"&#9654;", shield:"&#9632;", road:"&#9646;", fuel:"&#9651;", box:"&#9633;" };
    const icon = iconMap[cost.icon] || "&#9670;";
    const note = cost.is_capital
      ? `<em class="cost-note">÷${state.params.amortise_years}yrs = £${fmtInt(cost.amount / state.params.amortise_years)}/yr</em>`
      : "";
    li.innerHTML = `
      <span class="cost-icon">${icon}</span>
      <span class="cost-name">${cost.name}${note}</span>
      <span class="cost-amount">£${fmtInt(cost.amount)}</span>
      <button class="cost-delete btn-icon" onclick="deleteCost(${cost.id})" aria-label="Remove ${cost.name}">&#215;</button>
    `;
    list.insertBefore(li, fuelRow);
  });

  if (metrics) {
    $("c-fuel-annual").textContent = "£" + fmtInt(metrics.fuel_annual) + "/yr";
  }
}

/* ── Add cost ── */
async function addCost() {
  const name   = $("new-name").value.trim();
  const amount = parseFloat($("new-amount").value);
  const capital = $("new-capital").checked;
  if (!name || isNaN(amount) || amount < 0) {
    $("new-name").focus();
    return;
  }
  const res = await fetch("/api/costs", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, amount, is_capital: capital, icon: "receipt" })
  });
  const { metrics, costs } = await res.json();
  state.costs = costs;
  renderMetrics(metrics);
  renderCosts(costs, metrics);
  renderBars(metrics, costs, state.params);
  $("new-name").value   = "";
  $("new-amount").value = "";
  $("new-capital").checked = false;
}

/* ── Delete cost ── */
async function deleteCost(id) {
  const res = await fetch(`/api/costs/${id}`, { method: "DELETE" });
  const { metrics, costs } = await res.json();
  state.costs = costs;
  renderMetrics(metrics);
  renderCosts(costs, metrics);
  renderBars(metrics, costs, state.params);
}

/* ── Param changes ── */
function bindParamListeners() {
  const paramMap = {
    "p-mileage": "mileage",
    "p-mpg":     "mpg",
    "p-fuel":    "fuel_price",
    "p-years":   "amortise_years",
  };
  Object.entries(paramMap).forEach(([elId, key]) => {
    $(elId).addEventListener("input", debounce(async () => {
      const val = parseFloat($(elId).value);
      if (isNaN(val) || val <= 0) return;
      state.params[key] = val;
      const res = await fetch("/api/params", {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ [key]: val })
      });
      const { metrics, params } = await res.json();
      state.params = params;
      renderMetrics(metrics);
      renderCosts(state.costs, metrics);
      renderBars(metrics, state.costs, params);
    }, 400));
  });
}

/* ── Keyboard shortcuts ── */
document.addEventListener("keydown", e => {
  if (e.key === "Enter" && document.activeElement.id === "new-name") {
    $("new-amount").focus();
  } else if (e.key === "Enter" && document.activeElement.id === "new-amount") {
    addCost();
  }
});

init();
