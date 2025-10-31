import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
import numpy as np
import matplotlib.pyplot as plt
from datetime import date
import matplotlib.dates as mdates
from mplfinance.original_flavor import candlestick_ohlc

# --- Database setup ---
conn = sqlite3.connect("stockdb.sqlite")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS stocks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company TEXT NOT NULL,
    date TEXT NOT NULL,
    price REAL NOT NULL
)
""")
conn.commit()

# --- Tkinter setup ---
root = tk.Tk()
root.title("Stock Market Price Tracker")
root.geometry("800x550")

# --- UI Components ---
tk.Label(root, text="Company Name:").pack()
company_entry = tk.Entry(root)
company_entry.pack()

tk.Label(root, text="Stock Price:").pack()
price_entry = tk.Entry(root)
price_entry.pack()

# --- Table (Treeview) setup ---
table_frame = tk.Frame(root)
table_frame.pack(pady=10)

columns = ("Company", "Date", "Price")
tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=10)
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor="center", width=200)
tree.pack()

def refresh_table():
    """Reload data into the table"""
    for row in tree.get_children():
        tree.delete(row)
    cursor.execute("SELECT company, date, price FROM stocks ORDER BY id DESC")
    for row in cursor.fetchall():
        tree.insert("", tk.END, values=row)

def add_stock():
    company = company_entry.get().strip()
    price = price_entry.get().strip()
    if not company or not price:
        messagebox.showwarning("Warning", "Please fill all fields!")
        return
    try:
        price_val = float(price)
    except ValueError:
        messagebox.showwarning("Warning", "Please enter a valid number for price!")
        return
    cursor.execute("INSERT INTO stocks (company, date, price) VALUES (?, ?, ?)",
                   (company, date.today().isoformat(), price_val))
    conn.commit()
    messagebox.showinfo("Success", "Stock record added!")
    company_entry.delete(0, tk.END)
    price_entry.delete(0, tk.END)
    refresh_table()

def analyze_stocks():
    cursor.execute("SELECT price FROM stocks")
    data = [r[0] for r in cursor.fetchall()]
    if not data:
        messagebox.showwarning("No Data", "No stock data available!")
        return
    arr = np.array(data)
    msg = (
        f"Average Price: {np.mean(arr):.2f}\n"
        f"Highest Price: {np.max(arr):.2f}\n"
        f"Lowest Price: {np.min(arr):.2f}"
    )
    messagebox.showinfo("Stock Analysis", msg)

def plot_prices():
    cursor.execute("SELECT date, price FROM stocks ORDER BY date")
    data = cursor.fetchall()
    if not data:
        messagebox.showwarning("No Data", "No stock data available!")
        return

    # Convert to simulated OHLC data (for realistic trading chart)
    dates = [mdates.datestr2num(d[0]) for d in data]
    prices = np.array([d[1] for d in data])

    # Create fake open, high, low, close for realism
    opens = prices + np.random.uniform(-2, 2, len(prices))
    closes = prices + np.random.uniform(-2, 2, len(prices))
    highs = np.maximum(opens, closes) + np.random.uniform(1, 3, len(prices))
    lows = np.minimum(opens, closes) - np.random.uniform(1, 3, len(prices))

    ohlc = np.column_stack((dates, opens, highs, lows, closes))

    # --- Plot ---
    fig, ax = plt.subplots(figsize=(9, 5))
    candlestick_ohlc(ax, ohlc, width=0.6, colorup='green', colordown='red', alpha=0.8)

    # Add 3-day simple moving average
    if len(prices) >= 3:
        sma = np.convolve(prices, np.ones(3)/3, mode='valid')
        ax.plot(dates[1:len(sma)+1], sma, label='3-Day SMA', color='blue', linewidth=1.5)

    # Styling
    ax.xaxis_date()
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
    plt.xticks(rotation=45)
    plt.title("Stock Price Candlestick Chart")
    plt.xlabel("Date")
    plt.ylabel("Price ($)")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()

# --- Buttons ---
button_frame = tk.Frame(root)
button_frame.pack(pady=5)

tk.Button(button_frame, text="Add Stock", command=add_stock, bg="lightgreen").grid(row=0, column=0, padx=5)
tk.Button(button_frame, text="Refresh Table", command=refresh_table, bg="lightblue").grid(row=0, column=1, padx=5)
tk.Button(button_frame, text="Analyze Stocks", command=analyze_stocks, bg="khaki").grid(row=0, column=2, padx=5)
tk.Button(button_frame, text="Plot Trend", command=plot_prices, bg="orange").grid(row=0, column=3, padx=5)

# Load table initially
refresh_table()
root.mainloop()
