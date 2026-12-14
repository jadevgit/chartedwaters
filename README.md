# Stock Analytics

A text-based menu program for exploring daily stock closing prices. It cleans and merges one CSV per stock, then offers summary statistics, price charts, rolling volatility and a comparison between stocks.

## Requirements

- Python 3.10 or later
- pandas, NumPy and Matplotlib (tested with pandas 3.0.6)

```bash
pip install pandas numpy matplotlib
```

## Setup

Put the price files in `src/data/`:

```
.
├── main.py
└── src/
    ├── data/
    │   ├── close_ASML_EUR.csv
    │   ├── close_BAC_CHF.csv
    │   └── ...
    └── merged.csv      # created when the program runs
```

Each CSV needs a `Date` column first and the price second:

```
Date,BYD (HKD)
2021-01-14,80.36
```

The file name, without `.csv`, is used as the stock identifier.

## Run

From the folder that contains `src`:

```bash
python main.py
```

## Menus

**Stock Analytics Menu**

1. View available stocks
2. Explore and visualise stock data
3. Exit

**Stock Analysis Menu** (option 2)

1. Summary statistics: trading days, mean price, standard deviation of price changes
2. Plot price over time: one stock, or all rebased to 100
3. Plot rolling volatility: annualised, with your own window size
4. Compare multiple stocks: mean daily return
5. Return to main menu

Choose options by number. Enter dates as `YYYY-MM-DD`, or press Enter to use the full range. Press Ctrl+C to quit at a prompt.

## Data cleaning

On each start the program removes duplicate rows and dates, unreadable dates and prices, and prices of 0 or below or 100,000 and above. It strips `$`, `£`, `€` and commas from prices. Unreadable or wrongly laid out files are skipped with a message.

## Known limitations

- Mean price and standard deviation are in each stock's own currency.
- Missing days are skipped, so some daily returns span more than one day.
- `merged.csv` is overwritten on every run.
