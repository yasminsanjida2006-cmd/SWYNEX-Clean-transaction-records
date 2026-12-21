# SWYNEX Task 1: Clean transaction records
Simulated retail project. All data is synthetic practice data.

## Tools
Python, pandas, VS Code

## How to run
1. pip install pandas
2. python clean.py

## Files
- Input: retail-sales-raw.csv
- Outputs: retail-sales-clean.csv, quarantine.csv, quality_log.csv, validation.csv
- Evidence: terminal.png

## Steps
1. I Removed exact duplicate rows, keeping the first copy.
2. Trimmed category labels and used Title case.
3. Quarantined rows with an invalid date or missing unit_price.
4. Calculated revenue = quantity x unit_price.

## Result
525 raw = 483 accepted + 17 quarantined + 25 duplicates

## Assumptions
- Dates must be YYYY-MM-DD.
- Returned orders stay in the clean file with revenue 0.
- Missing prices are not guessed.

## Limitations
- Quantity, cost and region have no separate rule checks in the script.
- Profit is not calculated in this task.
