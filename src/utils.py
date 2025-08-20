
import os
from selenium import webdriver

from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

import sys

from typing import Optional
from webdriver_manager.chrome import ChromeDriverManager

from src.settings import EXCHANGES


def open_driver(headless: bool = False) -> Optional[webdriver.Chrome]:
    """
    Docstring:
    
    """
    options = Options()

    try:
        if sys.platform.startswith('win'):
            service = Service(ChromeDriverManager().install(), log_path="NUL")
        else:
            service = Service(ChromeDriverManager().install(), log_path="/dev/null")
        #### if using capture program, use these options ####
        if headless:
            options.add_argument("--headless")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")

        options.add_argument('--blink-settings=imagesEnabled=false')
        options.add_argument("--log-level=3")  # 0=ALL, 1=INFO, 2=WARNING, 3=ERROR

        driver = webdriver.Chrome(service=service, options=options)
        #####################################################
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        # driver.maximize_window()
    
    except Exception as e:
        print("Error: Unable to open the driver. Please check your setup.")
        print(e)
        return None
    return driver

def clear_console():
    if sys.platform.startswith('win'):
        os.system('cls')
    else:
        os.system('clear')

