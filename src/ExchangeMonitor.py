import csv
import os
import time
from threading import Lock
from src.settings import EXCHANGES
from src.utils import open_driver

class ExchangeMonitor:
    def __init__(self, exchange_name_1: str, exchange_name_2: str, symbol: str):
        # Shared state for the price
        print("Initiate ExchangeMonitor")
        self.exchange_name_1 = exchange_name_1
        self.exchange_name_2 = exchange_name_2
        self.template_url_1 = EXCHANGES[exchange_name_1]["template_url"]
        self.template_url_2 = EXCHANGES[exchange_name_2]["template_url"]
        self.running = True
        self.lock = Lock()
        self.price_1: float = 0.0
        self.price_2: float = 0.0
        self.delta_history: list = []
        self.time_history: list = []
        self.symbol: str = symbol
        self.start_time = time.time()
        self.driver_1 = open_driver(headless=False)
        self.driver_2 = open_driver(headless=False)
        self.filename: str = f"{self.symbol}_{self.exchange_name_1}_{self.exchange_name_2}.csv"

    def get_names(self):
        exc_1 = EXCHANGES[self.exchange_name_1]["name"]
        exc_2 = EXCHANGES[self.exchange_name_2]["name"]
        symbol = self.symbol
        return f"{symbol} : {exc_1} vs {exc_2}"
    
    def get_exchange_info(self, exchange_name: str) -> dict:
        return EXCHANGES.get(exchange_name, {})

    def cleanup(self) -> None:
        self.running = False
        try:
            if self.driver_1:
                self.driver_1.quit()
            if self.driver_2:
                self.driver_2.quit()
        except Exception as e:
            print("Error in cleaning up: ", e)
    
    def replace_driver(self, exchange_name: str) -> None:
        """
        Replaces the driver for the specified exchange.
        """
        if self.exchange_name_1 == exchange_name:
            self.driver_1.quit()
            time.sleep(5)
            self.driver_1 = open_driver(headless=True)
        elif self.exchange_name_2 == exchange_name:
            self.driver_2.quit()
            time.sleep(5)
            self.driver_2 = open_driver(headless=False)
        else:
            print(f"Exchange {exchange_name} not recognized.")
    
    def save_to_csv(self, row: dict) -> None:
        keys = ["time", "price_1", "price_2", "delta"]
        with Lock():
            with open(self.filename, mode='a', newline='', encoding='utf-8') as out_put_file:
                file_exists = os.path.isfile(
                    self.filename) and os.path.getsize(self.filename) > 0
                writer = csv.DictWriter(out_put_file, fieldnames=keys)
                if not file_exists:
                    writer.writeheader()
                writer.writerow(row)