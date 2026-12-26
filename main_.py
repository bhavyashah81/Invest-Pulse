import os

import streamlit as st
import yfinance as yf

import ticker_list
from analysis_utils import news_items, position_size, positive_number
from twitter import recent_posts


@st.cache_data(ttl=900, show_spinner=False)
def load_data(symbol, period):
    instrument = yf.Ticker(symbol)
    # The chart and fundamentals can be available independently.
    try:
        history = instrument.history(period=period, auto_adjust=True, timeout=8)
        prices = history["Close"].dropna() if "Close" in history else None
    except Exception:
        prices = None
    try:
        info = instrument.info or {}
    except Exception:
        info = {}
    return info, prices


@st.cache_data(ttl=900, show_spinner=False)
def headlines(symbol):
    return list(news_items(yf.Ticker(symbol).news))


def show_discussions(symbol):
    reddit_id, reddit_secret = os.getenv("REDDIT_CLIENT_ID"), os.getenv("REDDIT_CLIENT_SECRET")
    bearer = os.getenv("X_BEARER_TOKEN")
    if reddit_id and reddit_secret and st.button("Load Reddit discussions"):
        try:
            import praw

            reddit = praw.Reddit(client_id=reddit_id, client_secret=reddit_secret,
                                 user_agent="InvestPulse/1.0 (personal dashboard)")
            posts = reddit.subreddit("stocks").search(symbol, sort="new", limit=5)
            for post in posts:
                st.link_button(post.title, "https://www.reddit.com" + post.permalink)
        except Exception:
            st.warning("Reddit is unavailable. Check the optional integration.")
    if bearer and st.button("Load posts from X"):
        try:
            for post in recent_posts(symbol, bearer):
                st.text(post)
        except Exception:
            st.warning("X search is unavailable. Check the optional integration.")


st.set_page_config(page_title="Invest Pulse", layout="wide")
st.title("Invest Pulse")
st.caption("Explore a company’s price history, reported metrics and recent headlines.")
left, right = st.columns([2, 1])
symbol = left.selectbox("Ticker", list(dict.fromkeys(ticker_list.ticker_ls)))
period = right.selectbox("Price history", ["1mo", "6mo", "1y", "5y", "max"], index=2)
with st.spinner("Loading market data…"):
    info, prices = load_data(symbol, period)
price = positive_number(info.get("currentPrice")) or positive_number(info.get("regularMarketPrice"))
has_history = prices is not None and not prices.empty
if not price and has_history:
    price = positive_number(prices.iloc[-1])

st.subheader(info.get("shortName") or symbol)
st.caption(" · ".join(str(x) for x in [info.get("sector"), info.get("currency"),
                                      "Source: Yahoo Finance via yfinance"] if x))
cols = st.columns(4)
for column, (label, value) in zip(cols, [
    ("Latest available price", price), ("52-week low", info.get("fiftyTwoWeekLow")),
    ("52-week high", info.get("fiftyTwoWeekHigh")), ("Beta", info.get("beta"))
]):
    column.metric(label, f"{value:,.2f}" if isinstance(value, (float, int)) else "—")

history_tab, size_tab, news_tab = st.tabs(["Price history", "Position size", "News & discussions"])
with history_tab:
    if has_history:
        st.line_chart(prices.rename("Adjusted close"))
        st.caption("Adjusted closing prices through " + str(prices.index[-1].date()))
    else:
        st.info("No price history available. Try a different ticker or date range.")
with size_tab:
    budget = st.number_input("Budget in the ticker’s currency", min_value=0.01, value=1000.0)
    if price:
        shares, remainder = position_size(budget, price)
        st.metric("Whole shares", shares)
        st.caption(f"{remainder:,.2f} left before fees. This example uses the displayed market data.")
    else:
        st.info("The calculator needs a price for this ticker.")
with news_tab:
    try:
        stories = headlines(symbol)
    except Exception:
        stories = []
    if not stories:
        st.info("No headlines available for this ticker.")
    for title, link in stories[:8]:
        st.link_button(title, link)
    show_discussions(symbol)
