from typing import Dict
from threading import Lock

from src.ExchangeMonitor import ExchangeMonitor


class MultiExchangeMonitor:
    def __init__(self):
        print("Initiate MultiExchangeMonitor.")
        self.monitors: Dict[str, ExchangeMonitor] = {}
        self.active_exchanges = []
        self.main_lock = Lock()

    def add_monitor(self, exchange_name_1: str, exchange_name_2: str, symbol: str) -> None:
        """
        Adds a new exchange monitor for the given exchanges and symbol.
        """
        new_exchange_pair = f"{symbol}_{exchange_name_1}_{exchange_name_2}"
        print(f"Adding monitor for: {new_exchange_pair}")
        if new_exchange_pair not in self.monitors:
            with self.main_lock:
                monitor = ExchangeMonitor(exchange_name_1, exchange_name_2, symbol)
                self.monitors[new_exchange_pair] = monitor
                self.active_exchanges.append(new_exchange_pair)
                print(f"Successfully added monitor for: {new_exchange_pair}")
        else:
            print(f"Monitor already exists for: {new_exchange_pair}")
    
    def remove_monitor(self, exchange_pair_key: str) -> None:
        with self.main_lock:
            if exchange_pair_key in self.monitors:
                self.monitors[exchange_pair_key].cleanup()
                del self.monitors[exchange_pair_key]
                if exchange_pair_key in self.active_exchanges:
                    self.active_exchanges.remove(exchange_pair_key)

    def get_all_datas(self) -> Dict[str, Dict]:
        data = {}
        with self.main_lock:
            for key, monitor in self.monitors.items():
                data[key] = {
                    "exchange_1": monitor.get_exchange_info(monitor.exchange_name_1),
                    "exchange_2": monitor.get_exchange_info(monitor.exchange_name_2),
                    "symbol": monitor.symbol,
                    "price_1": monitor.price_1,
                    "price_2": monitor.price_2,
                    "delta_history": monitor.delta_history.copy(),
                    "time_history": monitor.time_history.copy(),
                    "start_time": monitor.start_time,
                    "monitor_name": monitor.get_names(),
                    "pair_name": monitor.get_names()
                }
        return data