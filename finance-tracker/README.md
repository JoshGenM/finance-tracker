# Finance Tracker

A single-page personal investment tracker that consolidates portfolios from Hargreaves Lansdown, Trading 212, and manual entries — with benchmark comparison against the S&P 500, FTSE 100, and MSCI World.

## Opening the App

Open `index.html` directly in any modern browser (Chrome, Edge, Firefox). No server or internet connection required — everything runs locally and saves to your browser's localStorage.

---

## Importing from Hargreaves Lansdown (HL)

### How to Export Your HL Portfolio

1. Log in to [hl.co.uk](https://www.hl.co.uk)
2. Navigate to **My Accounts** → select your account (e.g. Stocks & Shares ISA)
3. Click the **Portfolio** tab
4. Scroll to the bottom of your holdings list
5. Click **"Download portfolio as CSV"** (or the Excel/spreadsheet icon)
6. Save the `.csv` file to your computer

### Expected CSV Columns

| Column | Description |
|---|---|
| `Stock name` | Full name of the holding |
| `Units held` | Number of units/shares |
| `Price (GBp)` | Current price in **pence** (÷100 to get £) |
| `Value (£)` | Current market value in pounds |
| `Cost (£)` | Total amount paid (used to calculate avg cost) |
| `Gain/loss (£)` | Unrealised gain or loss |
| `Gain/loss (%)` | Percentage gain or loss |

> **Note:** HL prices are in **pence (GBp)**, not pounds. The tracker handles this conversion automatically.

### Sample HL CSV

See [`samples/hl-sample.csv`](samples/hl-sample.csv) for an example of the expected format.

---

## Importing from Trading 212

### How to Export Your T212 Portfolio

**On the web app:**
1. Log in to [Trading 212](https://www.trading212.com)
2. Click **Portfolio** in the left sidebar
3. Click the **download/export icon** (top right of the holdings list)
4. Select **Export as CSV**
5. Save the file

**On the mobile app:**
1. Open the app and tap **Portfolio**
2. Tap the **⋯ menu** (top right)
3. Tap **Export**
4. Choose **CSV** and save or share the file

### Expected CSV Columns

| Column | Description |
|---|---|
| `Ticker` | Stock ticker symbol (e.g. AAPL) |
| `Name` | Full company or fund name |
| `Notes` | Any personal notes |
| `Quantity` | Number of shares |
| `Average price` | Your average purchase price |
| `Currency (Price)` | Currency of the price (USD, GBP, EUR) |
| `Current price` | Latest market price |
| `Currency (Result)` | Currency for P&L display |
| `Result` | Unrealised profit/loss |
| `Total return` | Percentage return |

### Sample T212 CSV

See [`samples/t212-sample.csv`](samples/t212-sample.csv) for an example.

---

## Generic CSV Format

If you're importing from another broker or spreadsheet, use the generic format. The tracker accepts these columns (case-sensitive):

| Column | Required | Description |
|---|---|---|
| `Name` | ✅ | Investment name |
| `Ticker` | — | Ticker symbol for auto price fetch |
| `Shares` | ✅ | Number of units held |
| `Avg Cost` | ✅ | Average purchase price per share |
| `Current Price` | — | Latest price (defaults to Avg Cost if omitted) |
| `Currency` | — | GBP, USD, EUR (defaults to GBP) |
| `Type` | — | Stock, ETF, Fund, Bond, Crypto, Other |

See [`samples/generic-sample.csv`](samples/generic-sample.csv) for an example.

---

## Adding Investments Manually

Click **+ Add Investment** (top right) to open the form.

| Field | Notes |
|---|---|
| **Investment Name** | Required. Full name of the holding. |
| **Ticker Symbol** | Optional but recommended — enables automatic price refresh (e.g. `AAPL`, `VWRL.L`, `^FTSE`). |
| **Type** | Stock / ETF / Fund / Bond / Crypto / Other |
| **Currency** | GBP, USD, EUR, or GBp. Multi-currency values are converted to GBP using FX rates set in ⚙ Benchmarks & FX. |
| **Shares / Units** | Number of shares or fund units held. |
| **Avg Buy Price** | Your average purchase price per share (required for gain/loss calculation). |
| **Current Price** | Latest price. Defaults to avg cost if left blank. Can be updated inline in the table. |
| **Year Start Price** | Price on 1 Jan of the current year — used to calculate **YTD %**. |
| **Month Start Price** | Price on 1st of the current month — used to calculate **Monthly %**. |
| **Purchase Date** | For your records (optional). |

---

## Setting Up Benchmark Comparisons

Click **⚙ Benchmarks & FX** (header) to configure index values.

### Manual Entry (Recommended)
Enter the index values for three points in time:
- **Year Start** — the index value on 1 January of the current year
- **Month Start** — the index value on the 1st of the current month
- **Current** — today's index value

You can look these up at:
- **S&P 500 (^GSPC):** [finance.yahoo.com/quote/%5EGSPC](https://finance.yahoo.com/quote/%5EGSPC)
- **FTSE 100 (^FTSE):** [finance.yahoo.com/quote/%5EFTSE](https://finance.yahoo.com/quote/%5EFTSE)
- **MSCI World (IWDA.L):** [finance.yahoo.com/quote/IWDA.L](https://finance.yahoo.com/quote/IWDA.L)

### Auto-fetch
Click **↻ Auto-fetch Current Prices** inside the modal to pull current benchmark prices. Uses Marketstack first (symbols: `INDEXSP:.INX`, `INDEXFTSE:.UKX`, `IWDA.XLON`), falling back to Yahoo Finance (`^GSPC`, `^FTSE`, `IWDA.L`) if Marketstack returns no data. Year Start and Month Start must still be filled in manually.

---

## Refreshing Live Prices

Click **↻ Refresh Prices** (in the upload bar) to auto-fetch current prices for all holdings that have a **Ticker Symbol** set.

### Price API — Marketstack (primary)

Prices are fetched from the [Marketstack](https://marketstack.com) EOD API. A default key is pre-configured — no setup required. To use your own key, open **⚙ Benchmarks & FX**, scroll to **🔑 Price API Key**, and enter it.

| Endpoint | `https://api.marketstack.com/v1/eod/latest` |
|----------|---------------------------------------------|
| Free tier | 100 requests/month, EOD data only |
| Default key | Pre-filled in ⚙ Benchmarks & FX |

If a Marketstack request fails (symbol not found, quota exceeded), the tracker automatically falls back to the Yahoo Finance proxy.

### Ticker formats

- **US stocks:** just the ticker — e.g. `AAPL`, `MSFT`
- **London Stock Exchange:** Marketstack uses the bare ticker — e.g. `VWRL`, `SMT` (drop the `.L` suffix used by Yahoo)
- **Indices:** Marketstack uses `INDEXSP:.INX` (S&P 500), `INDEXFTSE:.UKX` (FTSE 100) — see Benchmarks section below
- **Yahoo fallback tickers:** `^GSPC`, `^FTSE`, `IWDA.L` work via the Yahoo proxy if Marketstack fails

### 📊 Daily Values

Click **📊 Daily Values** to fetch the current price, year-start price (1 Jan close), and month-start price (1st of month close) for every holding with a ticker — all in one click. Requires the Marketstack API key to be set.

> If fetching fails for a holding, update prices manually by clicking the price cell in the holdings table.

---

## Building Performance History (Chart)

The **Value History** chart shows your portfolio's normalised % return over time, compared against benchmarks.

To build the history:
1. Each time you update prices (daily, weekly, or monthly), click **📸 Record Snapshot**
2. The tracker saves your total portfolio value and benchmark values for that date
3. Over time this builds a chart showing your performance curve

> A snapshot for today overwrites any existing snapshot for the same date, so clicking Record Snapshot multiple times in a day is safe.

---

## FX Rate Configuration

If you hold investments in USD or EUR, set conversion rates under **⚙ Benchmarks & FX**:

- **USD → GBP:** e.g. `0.79` (meaning $1 = £0.79)
- **EUR → GBP:** e.g. `0.85`

All portfolio values, totals, and gain/loss figures are displayed in **GBP** using these rates.

**GBp (pence)** is automatically converted to GBP by dividing by 100 — this matches the HL export format.

---

## Data Storage

All data is stored in your **browser's localStorage** — nothing is sent to any server. This means:

- ✅ Works offline
- ✅ Data persists between sessions
- ⚠️ Clearing browser data will erase your portfolio — export your data periodically
- ⚠️ Data is browser-specific (won't sync between devices)

---

## Pension Planner

Open `pension-planner.html` in the same folder (or click **Pension Planner** in the Portfolio Tracker header).

### Per-Scenario Inputs

| Field | Default | Notes |
|---|---|---|
| Current age | — | Required |
| Retirement age | 65 | |
| Current pot (£) | 0 | Existing pension pot |
| Annual return (%) | 6 | Nominal growth rate |
| Monthly contribution — you (£) | 500 | Personal contributions |
| Monthly contribution — employer (£) | 0 | Employer contributions |
| Contribution growth (%/yr) | 0 | Annual increase in contributions (e.g. salary progression) |
| Monthly drawdown (£) | auto | Leave blank to use the safe withdrawal rate |
| Take 25% PCLS tax-free lump sum | off | Applies £268,275 cap per HMRC 2024/25 rules |

### Global Settings

**Safe Withdrawal Rate (SWR)** — percentage of the pot withdrawn per year in retirement (default 4%). Applies when no manual drawdown figure is set.

**UK State Pension** — toggle on/off. Set the State Pension age (default 66) and annual amount (default £11,502.40 — 2024/25 full new State Pension). When enabled, the State Pension supplements private drawdown from the set age: the private pot draws at a reduced rate, extending how long it lasts while maintaining the same total income target.

**Inflation** — set an annual inflation rate (default 3.5%, approximate UK CPI May 2025). Toggle "Show pot values in today's money" to deflate all projected and drawdown values to today's purchasing power.

### Outputs

- **Projected pot at retirement** — monthly compound growth over accumulation years
- **Net at retirement** — private monthly income after UK 2024/25 income tax (no NI on pension drawdown)
- **Net with state pension** — total net income once state pension kicks in (private + state pension, combined tax)
- **Pot depletes** — age at which private pot reaches £0; shows "Sustainable" if the pot outlasts 80 years of drawdown

### Chart

Line chart showing accumulation (solid) and drawdown (dashed) phases per scenario. Vertical markers show:
- **Gold** — minimum pension access age (57 from April 2028)
- **Green** — State Pension age (if enabled)

Toggle "Show pot values in today's money" to switch the Y-axis to real (inflation-adjusted) values.

### Scenario Management

- Up to 5 scenarios modelled simultaneously, each with a colour-coded line
- Click **+ Add Scenario** to add; **Remove** to delete
- All inputs are live — chart and summaries update on every keystroke
- State persisted to localStorage key `pension_scenarios`; global settings to `pension_settings`

---

## File Structure

```
finance-tracker/
├── index.html              — Portfolio tracker SPA
├── pension-planner.html    — Pension planner SPA
├── README.md               — This documentation
└── samples/
    ├── hl-sample.csv           — Example Hargreaves Lansdown export
    ├── t212-sample.csv         — Example Trading 212 export
    └── generic-sample.csv      — Example generic CSV format
```
