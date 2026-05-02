import csv
import os
import yfinance as yf

# Global list to store portfolio data
portfolio = []

# ---------------- PRETTY UTILITIES ----------------
def header(title):
    print(f"\n{'='*40}")
    print(f"  {title}")
    print(f"{'='*40}")

def success(msg): print(f"  [✔] {msg}")
def error(msg):   print(f"  [✘] {msg}")
def info(msg):    print(f"  [i] {msg}")

# ---------------- LIVE PRICE FETCH ----------------
def get_live_price(ticker):
    """Fetches latest price. Returns None if failed."""
    try:
        stock = yf.Ticker(ticker)
        data = stock.history(period="1d")
        if not data.empty:
            return round(data['Close'].iloc[-1], 2)
        return None
    except:
        return None

# ---------------- LOAD / SAVE ----------------
def load_portfolio():
    global portfolio
    portfolio = []
    if os.path.exists("portfolio.csv"):
        try:
            with open("portfolio.csv", "r") as file:
                reader = csv.DictReader(file)
                for row in reader:
                    portfolio.append({
                        "Stock": row["Stock"],
                        "Buy Price": float(row["Buy Price"]),
                        "Quantity": int(row["Quantity"]),
                        "Current Price": float(row["Current Price"]),
                    })
            success("Data synchronized from local storage.")
        except Exception as e:
            error(f"Sync failed: {e}")
    else:
        info("First time use? Starting a fresh portfolio.")

def save_portfolio():
    try:
        with open("portfolio.csv", "w", newline="") as file:
            fieldnames = ["Stock", "Buy Price", "Quantity", "Current Price"]
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            # We only save raw data; P/L is calculated on the fly
            for s in portfolio:
                writer.writerow({
                    "Stock": s["Stock"],
                    "Buy Price": s["Buy Price"],
                    "Quantity": s["Quantity"],
                    "Current Price": s["Current Price"]
                })
    except Exception as e:
        error(f"File save error: {e}")

# ---------------- ACTIONS ----------------
def add_stock():
    header("ADD / UPDATE HOLDINGS")
    ticker = input(" > Enter Stock Ticker (e.g. AAPL, TSLA, GOOG): ").upper().strip()
    
    print(f" > Connecting to market for {ticker}...")
    live_p = get_live_price(ticker)
    
    if live_p is None:
        error("Ticker not found. Please verify the symbol.")
        return

    try:
        qty = int(input(f" > Quantity to add: "))
        buy_p = float(input(f" > Purchase Price (Market: {live_p}): "))
    except ValueError:
        error("Invalid input. Please use numbers.")
        return

    for s in portfolio:
        if s["Stock"] == ticker:
            # Weighted Average Logic
            total_qty = s["Quantity"] + qty
            s["Buy Price"] = ((s["Buy Price"] * s["Quantity"]) + (buy_p * qty)) / total_qty
            s["Quantity"] = total_qty
            s["Current Price"] = live_p
            save_portfolio()
            success(f"Position in {ticker} updated!")
            return

    portfolio.append({"Stock": ticker, "Buy Price": buy_p, "Quantity": qty, "Current Price": live_p})
    save_portfolio()
    success(f"{ticker} added to your vault.")

def refresh_prices():
    header("MARKET REFRESH")
    if not portfolio:
        info("Nothing to update.")
        return
    
    print(" > Refreshing prices... Please wait.")
    for s in portfolio:
        new_p = get_live_price(s["Stock"])
        if new_p: s["Current Price"] = new_p
    
    save_portfolio()
    success("All positions updated to current market values.")

def view_portfolio():
    header("PORTFOLIO DASHBOARD")
    if not portfolio:
        info("Your portfolio is currently empty.")
        return

    total_inv = 0
    total_val = 0

    # Column Headers
    print(f"{'TICKER':<10}{'QTY':<8}{'AVG BUY':<12}{'CURRENT':<12}{'P/L %':<12}{'VALUE':<10}")
    print("-" * 75)

    for s in portfolio:
        p_l_per = ((s['Current Price'] - s['Buy Price']) / s['Buy Price'] * 100) if s['Buy Price'] != 0 else 0
        curr_val = s['Current Price'] * s['Quantity']
        
        total_inv += (s['Buy Price'] * s['Quantity'])
        total_val += curr_val
        
        # Add visual indicators for Profit/Loss
        trend = "▲" if p_l_per >= 0 else "▼"
        
        print(f"{s['Stock']:<10}{s['Quantity']:<8}{s['Buy Price']:<12.2f}"
              f"{s['Current Price']:<12.2f}{trend} {p_l_per:>6.2f}%    {curr_val:,.2f}")

    # Summary
    net_pl = total_val - total_inv
    net_per = (net_pl / total_inv * 100) if total_inv != 0 else 0
    net_trend = "PROFIT" if net_pl >= 0 else "LOSS"

    print("-" * 75)
    print(f"{'OVERALL':<42}{net_per:>7.2f}%    {total_val:,.2f}")
    print(f"\nInvestment: {total_inv:,.2f} | Current: {total_val:,.2f}")
    print(f"{net_trend} (Result): {net_pl:,.2f}")
    print("-" * 75)

# ---------------- MAIN ----------------
def main():
    load_portfolio()
    while True:
        print(f"\n=== STOCK TRACKER PRO ===")
        print("1. Add / Update Stock")
        print("2. View Portfolio Summary")
        print("3. Refresh Live Prices")
        print("4. Delete Stock")
        print("5. Exit")
        
        choice = input("\n  Select Option: ")
        
        if choice == "1": add_stock()
        elif choice == "2": view_portfolio()
        elif choice == "3": refresh_prices()
        elif choice == "4":
            name = input(" > Ticker to delete: ").upper().strip()
            portfolio[:] = [s for s in portfolio if s["Stock"] != name]
            save_portfolio()
            success(f"{name} removed.")
        elif choice == "5":
            print("\n  Closing... Happy Investing!")
            break
        else:
            error("Invalid choice.")

if __name__ == "__main__":
    main()