
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import sys
import os
from webdriver_manager.chrome import ChromeDriverManager

from typing import Optional



def open_driver(headless: bool = False) -> Optional[webdriver.Chrome]:
    """
    Docstring:
    
    """
    options = Options()
    # options.add_extension("plugins/Hola-VPN-The-Website-Unblocker.crx")
    # options.add_extension("../Block-image.crx")
    try:
        service = Service(ChromeDriverManager().install())
        #### if using capture program, use these options ####
        if headless:
            options.add_argument("--headless")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")

        options.add_argument('--blink-settings=imagesEnabled=false')
        options.add_argument("--log-level=3")  # 0=ALL, 1=INFO, 2=WARNING, 3=ERROR
        # if sys.platform.startswith('win'):
        #     service = Service("chromedriver", log_path="NUL")
        # else:
        #     service = Service("chromedriver", log_path="/dev/null")
        # options.add_experimental_option("excludeSwitches", ["enable-logging"])
        # options.add_argument("--window-size=1920,1080")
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