import pandas as pd
import numpy as np
from bs4 import BeautifulSoup
import selenium.webdriver as webdriver
from selenium.webdriver import Chrome
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.common.action_chains import ActionChains        
from selenium.common.exceptions import NoSuchElementException, TimeoutException 
from selenium.webdriver.chrome.options import Options
import time
import xlsxwriter   
urls=['https://www.tradingview.com/markets/stocks-usa/market-movers-large-cap/',
      'https://www.tradingview.com/markets/stocks-usa/market-movers-active/',
      'https://www.tradingview.com/markets/stocks-usa/market-movers-gainers/',
    'https://www.tradingview.com/markets/stocks-usa/market-movers-best-performing/',
      ]
categories=['Overview','Performance','Valuation', 'Dividends', 'Profitability',  'Income Statement', 'Balance Sheet', 'Cash Flow','Technicals']

browser=Chrome()
browser.maximize_window() 
for url in urls:
    browser.get(url)
    browser.implicitly_wait(10)  # wait for elements to load
    file_base_name= url.split('/')[-2]

    print('Scraping data from: ', file_base_name,'...')
    xlwrite=pd.ExcelWriter(f'{file_base_name}.xlsx', engine='xlsxwriter')

    for category in categories:
        print('Processing report:', category, '....')
        
        try:

            xpath = f"//span[contains(text(), '{category}')]"
            element_tab = browser.find_element(By.XPATH, xpath)
        

            try:
                element_tab.click()  
            except Exception as e:
                print("Element can't be clicked!", e)
                continue  
                
            time.sleep(4)  

            
            table = pd.read_html(browser.page_source)[1]
            table.replace('-', np.nan,inplace=True)
            table.to_excel(xlwrite, sheet_name=category, index=False)

        except (NoSuchElementException, TimeoutException) as e:
            print(f"Error occurred while processing {category}: {e}")
            continue
        
    xlwrite.close()


browser.quit()