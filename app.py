import streamlit as st
import pymysql
import pandas as pd
from datetime import date


from sqlalchemy import create_engine, text

engine = create_engine(
"mysql+pymysql://2Hjdd7zJZPeFM6X.root:nYXZOpCxXV7Ar6to@gateway01.ap-southeast-1.prod.aws.tidbcloud.com:4000/my_new_db",
connect_args={"ssl": {"ssl": True}}
)



st.set_page_config(
    page_title="Cross-Market Analysis",
    page_icon="📊",
    layout="wide"
)

st.sidebar.title("📌 Navigation")
page = st.sidebar.radio(
    "Go to",
    ["📊 Market Overview", "🔎 SQL Query Runner", "🪙 Top 5 Crypto Analysis"]
)

if page == "📊 Market Overview":

    st.title("📊 Cross-Market Overview")
    st.caption("Crypto • Oil • Stock Market | SQL-powered analytics")

    # ---------- DATE FILTER ----------
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", date(2020, 1, 1))
        st.write(start_date)
    with col2:
        end_date = st.date_input("End Date", date(2026, 4, 20))

    start_date = start_date.strftime("%Y-%m-%d")
    end_date = end_date.strftime("%Y-%m-%d")

    k1, k2, k3, k4 = st.columns(4)

    btc_avg = pd.read_sql(f"""
        SELECT AVG(price_inr)
        FROM historical_prices
        WHERE coin_id = 'bitcoin'
        AND date BETWEEN '{start_date}' AND '{end_date}'
        """, engine).iloc[0, 0]

    oil_avg = pd.read_sql(f"""
        SELECT AVG(price_usd)
        FROM oil_prices
        WHERE date BETWEEN '{start_date}' AND '{end_date}'
        """, engine).iloc[0, 0]

    sp500_avg = pd.read_sql(f"""
        SELECT AVG(close)
        FROM stock_prices
        WHERE ticker='^GSPC'
        AND date BETWEEN '{start_date}' AND '{end_date}'
        """, engine).iloc[0, 0]

    nifty_avg = pd.read_sql(f"""
        SELECT AVG(close)
        FROM stock_prices
        WHERE ticker='^NSEI'
        AND date BETWEEN '{start_date}' AND '{end_date}'
        """, engine).iloc[0, 0]

    k1.metric("₿ Bitcoin Avg ($)", f"{btc_avg:,.2f}")
    k2.metric("🛢️ Oil Avg ($)", f"{oil_avg:,.2f}" if oil_avg else "N/A")
    k3.metric("📈 S&P 500 Avg", f"{sp500_avg:,.2f}" if sp500_avg else "N/A")
    k4.metric("🇮🇳 NIFTY Avg", f"{nifty_avg:,.2f}" if nifty_avg else "N/A")

    st.divider()

    st.subheader("📋 Daily Market Snapshot")

    snapshot_df = pd.read_sql(f"""
        SELECT cp.date,
        cp.price_inr AS bitcoin_price,
        op.price_usd AS oil_price,
        sp1.close AS sp500,
        sp2.close AS nifty
        FROM historical_prices cp
        JOIN oil_prices op ON cp.date = op.date
        JOIN stock_prices sp1 ON cp.date = sp1.date AND sp1.ticker = '^GSPC'
        JOIN stock_prices sp2 ON cp.date = sp2.date AND sp2.ticker = '^NSEI'
        WHERE cp.coin_id = 'bitcoin'
        AND cp.date BETWEEN '{start_date}' AND '{end_date}'
        ORDER BY cp.date DESC;
        """, engine)

    st.dataframe(snapshot_df, use_container_width=True)

elif page == "🔎 SQL Query Runner":

    st.title("🔎 SQL Query Runner")
    st.caption("Predefined analytical SQL queries")

    # Step 1: List (for UI selection)
    query_list = [
        "Find the top 3 cryptocurrencies by market cap",
        "List all coins where circulating supply exceeds 90 percent of total supply.",
        "Get coins that are within 10 percent of their all-time-high (ATH).",
        "Find the average market cap rank of coins with volume above $1B.",
        "Get the most recently updated coin.",
        "Find the highest daily price of Bitcoin in the last 365 days.",
        "Calculate the average daily price of Ethereum in the past 1 year.",
        "Show the daily price trend of Bitcoin in January 2025.",
        "Find the coin with the highest average price over 1 year.",
        "Get the % change in Bitcoin’s price between Sep 2024 and Sep 2025.",
        "Find the highest oil price in the last 5 years.",
        "Get the average oil price per year.",
        "Show oil prices during COVID crash (March–April 2020).",
        "Find the lowest price of oil in the last 10 years.",
        "Calculate the volatility of oil prices (max-min difference per year).",
        "Get all stock prices for a given ticker",
        "Find the highest closing price for NASDAQ (^IXIC)",
        "List top 5 days with highest price difference (high - low) for S&P 500 (^GSPC)",
        "Get monthly average closing price for each ticker",
        "Get average trading volume of NSEI in 2024",
        "Compare Bitcoin vs Oil average price in 2025.",
        "Check if Bitcoin moves with S&P 500 (correlation idea).",
        "Compare Ethereum and NASDAQ daily prices for 2025.",
        "Find days when oil price spiked and compare with Bitcoin price change.",
        "Compare top 3 coins daily price trend vs Nifty (^NSEI).",
        "Compare stock prices (^GSPC) with crude oil prices on the same dates",
        "Correlate Bitcoin closing price with crude oil closing price (same date)",
        "Compare NASDAQ (^IXIC) with Ethereum price trends",
        "Join top 3 crypto coins with stock indices for 2025",
        "Multi-join: stock prices, oil prices, and Bitcoin prices for daily comparison"
    ]

    # Step 2: Dictionary (mapping index/text → SQL)
    query_map = {
        query_list[0]: """
            SELECT name, market_cap
            FROM crypto_coins
            ORDER BY market_cap DESC
            LIMIT 3;
        """,

        query_list[1]: """
            SELECT name
            FROM crypto_coins
            WHERE circulating_supply / total_supply > 0.9;
        """,

        query_list[2]: """
            SELECT name, current_price, ath
            FROM crypto_coins
            WHERE current_price >= ath * 0.9;
        """,

        query_list[3]: """
            SELECT AVG(market_cap_rank) AS avg_rank
            FROM crypto_coins
            WHERE total_volume > 1000000000;
        """,

        query_list[4]: """
            SELECT name, date
            FROM crypto_coins
            ORDER BY date DESC
            LIMIT 1;
        """,
        query_list[5]: """
            SELECT MAX(price_inr)
             FROM historical_prices
             WHERE coin_id = 'bitcoin';
             """,

        
        query_list[6]: """
            SELECT AVG(price_inr)
            FROM historical_prices
            WHERE coin_id = 'ethereum';
            """,

    
        query_list[7]: """
            SELECT date, price_inr
            FROM historical_prices
            WHERE coin_id = 'bitcoin'
            AND date BETWEEN '2025-04-21' AND '2025-04-30';
            """,

        query_list[8]: """
            SELECT coin_id, AVG(price_inr) AS avg_price
            FROM historical_prices
            GROUP BY coin_id
            ORDER BY avg_price DESC
            LIMIT 1;
            """,

        query_list[9]: """
            SELECT
            ((MAX(price_inr) - MIN(price_inr)) / MIN(price_inr)) * 100 AS pct_change
            FROM historical_prices
            WHERE coin_id='bitcoin'
            AND date BETWEEN '2025-09-01' AND '2026-04-20';
            """,

        query_list[10]: """
             select max(price_usd)
             from oil_prices 
             where date >= now() - interval 5 year;
             """,

        query_list[11]: """
            select avg(price_usd) 
            from oil_prices
            where date >=now() - interval 1 year;
            """,

        query_list[12]: """
            SELECT *
            FROM oil_prices
            WHERE date BETWEEN '2020-03-01' AND '2020-04-30';
            """,

        query_list[13]: """
            select avg(price_usd) as oil_avg_price
            from oil_prices
            where date>=now() - interval 10 year;
            """,

        query_list[14]: """
            select max(price_usd) - min(price_usd) as volatility
            from oil_prices
            where date>=now() - interval 1 year;
            """,

        query_list[15]: """
            SELECT *
            FROM stock_prices
            WHERE ticker='^GSPC';
            """,

        query_list[16]: """        
            SELECT MAX(close)
            FROM stock_prices
            WHERE ticker='^IXIC';
            """,

        query_list[17]: """        
            SELECT date, (high - low) AS volatility
            FROM stock_prices
            WHERE ticker='^GSPC'
            ORDER BY volatility DESC
            LIMIT 5;
            """,

        query_list[18]: """
            SELECT ticker, avg(close) as avg_close_price
            FROM stock_prices
            GROUP BY ticker;
            """,

        query_list[19]: """
            SELECT AVG(volume)
            FROM stock_prices
            WHERE ticker='^NSEI'
            AND date BETWEEN '2024-01-01' AND '2024-12-31';
            """, 

        #Join Queries

        query_list[20]: """
            SELECT AVG(cp.price_inr) AS btc_avg,
            AVG(op.price_usd) AS oil_avg
            FROM historical_prices cp
            JOIN oil_prices op ON cp.date = op.date
            WHERE cp.coin_id='bitcoin'
            AND cp.date BETWEEN '2025-04-21' AND '2025-12-31';
            """,

        query_list[21]: """
            SELECT cp.date, cp.price_inr AS btc_price, sp.close AS sp500
            FROM historical_prices cp
            JOIN stock_prices sp ON cp.date = sp.date
            WHERE cp.coin_id='bitcoin'
            AND sp.ticker='^GSPC';
            """,

        query_list[22]: """
            SELECT cp.date, cp.price_inr, sp.close
            FROM historical_prices cp
            JOIN stock_prices sp ON cp.date = sp.date
            WHERE cp.coin_id='ethereum'
            AND sp.ticker='^IXIC'
            AND cp.date BETWEEN '2025-04-21' AND '2025-12-31';
            """,

        query_list[23]: """
            SELECT op.date, op.price_usd AS oil_price, cp.price_inr AS btc_price
            FROM oil_prices op
            JOIN historical_prices cp ON op.date = cp.date
            WHERE cp.coin_id='bitcoin'
            AND op.price_usd > (SELECT AVG(price_usd) FROM oil_prices);
            """,

        query_list[24]: """
            SELECT cp.date, cp.coin_id, cp.price_inr, sp.close AS nifty
            FROM historical_prices cp
            JOIN stock_prices sp ON cp.date = sp.date
            WHERE sp.ticker='^NSEI';
            """,

        query_list[25]: """
            SELECT sp.date, sp.close, op.price_usd
            FROM stock_prices sp
            JOIN oil_prices op ON sp.date = op.date
            WHERE sp.ticker='^GSPC';
            """,

        query_list[26]: """
            SELECT cp.date, cp.price_inr AS btc_price, op.price_usd AS oil_price
            FROM historical_prices cp
            JOIN oil_prices op ON cp.date = op.date
            WHERE cp.coin_id='bitcoin';
            """,

        query_list[27]: """
            SELECT cp.date, cp.price_inr, sp.close
            FROM historical_prices cp
            JOIN stock_prices sp ON cp.date = sp.date
            WHERE cp.coin_id='ethereum'
            AND sp.ticker='^IXIC';
            """,

        query_list[28]: """
            SELECT cp.date, cp.coin_id, cp.price_inr, sp.ticker, sp.close
            FROM historical_prices cp
            JOIN stock_prices sp ON cp.date = sp.date
            WHERE cp.date BETWEEN '2025-04-21' AND '2025-12-31';
            """,

        query_list[29]: """
            SELECT cp.date,
            cp.price_inr AS btc_price,
            op.price_usd AS oil_price,
            sp.close AS sp500
            FROM historical_prices cp
            JOIN oil_prices op ON cp.date = op.date
            JOIN stock_prices sp ON cp.date = sp.date
            WHERE cp.coin_id='bitcoin'
            AND sp.ticker='^GSPC';
            """,  
}

    # Step 3: Selectbox
    selected_query = st.selectbox("📌 Select a Query", query_list)

    # Step 4: Run query
    if st.button("▶ Run Query"):
        sql = query_map[selected_query]
        result = pd.read_sql(sql, engine)
        st.success("Query executed successfully")
        st.dataframe(result, use_container_width=True)
    st.info("💡 These queries are executed directly on the SQL database")


elif page == "🪙 Top 5 Crypto Analysis":

    st.title("🪙 Top 5 Crypto Analysis")
    st.caption("Daily price analysis for top cryptocurrencies")


    coins = pd.read_sql("""
        SELECT DISTINCT coin_id
        FROM historical_prices
    """, engine)['coin_id'].tolist()


    selected_coin = st.selectbox("Select a Cryptocurrency", coins)

    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", date(2020, 1, 1), key="c1")
    with col2:
        end_date = st.date_input("End Date", date.today(), key="c2")


        price_df = pd.read_sql(f"""
        SELECT date, price_inr
        FROM historical_prices
        WHERE coin_id='{selected_coin}'
        AND date BETWEEN '{start_date}' AND '{end_date}'
        ORDER BY date
    """, engine)


    st.subheader(f"📈 {selected_coin.upper()} Price Trend")
    st.line_chart(price_df.set_index('date'))

    st.dataframe(price_df, use_container_width=True)  
