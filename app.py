# app.py
# WallStreetWizard - AI powered stock analysis tool
# Built with Streamlit, DeepSeek, Supabase, and scikit-learn

import streamlit as st
from dotenv import load_dotenv
import os
from auth import login_user, signup_user, logout_user, save_api_key
from deepseek import (validate_api_key, research_stocks, get_stock_opinion,
                      get_similar_stocks, find_ticker, get_stock_analysis,
                      get_whatif_commentary)
from data import get_stock_data, get_sp500_data, get_stock_info, validate_ticker, get_whatif_data
from analysis import compute_statistics, run_ml, compute_whatif
from charts import (plot_stock_price, plot_ml_predictions,
                    plot_comparison, plot_whatif)

load_dotenv()

# page configuration
st.set_page_config(
    page_title="WallStreetWizard",
    page_icon="🧙",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# grey background styling
st.markdown("""
    <style>
        .stApp {
            background-color: #f0f2f6;
        }
        .block-container {
            background-color: #ffffff;
            padding: 2rem;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        .stButton > button {
            width: 100%;
            background-color: #1f4e79;
            color: white;
            border-radius: 8px;
            padding: 0.5rem;
            border: none;
        }
        .stButton > button:hover {
            background-color: #2e75b6;
        }
    </style>
""", unsafe_allow_html=True)

# session state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "api_key" not in st.session_state:
    st.session_state.api_key = None
if "page" not in st.session_state:
    st.session_state.page = "login"
if "user" not in st.session_state:
    st.session_state.user = None
if "selected_option" not in st.session_state:
    st.session_state.selected_option = None


# ==================== LOGIN PAGE ====================
def show_login_page():
    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.title("🧙 WallStreetWizard")
        st.subheader("AI powered stock analysis")
        st.divider()

        tab1, tab2 = st.tabs(["Login", "Sign Up"])

        with tab1:
            st.subheader("Welcome back!")
            email = st.text_input("Email", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")

            if st.button("Login", use_container_width=True):
                if email and password:
                    with st.spinner("Logging in..."):
                        result = login_user(email, password)
                    if result["success"]:
                        st.session_state.logged_in = True
                        st.session_state.user = result["user"]
                        if result["has_api_key"]:
                            st.session_state.api_key = result["api_key"]
                            st.session_state.page = "main"
                        else:
                            st.session_state.page = "api_key"
                        st.rerun()
                    else:
                        st.error("Invalid email or password. Please try again.")
                else:
                    st.warning("Please enter your email and password.")

        with tab2:
            st.subheader("Create an account")
            new_email = st.text_input("Email", key="signup_email")
            new_password = st.text_input("Password", type="password", key="signup_password")
            confirm_password = st.text_input("Confirm Password", type="password", key="confirm_password")

            if st.button("Sign Up", use_container_width=True):
                if new_email and new_password and confirm_password:
                    if new_password != confirm_password:
                        st.error("Passwords do not match.")
                    elif len(new_password) < 6:
                        st.error("Password must be at least 6 characters.")
                    else:
                        with st.spinner("Creating account..."):
                            result = signup_user(new_email, new_password)
                        if result["success"]:
                            st.success("Account created! Please check your email to verify your account then log in.")
                        else:
                            st.error(f"Signup failed: {result['error']}")
                else:
                    st.warning("Please fill in all fields.")


# ==================== API KEY PAGE ====================
def show_api_key_page():
    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.title("🧙 WallStreetWizard")
        st.subheader("One last step!")
        st.divider()

        st.markdown("""
        ### Set up your DeepSeek API Key
        WallStreetWizard uses DeepSeek AI to power stock research and analysis.
        You'll need your own API key to use these features.

        **How to get a DeepSeek API key:**
        1. Go to [platform.deepseek.com](https://platform.deepseek.com)
        2. Create a free account
        3. Click **API Keys** in the dashboard
        4. Click **Create new key**
        5. Copy and paste it below

        > Your key is stored securely and never shared.
        """)

        api_key = st.text_input("Enter your DeepSeek API Key",
                                type="password",
                                placeholder="sk-...")

        if st.button("Save and Continue", use_container_width=True):
            if api_key:
                with st.spinner("Validating your API key..."):
                    is_valid = validate_api_key(api_key)
                if is_valid:
                    # save key to Supabase
                    save_api_key(st.session_state.user.id, api_key)
                    st.session_state.api_key = api_key
                    st.session_state.page = "setup_complete"
                    st.rerun()
                else:
                    st.error("Invalid API key. Please check and try again.")
            else:
                st.warning("Please enter your API key.")


# ==================== SETUP COMPLETE PAGE ====================
def show_setup_complete():
    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.title("🎉 You're all set!")
        st.divider()
        st.success("Your DeepSeek API key has been saved successfully!")

        st.markdown("""
        ### Here's what you can do with WallStreetWizard:

        🔍 **Research Stocks** — Describe what you're looking for and let AI find the best stocks for you

        📈 **Stock Analysis** — Deep dive into any stock with ML predictions and AI powered analysis

        💰 **What If Simulator** — See what would have happened if you invested in any stock
        """)

        if st.button("Let's Go! →", use_container_width=True):
            st.session_state.page = "main"
            st.rerun()


# ==================== MAIN APP ====================
def show_main_app():
    # sidebar
    with st.sidebar:
        st.title("🧙 WallStreetWizard")
        st.divider()

        if st.button("🔍 Research Stocks", use_container_width=True):
            st.session_state.selected_option = "research"

        if st.button("📈 Stock Analysis", use_container_width=True):
            st.session_state.selected_option = "analysis"

        if st.button("💰 What If Simulator", use_container_width=True):
            st.session_state.selected_option = "whatif"

        st.divider()
        if st.button("Logout", use_container_width=True):
            logout_user()
            st.session_state.logged_in = False
            st.session_state.api_key = None
            st.session_state.page = "login"
            st.session_state.user = None
            st.session_state.selected_option = None
            st.rerun()

    # main content
    if st.session_state.selected_option is None:
        show_home()
    elif st.session_state.selected_option == "research":
        show_research()
    elif st.session_state.selected_option == "analysis":
        show_analysis()
    elif st.session_state.selected_option == "whatif":
        show_whatif()


# ==================== HOME ====================
def show_home():
    st.title("🧙 Welcome to WallStreetWizard")
    st.subheader("What would you like to do today?")
    st.divider()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        ### 🔍 Research Stocks
        Describe what you're looking for and let AI find the best stocks for you.
        """)
        if st.button("Research Stocks →"):
            st.session_state.selected_option = "research"
            st.rerun()

    with col2:
        st.markdown("""
        ### 📈 Stock Analysis
        Deep dive into any stock with ML predictions and AI powered analysis.
        """)
        if st.button("Stock Analysis →"):
            st.session_state.selected_option = "analysis"
            st.rerun()

    with col3:
        st.markdown("""
        ### 💰 What If Simulator
        See what would have happened if you invested in any stock.
        """)
        if st.button("What If Simulator →"):
            st.session_state.selected_option = "whatif"
            st.rerun()


# ==================== RESEARCH STOCKS ====================
def show_research():
    st.title("🔍 Research Stocks")
    st.subheader("Describe what you're looking for")
    st.divider()

    query = st.text_input("What kind of stocks are you looking for?",
                          placeholder="e.g. high growth AI stocks under $50, dividend stocks with low risk...")

    if st.button("Find Stocks", use_container_width=True):
        if query:
            with st.spinner("DeepSeek is researching stocks for you..."):
                results = research_stocks(query, st.session_state.api_key)

            if results and len(results.get("stocks", [])) > 0:
                st.success(f"Found {len(results['stocks'])} stocks matching your criteria!")

                for stock in results["stocks"]:
                    ticker = stock["ticker"]
                    company = stock["company"]

                    with st.expander(f"**{company} ({ticker})**", expanded=True):
                        col1, col2 = st.columns([2, 1])

                        with col1:
                            # get stock info
                            with st.spinner(f"Loading {ticker} data..."):
                                info = get_stock_info(ticker)
                                df = get_stock_data(ticker, period="1y")

                            if info:
                                st.markdown(f"**Current Price:** ${info['current_price']:.2f}")
                                st.markdown(f"**Day Change:** {info['day_change']:.2f}%")
                                st.markdown(f"**Sector:** {info['sector']}")
                                st.markdown(f"**Why it matches:** {stock['reason']}")
                                st.markdown(f"**Sentiment:** {stock['sentiment']} | **Risk:** {stock['risk']}")

                            # quick price chart
                            if df is not None:
                                df, _ = compute_statistics(df)
                                fig = plot_stock_price(df, ticker, company)
                                st.pyplot(fig)

                        with col2:
                            # AI opinion
                            st.markdown("**AI Analysis:**")
                            with st.spinner("Getting AI opinion..."):
                                opinion = get_stock_opinion(ticker, company, st.session_state.api_key)
                            st.write(opinion)

                            # similar stocks
                            st.markdown("**Similar Stocks:**")
                            with st.spinner("Finding similar stocks..."):
                                similar = get_similar_stocks(ticker, company, st.session_state.api_key)
                            for s in similar.get("similar", []):
                                st.markdown(f"• **{s['ticker']}** — {s['reason']}")
            else:
                st.error("Could not find stocks matching your criteria. Try a different query.")
        else:
            st.warning("Please enter what you're looking for.")


# ==================== STOCK ANALYSIS ====================
def show_analysis():
    st.title("📈 Stock Analysis")
    st.subheader("Enter a stock ticker or company name")
    st.divider()

    col1, col2 = st.columns([3, 1])

    with col1:
        query = st.text_input("Stock ticker or company name",
                              placeholder="e.g. AAPL or Apple")
    with col2:
        compare_ticker = st.text_input("Compare against",
                                       placeholder="e.g. SPY")

    if st.button("Analyze", use_container_width=True):
        if query:
            # find ticker if company name entered
            with st.spinner("Finding ticker..."):
                if not query.isupper() or len(query) > 5:
                    ticker = find_ticker(query, st.session_state.api_key)
                else:
                    ticker = query.upper()

            if ticker == "UNKNOWN" or not validate_ticker(ticker):
                st.error(f"Could not find a valid ticker for '{query}'. Please try again.")
                return

            # get stock info
            with st.spinner(f"Loading {ticker} data..."):
                info = get_stock_info(ticker)
                df = get_stock_data(ticker)

            if df is None or info is None:
                st.error("Could not load stock data. Please try again.")
                return

            company = info["name"]

            # show stock info header
            st.subheader(f"{company} ({ticker})")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Current Price", f"${info['current_price']:.2f}")
            col2.metric("Day Change", f"{info['day_change']:.2f}%")
            col3.metric("52W High", f"${info['52_week_high']:.2f}")
            col4.metric("52W Low", f"${info['52_week_low']:.2f}")

            st.divider()

            # compute statistics
            with st.spinner("Computing statistics..."):
                df, stats = compute_statistics(df)

            st.subheader("📊 Statistics")
            col1, col2, col3 = st.columns(3)
            col1.metric("Avg Daily Return", f"{stats['avg_return']:.4f}%")
            col2.metric("Volatility", f"{stats['avg_volatility']:.4f}%")
            col3.metric("Max Daily Return", f"{stats['max_return']:.4f}%")

            # price history chart
            st.subheader("📈 Price History")
            fig = plot_stock_price(df, ticker, company)
            st.pyplot(fig)

            # ML predictions
            st.subheader("🤖 ML Price Prediction")
            with st.spinner("Running ML model (this may take a moment)..."):
                dates, y_test, y_pred, score = run_ml(df)

            st.markdown(f"**Model R² Score: {score:.4f}** (1.0 = perfect, 0.0 = no better than guessing)")
            fig = plot_ml_predictions(dates, y_test, y_pred, ticker, company, score)
            st.pyplot(fig)

            # comparison chart
            if compare_ticker:
                st.subheader(f"📊 {ticker} vs {compare_ticker.upper()}")
                with st.spinner(f"Loading {compare_ticker.upper()} data..."):
                    df_compare = get_stock_data(compare_ticker.upper())
                if df_compare is not None:
                    fig = plot_comparison(df, df_compare, ticker, company, compare_ticker.upper())
                    st.pyplot(fig)
                else:
                    st.error(f"Could not load data for {compare_ticker.upper()}")

            # DeepSeek analysis
            st.subheader("🧠 AI Deep Dive Analysis")
            with st.spinner("DeepSeek is analyzing this stock..."):
                analysis = get_stock_analysis(ticker, company, st.session_state.api_key)
            st.write(analysis)

        else:
            st.warning("Please enter a stock ticker or company name.")


# ==================== WHAT IF SIMULATOR ====================
def show_whatif():
    st.title("💰 What If Simulator")
    st.subheader("See what would have happened if you had invested")
    st.divider()

    col1, col2, col3 = st.columns(3)

    with col1:
        query = st.text_input("Stock ticker or company name",
                              placeholder="e.g. AAPL or Apple")
    with col2:
        investment = st.number_input("Investment amount ($)",
                                     min_value=100,
                                     max_value=1000000,
                                     value=1000,
                                     step=100)
    with col3:
        years = st.slider("Years ago", min_value=1, max_value=2, value=1)

    if st.button("Simulate", use_container_width=True):
        if query:
            # find ticker
            with st.spinner("Finding ticker..."):
                if not query.isupper() or len(query) > 5:
                    ticker = find_ticker(query, st.session_state.api_key)
                else:
                    ticker = query.upper()

            if ticker == "UNKNOWN" or not validate_ticker(ticker):
                st.error(f"Could not find a valid ticker for '{query}'. Please try again.")
                return

            info = get_stock_info(ticker)
            company = info["name"] if info else ticker

            # get historical data
            with st.spinner("Loading historical data..."):
                df_stock = get_whatif_data(ticker, years)
                df_sp500 = get_sp500_data(period=f"{years}y")

            if df_stock is None:
                st.error("Could not load stock data. Please try again.")
                return

            # compute returns
            results = compute_whatif(df_stock, df_sp500, investment)

            if results is None:
                st.error("Could not compute returns. Please try again.")
                return

            # show results
            st.subheader(f"Results for ${investment:,} in {company} ({ticker}) {years} year(s) ago")
            st.divider()

            col1, col2, col3 = st.columns(3)
            col1.metric(
                f"{company} Value Today",
                f"${results['stock_final_value']:,.2f}",
                f"{results['stock_return_pct']:.1f}%"
            )
            col2.metric(
                "S&P 500 Value Today",
                f"${results['sp500_final_value']:,.2f}",
                f"{results['sp500_return_pct']:.1f}%"
            )
            col3.metric(
                "Profit / Loss",
                f"${results['profit_loss']:,.2f}",
                f"vs S&P 500: {results['stock_return_pct'] - results['sp500_return_pct']:.1f}%"
            )

            # what if chart
            fig = plot_whatif(df_stock, df_sp500, ticker, company, investment)
            st.pyplot(fig)

            # AI commentary
            st.subheader("🧠 AI Commentary")
            with st.spinner("Getting AI commentary..."):
                commentary = get_whatif_commentary(
                    ticker, company, investment, years,
                    results["stock_final_value"],
                    results["sp500_return_pct"],
                    st.session_state.api_key
                )
            st.write(commentary)

        else:
            st.warning("Please enter a stock ticker or company name.")


# ==================== ROUTING ====================
if st.session_state.page == "login":
    show_login_page()
elif st.session_state.page == "api_key":
    show_api_key_page()
elif st.session_state.page == "setup_complete":
    show_setup_complete()
elif st.session_state.page == "main":
    show_main_app()