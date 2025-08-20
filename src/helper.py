from src.ExchangeMonitor import ExchangeMonitor
from typing import Tuple
import time


def compare_prices(price_1: float, price_2: float, threshold: float = 0.1) -> bool:
    """
    Resets the price to a default value if it is zero.
    """
    if price_1 == 0.0 or price_2 == 0.0:
        return False
    # Calculate the percentage difference between price_2 with price_1
    delta = calculate_delta(price_1, price_2)
    return delta <= threshold

def extract_price_from_title(title: str) -> float:
    try:
        price = title.split("|")[0].strip().replace(",", "").replace("$", "")
        return float(price)
    except Exception as e:
        print(f"Error extracting price from title {title}: {e}")
        raise


#TODO: Make this async function to wait for both prices
def get_price(monitor: ExchangeMonitor) -> Tuple[float, float]:
    max_attempts = 10
    attempt = 0
    
    while attempt < max_attempts:
        try:
            tab_title_1 = monitor.driver_1.title
            price_1 = extract_price_from_title(tab_title_1)
        except Exception as e:
            attempt += 1
            time.sleep(5)
            print(f"Error extracting price from driver 1 (attempt {attempt}): {e}")
            if attempt < max_attempts:
                monitor.driver_1.refresh()
                continue
            else:
                print("Max attempts reached for driver 1, returning current prices")
                break
                
        try:
            tab_title_2 = monitor.driver_2.title
            price_2 = extract_price_from_title(tab_title_2)
        except Exception as e:
            attempt += 1
            print(f"Error extracting price from driver 2 (attempt {attempt}): {e}")
            if attempt < max_attempts:
                monitor.driver_2.refresh()
                time.sleep(5)
                continue
            else:
                print("Max attempts reached for driver 2, returning current prices")
                break
        
        # Return the prices if both were successfully extracted
        if price_1 > 0 and price_2 > 0:
            return price_1, price_2
        
        # If prices are not valid, wait and retry
        attempt += 1
        if attempt < max_attempts:
            time.sleep(5)
    
    # Return current prices if max attempts reached
    return monitor.price_1, monitor.price_2

def calculate_delta(price_1: float, price_2: float) -> float:
    if price_1 == 0:
        return 0.0
    return abs(price_1 - price_2) / price_1 * 100

def format_price_output(monitor: ExchangeMonitor, price_1: float, price_2: float, delta: float):
    if delta < 0.1:
        emoji = "🟢"
    elif 0.1 <= delta <= 0.3:
        emoji = "🟡"
    else:
        emoji = "🔴"
    exchange_1_info = monitor.get_exchange_info(monitor.exchange_name_1)
    exchange_2_info = monitor.get_exchange_info(monitor.exchange_name_2)
    name_1 = exchange_1_info.get('name', monitor.exchange_name_1)
    name_2 = exchange_2_info.get('name', monitor.exchange_name_2)
    return f"{monitor.symbol} | {name_1}: {price_1} | {name_2}: {price_2} | Δ: {delta:.2f}% {emoji}"

def update_history(monitor: ExchangeMonitor, delta: float):
    current_time = time.time() - monitor.start_time
    with monitor.lock:
        monitor.delta_history.append(delta)
        monitor.time_history.append(current_time)
        # Limit to 720 entries (1 hour of data at 5-second intervals)
        if len(monitor.delta_history) > 720:
            monitor.delta_history.pop(0)
            monitor.time_history.pop(0)