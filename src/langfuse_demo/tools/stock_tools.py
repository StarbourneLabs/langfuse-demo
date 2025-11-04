"""Stock price checking tools."""

from langchain_core.tools import tool


@tool
def check_stock_price(ticker: str) -> str:
    """Check the current stock price for a given ticker symbol.

    Args:
        ticker: Stock ticker symbol (e.g., 'AAPL', 'GOOGL', 'MSFT', 'TSLA')

    Returns:
        Current stock price as a string with mock data.
    """
    # Mock stock prices for demonstration
    mock_prices = {
        "AAPL": "$178.50",
        "GOOGL": "$142.30",
        "MSFT": "$380.75",
        "TSLA": "$245.60",
        "AMZN": "$155.20",
        "META": "$412.90",
        "NVDA": "$495.30",
    }

    ticker_upper = ticker.upper()
    price = mock_prices.get(ticker_upper, "$100.00")

    return f"Stock price for {ticker_upper}: {price} (mock data)"
