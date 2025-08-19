from selenium import webdriver
import sys
import time
from utils import open_driver, clear_console
import threading
import dash
from dash import dcc, html
import plotly.graph_objs as go

# Shared state for the price
price_1: float = 0.0
price_2:float = 0.0
delta_history: list = []
time_history: list = []
symbol_glob: str = "BTC"

def compare_price(price_1: float, price_2: float) -> float:
    """
    Resets the price to a default value if it is zero.
    """
    if price_1 == price_2:
        return True
    else:
        return False
    
def get_price(driver_1: webdriver.Chrome, driver_2: webdriver.Chrome) -> float:
    
    while True:
        try:
            tab_title_1 = driver_1.title
            tab_title_2 = driver_2.title
            price_1 = tab_title_1.split("|")[0].strip().replace(",", "")
            price_1 = float(price_1)
            price_2 = tab_title_2.split("|")[0].strip().replace(",", "")
            price_2 = float(price_2)
            return price_1, price_2
        except Exception as e:
            print(f"Error extracting price: {e}")
            driver_1.refresh()
            driver_2.refresh()
            time.sleep(4)
            continue



def main(symbol: str = "BTC") -> None:
    global price_1, price_2, delta_history, time_history, symbol_glob
    symbol_glob = symbol
    driver_1 = open_driver(headless=True)
    driver_2 = open_driver(headless=True)
    driver_1.get(fr"https://www.binance.com/en/futures/{symbol}USDT")
    driver_2.get(fr"https://future.bitruth.com/futures/USD_M/{symbol}USDT")
    time.sleep(5)  # Wait for the pages to load
    clear_console()
    start_time = time.time()
    price_1, price_2 = get_price(driver_1, driver_2)
    saved_price: float = price_1 # save price is biance price
    while True:
        try:
 
            if compare_price(saved_price, price_2):
                print("Elapsed time to equal: {:.2f} seconds".format(time.time() - start_time))
                start_time = time.time()
                saved_price: float = price_1
            delta = abs(price_1 - price_2) / price_1 * 100
            elapsed = time.time() - start_time
            time_history.append(elapsed)
            delta_history.append(delta)

            if len(time_history) > 39600:
                time_history.pop(0)
                delta_history.pop(0)
                
            if delta < 0.1:
                print(f"Binance: {price_1} | Bitruth: {price_2} | Δ {delta} 🟢")
            elif delta >= 0.1 and delta <= 0.3:
                print(f"Binance: {price_1} | Bitruth: {price_2} | Δ {delta} 🟡")
            else:
                print(f"Binance: {price_1} | Bitruth: {price_2} | Δ {delta} 🔴")
            time.sleep(1)

            price_1, price_2 = get_price(driver_1, driver_2)
        except KeyboardInterrupt:
            print("Exiting...")
            driver_1.quit()
            driver_2.quit()
            sys.exit(0)
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(1)
            continue

# Dash app for real-time charting
app = dash.Dash(__name__)

app.layout = html.Div([
    html.H2(f"Real-time Price Comparison for {symbol_glob}"),
    dcc.Graph(id="live-graph", animate=True),
    dcc.Interval(
        id="graph-update",
        interval=1000,  # update every 1s
        n_intervals=0
    )
])
@app.callback(
    dash.dependencies.Output("live-graph", "figure"),
    [dash.dependencies.Input("graph-update", "n_intervals")]
)

def update_graph(_):
    return {
        "data": [
            go.Scatter(
                x=time_history,
                y=delta_history,
                mode="lines+markers",
                name="Price Delta",
            )
        ],
        "layout": go.Layout(
            title=f"Real-time Price Delta for {symbol_glob}",
            xaxis=dict(title="Time (s)", range=[min(time_history or [0]), max(time_history or [60])]),
            yaxis=dict(title="Price Delta (%)"),
            uirevision="constant"
            )
    }

if __name__ == "__main__":
    t = threading.Thread(target=main, daemon=True, args=("BTC",))
    t.start()
    app.run(debug=True, port=8050, use_reloader=False) 