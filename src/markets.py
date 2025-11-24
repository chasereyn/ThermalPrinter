'''
Markets handling module for fetching and formatting market data
'''

import yfinance as yf

WIDTH = 48

def get_market_data(tickers):
    """
    Fetch market data for given tickers using yfinance.
    
    Args:
        tickers: List of ticker symbols (e.g., ['VOO', 'QQQ', 'TSLA', 'AAPL'])
                For crypto, use format like 'BTC-USD'
    
    Returns:
        List of dicts with ticker, price, and change_percent
    """
    market_data = []
    
    for ticker in tickers:
        try:
            # For crypto, yfinance uses format like BTC-USD
            if ticker == 'BTC':
                ticker_symbol = 'BTC-USD'
            else:
                ticker_symbol = ticker
            
            stock = yf.Ticker(ticker_symbol)
            info = stock.info
            
            # Get current price - try multiple fields
            current_price = (info.get('currentPrice') or 
                           info.get('regularMarketPrice') or
                           info.get('price') or
                           info.get('lastPrice'))
            
            # Get previous close for calculating change
            prev_close = (info.get('previousClose') or 
                         info.get('regularMarketPreviousClose'))
            
            # If we don't have price from info, try getting from history
            if not current_price:
                hist = stock.history(period="1d", interval="1m")
                if not hist.empty:
                    current_price = hist['Close'].iloc[-1]
                    if not prev_close:
                        prev_close = hist['Close'].iloc[0] if len(hist) > 1 else current_price
            
            if current_price:
                if prev_close:
                    change = current_price - prev_close
                    change_percent = (change / prev_close) * 100
                else:
                    # If no previous close, set change to 0
                    change_percent = 0.0
                
                market_data.append({
                    'ticker': ticker,
                    'price': current_price,
                    'change_percent': change_percent
                })
        except Exception as e:
            print(f"Error fetching data for {ticker}: {e}")
            # Continue with other tickers even if one fails
            continue
    
    return market_data


def format_market_section(tickers=None):
    """
    Format market data into report lines for specified width.
    
    Args:
        tickers: List of ticker symbols (default: ['VOO', 'QQQ', 'BTC', 'TSLA', 'AAPL'])
    
    Returns:
        List of formatted lines for the markets section
    """
    if tickers is None:
        tickers = ['VOO', 'QQQ', 'BTC', 'TSLA', 'AAPL']
    
    lines = []
    
    # Fetch market data
    market_data = get_market_data(tickers)
    
    if not market_data:
        lines.append('  Market data unavailable')
        return lines
    
    # Format each ticker
    for data in market_data:
        ticker = data['ticker']
        price = data['price']
        change_percent = data['change_percent']
        
        # Format price - handle different price ranges
        if price >= 1000:
            # For prices >= 1000, use comma formatting without decimals (like BTC)
            price_str = f"${price:,.0f}"
        else:
            # For prices < 1000, use 2 decimal places
            price_str = f"${price:.2f}"
        
        # Format change percentage with sign
        if change_percent >= 0:
            change_str = f"+{change_percent:.1f}%"
        else:
            change_str = f"{change_percent:.1f}%"
        
        # Format line to match: "VOO    $485.23  +1.2%"
        # Ticker (4 chars) + 4 spaces + price + 2 spaces + change
        line = f"{ticker:4}    {price_str}  {change_str}"
        lines.append(line)
    
    return lines

