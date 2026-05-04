# deepseek.py
# Handles all DeepSeek API calls

import requests
import json

# base URL for DeepSeek API
DEEPSEEK_URL = "https://api.deepseek.com/chat/completions"

# simple model for fast queries
DEEPSEEK_FAST = "deepseek-v4-flash"

# pro model for complex analysis
DEEPSEEK_PRO = "deepseek-v4-pro"


def call_deepseek(prompt, api_key, model=DEEPSEEK_FAST):
    # make a call to the DeepSeek API
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    body = {
        "model": model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 1000
    }
    try:
        response = requests.post(DEEPSEEK_URL, headers=headers, json=body)
        data = response.json()
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Error calling DeepSeek: {str(e)}"


def validate_api_key(api_key):
    # validate the API key by making a simple test call
    result = call_deepseek("Say hello in one word.", api_key)
    if "Error" in result:
        return False
    return True


def research_stocks(query, api_key):
    # use DeepSeek to find stocks based on natural language query
    prompt = f"""
    You are a financial analyst. Based on this criteria: "{query}"
    Return exactly 5 stock recommendations in this JSON format only, no other text:
    {{
        "stocks": [
            {{
                "ticker": "AAPL",
                "company": "Apple Inc",
                "reason": "Brief reason why this matches the criteria",
                "sentiment": "Bullish/Bearish/Neutral",
                "risk": "Low/Medium/High"
            }}
        ]
    }}
    """
    result = call_deepseek(prompt, api_key)
    try:
        # clean the response and parse JSON
        result = result.strip()
        if "```json" in result:
            result = result.split("```json")[1].split("```")[0]
        elif "```" in result:
            result = result.split("```")[1].split("```")[0]
        return json.loads(result)
    except:
        return {"stocks": []}


def get_stock_opinion(ticker, company, api_key):
    # get DeepSeek's opinion on a stock based on recent news
    prompt = f"""
    You are a financial analyst. Give a brief analysis of {company} ({ticker}).
    Cover these points in 3-4 sentences total:
    1. Recent news sentiment
    2. Key risks
    3. Overall outlook
    Keep it concise and factual.
    """
    return call_deepseek(prompt, api_key)


def get_similar_stocks(ticker, company, api_key):
    # get similar stocks to the one being analyzed
    prompt = f"""
    List 3 stocks similar to {company} ({ticker}).
    Return in this JSON format only, no other text:
    {{
        "similar": [
            {{
                "ticker": "MSFT",
                "company": "Microsoft",
                "reason": "Brief reason why similar"
            }}
        ]
    }}
    """
    result = call_deepseek(prompt, api_key)
    try:
        result = result.strip()
        if "```json" in result:
            result = result.split("```json")[1].split("```")[0]
        elif "```" in result:
            result = result.split("```")[1].split("```")[0]
        return json.loads(result)
    except:
        return {"similar": []}


def find_ticker(query, api_key):
    # use DeepSeek to find a ticker from a company name or description
    prompt = f"""
    What is the stock ticker symbol for: "{query}"?
    Return only the ticker symbol, nothing else. 
    For example: AAPL
    If you cannot find a ticker, return: UNKNOWN
    """
    result = call_deepseek(prompt, api_key)
    return result.strip().upper()


def get_stock_analysis(ticker, company, api_key):
    # get a deep dive analysis of a stock using DeepSeek Pro
    prompt = f"""
    You are a senior financial analyst. Provide a deep dive analysis of {company} ({ticker}).
    Cover these 4 areas:

    1. Business Model: How exactly do they make money? Core product in plain English.

    2. Moat and Competition: Top 3 competitors. Does {ticker} have a unique technological 
    advantage or patent that competitors lack?

    3. Catalyst: Upcoming product launches, regulatory approvals, or partnerships 
    in the next 12 months.

    4. Risk Assessment: 3 key risks focusing on accounting irregularities, 
    customer concentration, and competitive threats.

    Keep each section concise and factual. Use bullet points where appropriate.
    """
    return call_deepseek(prompt, api_key, model=DEEPSEEK_PRO)


def get_whatif_commentary(ticker, company, investment, years, total_return, vs_sp500, api_key):
    # get AI commentary on a what if simulation
    prompt = f"""
    An investor put ${investment:,} into {company} ({ticker}) {years} years ago.
    Their investment is now worth ${total_return:,.2f}.
    The S&P 500 returned {vs_sp500:.1f}% over the same period.

    Write 2-3 sentences of insightful commentary on this investment outcome.
    Compare it to the market and explain what drove the performance.
    Keep it conversational and interesting.
    """
    return call_deepseek(prompt, api_key)