Task 2: Stock Portfolio Tracker
A Python-based tool to track and manage stock investments with Live Market Data.
Features
Real-time Prices: Fetches live data using yfinance.
Weighted Average: Automatically updates cost basis for existing stocks.
Portfolio Summary: Displays Total Investment, Current Value, and Net
 P/L.
Auto-Save: Data is stored in portfolio.csv.
Visual UI: Clean tabular view with trend indicators (▲/▼).
Installation
pip install yfinance
Calculations:
Total Investment: Quantity * Buy Price
Profit/Loss %:[{Current Price - Buy Price}/{Buy Price}] * 100
Author
Nabila Ashiq