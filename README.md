# Invest Pulse

A Streamlit dashboard for exploring one company at a time. Select a ticker and compare adjusted closing prices over different periods, inspect company metrics, or estimate how many whole shares fit a sample budget.

![Invest Pulse price history with illustrative data](docs/preview.png)

## How to Run

Use Python 3.12 from the repository root.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run main_.py
```

On Windows, use `.venv\Scripts\Activate.ps1` in PowerShell to activate the environment.

## Example Use Case

Choose a ticker, switch the chart from one month to one year, then open **Position size**. With a sample price of 33.33 and a budget of 100, the calculation gives three whole shares and 0.01 left before fees.

## Data and optional integrations

Market data and headlines come from Yahoo Finance through yfinance. Responses are cached for 15 minutes. Missing fields display a dash. Some tickers in the bundled list may no longer trade.

For optional Reddit or X search, install `requirements-social.txt` and set `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET`, or `X_BEARER_TOKEN`, in your local environment. These controls only appear when configured. The app requests social posts when you click the corresponding button.

## Testing

Run `python -m unittest -v`. The Streamlit test uses fixture prices so the suite runs without provider credentials. It also checks rounding, missing prices and both headline formats.
