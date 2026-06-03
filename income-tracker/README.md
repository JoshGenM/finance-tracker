# Personal Finance Tracker

## Folder Structure
```
Income Tracker/
├── importer.py          # Import & clean bank statements
├── editor.py            # Review & reassign categories
├── report.py            # Dashboard & reporting
├── category_rules.json  # Categorisation rules (editable)
├── starling_template.csv # Example Starling statement format
├── requirements.txt
├── finance_master.csv   # All-time transaction ledger (auto-generated)
└── finance_master.xlsx  # Same, Excel format (auto-generated)
```

## Setup (one-time)
```bash
pip install -r requirements.txt
```

## Monthly Workflow

### 1. Export from Starling
In the Starling app: Account → Statements → Download CSV

### 2. Import the statement
```bash
python importer.py "path/to/statement.csv"
python importer.py "path/to/statement.csv" "Starling Joint"   # named account
```

### 3. Review uncertain categories
```bash
python editor.py              # interactive step-through
python editor.py show 20      # list top 20 flagged items
python editor.py set <tx_id> Groceries Supermarket
```

### 4. View report
```bash
python report.py              # current month
python report.py 2024 3       # specific month
python report.py 2024 3 --export   # + save Excel report
```

## Customising Categories

Edit `category_rules.json`:
- **rules** — list of keyword → category mappings. Add keywords freely.
- **merchant_normalisation** — clean up raw merchant name strings.
- **needs_review_threshold** — confidence below this gets flagged (default 0.4).

## Adding Other Banks

The importer auto-detects Starling format. For other banks:
1. Check what headers your bank uses.
2. Add a new `_MAP` dict in `importer.py` matching your bank's columns.
3. Add the bank name to `detect_bank()`.

## Automation Ideas

| Option | Tool |
|---|---|
| Monthly auto-import | Windows Task Scheduler + `python importer.py` |
| Email statement → import | Python `imaplib` to fetch email attachment |
| Power BI dashboard | Connect Power BI to `finance_master.xlsx` |
| AI categorisation | Pass description to Claude API when confidence < 0.4 |

## Standard Transaction Schema

| Field | Description |
|---|---|
| date | YYYY-MM-DD |
| description | Raw transaction reference |
| merchant | Cleaned merchant name |
| amount | Positive = income, Negative = expense |
| currency | GBP default |
| type | Debit / Credit / FASTER_PAYMENT / etc |
| balance | Running balance |
| category | Main category |
| subcategory | Sub-category |
| account | Account label you provided |
| source_bank | Detected bank name |
| import_date | When you ran the import |
| transaction_id | MD5 hash of date+amount+description (dedup key) |
| confidence | 0.0–1.0 categorisation confidence |
| needs_review | True if confidence below threshold |
| notes | Free text |
