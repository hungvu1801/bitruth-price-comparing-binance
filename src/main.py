
import time
from datetime import datetime
from src.helper import get_price, calculate_delta, format_price_output, update_history
import threading
import dash
from dash import dcc, html, dependencies
import plotly.graph_objs as go
from src.MultiExchangeMonitor import MultiExchangeMonitor
from typing import Tuple, List

# Global variable to hold the monitor instance
multi_monitor = None
# Global flag to track if initialization has been done
_initialized = False

def price_main_monitor(exchange_pair_key: str):
    print("price_main_monitor")
    monitor = multi_monitor.monitors[exchange_pair_key]
    try:
        url_1 = monitor.template_url_1.format(symbol=monitor.symbol)

        url_2 = monitor.template_url_2.format(symbol=monitor.symbol)
        
        monitor.driver_1.get(url_1)

        monitor.driver_2.get(url_2)
        time.sleep(5)

        # if monitor.exchange_name_2.lower() == "blockfin":
        #     monitor.replace_driver(monitor.exchange_name_2)
        #     monitor.driver_2.get(url_2)
        #     time.sleep(5)

        monitor.price_1, monitor.price_2 = get_price(monitor)
        while monitor.running:
            try:
                # Update prices continuously
                monitor.price_1, monitor.price_2 = get_price(monitor)
                
                delta = calculate_delta(monitor.price_1, monitor.price_2)

                print(format_price_output(monitor, monitor.price_1, monitor.price_2, delta))

                # Save to csv
                row = {
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "price_1": monitor.price_1,
                    "price_2": monitor.price_2,
                    "delta": delta
                }
                monitor.save_to_csv(row)
                update_history(monitor, delta)
                
                # Sleep to prevent excessive CPU usage
                time.sleep(1.5)
                
            except KeyboardInterrupt:
                print("Exiting price monitor...")
                break
            except Exception as e:
                print(f"Error in price monitor for {exchange_pair_key}: {e}")
                time.sleep(1)
                continue

    except Exception as e:
        print(f"Error in price_main_monitor for {exchange_pair_key}: {e}")
        return
    finally:
        monitor.running = False

# Dash app for real-time charting
app = dash.Dash(__name__)

app.layout = html.Div([
    html.H2(f"Real-time Multi-Exchange Price Comparison"),

    html.Div([
            html.H3("Active Monitoring Pairs", style={'textAlign': 'center'}),
            html.Div(id="active-pairs-display", style={
                'textAlign': 'center', 
                'fontSize': '16px',
                'padding': '15px',
                'backgroundColor': '#EBF5FB',
                'borderRadius': '10px',
                'margin': '10px'
            })
    ], style={'marginBottom': '30px'}),

    html.Div(id="price-displays", children=[], style={'marginBottom': '30px'}),
    
    # Graphs
    html.Div(id="graphs-container", children=[]),
    
    dcc.Interval(
        id="graph-update",
        interval=1000,  # Update every 1 second
        n_intervals=0
    )], 
    style={'padding': '20px', 'fontFamily': 'Arial, sans-serif'})


@app.callback(
    [dependencies.Output("price-displays", "children"),
     dependencies.Output("graphs-container", "children"),
     dependencies.Output("active-pairs-display", "children")],
    [dependencies.Input("graph-update", "n_intervals")]
)

def update_graph(_):

    datas = multi_monitor.get_all_datas()
    price_displays = []
    graphs = []

    for pair_key, data in datas.items():
        exchange_1_info = data["exchange_1"]
        exchange_2_info = data["exchange_2"]
        symbol = data["symbol"]
        current_price_1 = data["price_1"]
        current_price_2 = data["price_2"]
        delta_history = data["delta_history"]
        time_history = data["time_history"]
        monitor_name = data["monitor_name"]

        ex1_color = exchange_1_info.get('color', '#000000')
        ex2_color = exchange_2_info.get('color', '#000000')
        if current_price_1 > 0 and current_price_2 > 0:
            delta = calculate_delta(current_price_1, current_price_2)
            
            # Color based on delta
            if delta < 0.1:
                bg_color = '#D5F4E6'  # Light green
                border_color = '#27AE60'
            elif delta <= 0.3:
                bg_color = '#FCF3CF'  # Light yellow
                border_color = '#F39C12'
            else:
                bg_color = '#FADBD8'  # Light red
                border_color = '#E74C3C'
            ex1_name = exchange_1_info.get('name', 'Unknown')
            ex2_name = exchange_2_info.get('name', 'Unknown')
        else:
            delta = 0
            bg_color = '#F8F9FA'
            border_color = '#BDC3C7'
            ex1_name = exchange_1_info.get('name', 'Unknown')
            ex2_name = exchange_2_info.get('name', 'Unknown')
        price_display = html.Div(
            [
            html.H4(pair_key, style={'margin': '0 0 10px 0', 'color': '#2C3E50'}),
            html.Div([
                html.Span(f"{ex1_name}: ", style={'fontWeight': 'bold', 'color': ex1_color}),
                html.Span(f"${current_price_1:,.2f}", style={'fontSize': '18px', 'fontWeight': 'bold'}),
            ], style={'marginBottom': '5px'}),
            html.Div([
                html.Span(f"{ex2_name}: ", style={'fontWeight': 'bold', 'color': ex2_color}),
                html.Span(f"${current_price_2:,.2f}", style={'fontSize': '18px', 'fontWeight': 'bold'}),
            ], style={'marginBottom': '5px'}),
            html.Div([
                html.Span("Delta: ", style={'fontWeight': 'bold'}),
                html.Span(f"{delta:.4f}%", style={'fontSize': '16px', 'fontWeight': 'bold', 'color': border_color}),
            ])
        ], 
        style={
            'padding': '15px',
            'backgroundColor': bg_color,
            'borderRadius': '8px',
            'margin': '10px',
            'border': f'2px solid {border_color}',
            'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'
        })
        
        price_displays.append(price_display)

        figure = {
            "data": [
                go.Scatter(
                    x=time_history,
                    y=delta_history,
                    mode="lines+markers",
                    name=f"{pair_key} Delta",
                    line=dict(width=2, color=border_color),
                    marker=dict(size=4, color=border_color)
                )
            ],
            "layout": go.Layout(
                title=f"{pair_key} - Price Delta Over Time",
                xaxis=dict(
                    title="Time (seconds since start)",
                    range=[max(0, (max(time_history) - 120) if time_history else 0), 
                           max(time_history) if time_history else 120]
                ),
                yaxis=dict(title="Price Delta (%)"),
                plot_bgcolor='#FAFAFA',
                paper_bgcolor='white',
                font=dict(size=12),
                hovermode='closest',
                height=400,
                margin=dict(l=50, r=50, t=50, b=50)
            )
        }
        
        graph = dcc.Graph(
            id=f"graph-{pair_key}",
            figure=figure,
            style={'marginBottom': '30px'}
        )
        
        graphs.append(graph)

    pair_names = [data['pair_name'] for data in datas.values()]
    active_pairs_text = f"Monitoring {len(pair_names)} pair(s): {' | '.join(pair_names)}"
    
    return price_displays, graphs, active_pairs_text

def start_pair_monitoring(symbol: str, exchange_1: str, exchange_2: str):
    print("start_pair_monitoring")
    multi_monitor.add_monitor(exchange_1, exchange_2, symbol)
    pair_key = f"{symbol}_{exchange_1}_{exchange_2}"
    thread = threading.Thread(target=price_main_monitor, args=(pair_key,), daemon=True)
    thread.start()
    print(f"Started monitoring for {pair_key}")

def parse_str(input: str) -> Tuple[str, str, str]:
    parts = input.split(":")
    
    if len(parts) != 3:
        raise ValueError("Input must be in the format 'SYMBOL:EXCHANGE_1:EXCHANGE_2'")
    
    symbol, exchange_1, exchange_2 = parts
    symbol = symbol.strip().upper()
    exchange_1 = exchange_1.strip().lower()
    exchange_2 = exchange_2.strip().lower()
    return symbol, exchange_1, exchange_2

def parse_pairs(parse_input: List[str]) -> List[Tuple[str, str, str]]:
    pairs = []
    for pair in parse_input:
        symbol, exchange_1, exchange_2 = parse_str(pair)
        pairs.append((symbol, exchange_1, exchange_2))
    return pairs


def main(pairs: List[str] = None, port: int = 8050):
    print("main")
    global multi_monitor, _initialized
    
    # Only initialize if not already initialized
    if not _initialized:
        multi_monitor = MultiExchangeMonitor()
        _initialized = True
        print("Initialization completed")
    
    if not pairs:
        pairs = ["BTC:binance:bitruth", "ETH:binance:blockfin"]
    parsed_input = parse_pairs(pairs)
    # print(parsed_input)
    
    # Only start monitoring if not already monitoring these pairs
    for symbol, exchange_1, exchange_2 in parsed_input:
        pair_key = f"{symbol}_{exchange_1}_{exchange_2}"
        if pair_key not in multi_monitor.monitors:
            start_pair_monitoring(symbol, exchange_1, exchange_2)
            time.sleep(5)
        else:
            print(f"Already monitoring {pair_key}")

    try:
        # Disable auto-reloader to prevent duplicate initialization
        app.run(debug=True, port=port, use_reloader=False)
    except KeyboardInterrupt:
        print("Shutting down the server... Key board interrupting ..")
        for pair_key in list(multi_monitor.monitors.keys()):
            multi_monitor.remove_monitor(pair_key)
    except Exception as e:
        print(f"Error running the server: {e}")
        for pair_key in list(multi_monitor.monitors.keys()):
            multi_monitor.remove_monitor(pair_key)

