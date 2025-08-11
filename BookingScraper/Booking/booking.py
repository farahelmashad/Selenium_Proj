from email.policy import default
from numpy import choose
import selenium.webdriver as webdriver
from selenium.webdriver import Chrome       
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.common.action_chains import ActionChains    
from selenium.common.exceptions import NoSuchElementException, TimeoutException
import Booking.constants as const
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from Booking.booking_filtration import BookingFiltration
import time
import numpy as np
import pandas as pd
class Booking(webdriver.Chrome): 
    def __init__(self,teardown=False):
        self.teardown = teardown
        super(Booking,self).__init__() 
        self.maximize_window() 
        self.implicitly_wait(3) 
        
    def land_first_page(self):
        self.get(const.BASE_URL)
        
    def __exit__(self, exc_type=None, exc_value=None, traceback=None):
        if self.teardown:
           self.quit()
        
    def __enter__(self):
        return self
    def choose_currency(self, currency):
        wait = WebDriverWait(self, 3)

        change_curr_element=self.find_element(By.CSS_SELECTOR, 'button[data-testid="header-currency-picker-trigger"]')
        change_curr_element.click()
        currency_option = wait.until(EC.element_to_be_clickable(
        (By.XPATH, f'//div[contains(@class, " CurrencyPicker_currency") and text()="{currency}"]'
)
    ))
        currency_option.click()
    def select_a_place(self,place):
        search_box=self.find_element(By.CSS_SELECTOR, 'input[aria-label="Where are you going?"]')
        
        search_box.send_keys(Keys.CONTROL + "a")
        search_box.send_keys(Keys.DELETE)
        time.sleep(0.3)

        search_box.send_keys(place)
        time.sleep(1)  

        first_option=WebDriverWait(self, 10).until(
        EC.text_to_be_present_in_element(
            (By.CSS_SELECTOR, 'li[id="autocomplete-result-0"]'),
            place
        )
    )
        first_option=self.find_element(By.CSS_SELECTOR, 'li[id="autocomplete-result-0"]')
        first_option.click()
        
        
    def dates(self, check_in, check_out):
        check_in_element=self.find_element(By.CSS_SELECTOR,f'span[data-date="{check_in}"]')
        check_in_element.click()
        check_out_element=self.find_element(By.CSS_SELECTOR,f'span[data-date="{check_out}"]')
        check_out_element.click()
    def occupancy(self, adults=1,children=0,rooms=1,pets=False):
        occupancy_button=self.find_element(By.CSS_SELECTOR, 'button[data-testid="occupancy-config"]')
        occupancy_button.click()
        decrease_adults_button=self.find_element(By.CSS_SELECTOR, 'button.de576f5064.b46cd7aad7.e26a59bb37.c295306d66.c7a901b0e7.aaf9b6e287.c857f39cb2')
        increase_adults_button=self.find_element(By.CSS_SELECTOR, 'button.de576f5064.b46cd7aad7.e26a59bb37.c295306d66.c7a901b0e7.aaf9b6e287.dc8366caa6')
        while True:
            number_of_adults=int(self.find_element(By.XPATH, '//span[@class="e32aa465fd"]').text)
            if number_of_adults<adults:
                increase_adults_button.click()
            elif number_of_adults>adults:
                decrease_adults_button.click()
            else:
                break
        done_button=self.find_element(By.CSS_SELECTOR,'button.de576f5064.b46cd7aad7.d0a01e3d83.c7a901b0e7.e4f9ca4b0c.bbf83acb81.d1babacfe0.a9d40b8d51')
        done_button.click()
        
        
    def search(self):
            search_button=self.find_element(By.CSS_SELECTOR, 'button.de576f5064.b46cd7aad7.ced67027e5.dda427e6b5.e4f9ca4b0c.ca8e0b9533.cfd71fb584.a9d40b8d51')
            search_button.click()

    def scrape_hotels(self, city=None):
     data = {
        'City': [],
        'Hotel Name': [],
        'Address': [],
        'Stars (/5)': [],
        'Rating (/10)': [],
        'Number of Reviews': [],
        'Review Summary':[],
        'Price per night': [],
        'Taxes and Fees':[],
        'Distance from downtown': [],
        
    }

     hotel_cards = self.find_elements(By.CSS_SELECTOR, 'div[data-testid="property-card-container"]')
     print(f"[INFO] Found {len(hotel_cards)} hotel cards on the page for city: {city}")
     self.implicitly_wait(0)
 
     for i, hotel in enumerate(hotel_cards):
        print(f"\n[INFO] Processing hotel {i+1}/{len(hotel_cards)}")
        # Hotel Name
        try:
            hotel_name = hotel.find_element(By.CSS_SELECTOR, 'div[data-testid="title"]').text.strip()
            if not hotel_name:
                hotel_name = np.nan
            print(f"[OK] Hotel Name: {hotel_name}")
        except NoSuchElementException :
            hotel_name = np.nan
            print(f"[ERROR] Failed to get Hotel Name:")
        data['Hotel Name'].append(hotel_name)

        # Address
        try:
            address = hotel.find_element(By.CSS_SELECTOR, 'span[data-testid="address"]').text.strip()
            if not address:
                address = np.nan
            print(f"[OK] Address: {address}")
        except NoSuchElementException :
            address = np.nan
            print(f"[ERROR] Failed to get Address:")
        data['Address'].append(address)
        data['City'].append(city)
        # Stars (/5)
        rating_containers = hotel.find_elements(By.CSS_SELECTOR, 'div[data-testid="rating-stars"]')
        if rating_containers:
            stars = len(rating_containers[0].find_elements(By.XPATH, './div'))
            print(f"[OK] Stars: {stars}")
        else:
            stars = np.nan
            print(f"[ERROR] Failed to get Stars (/5):")
            
            
        data['Stars (/5)'].append(stars)
        # Rating (/10)
        rating_parent = hotel.find_elements(By.CSS_SELECTOR, 'div[data-testid="review-score"]')

        if rating_parent:
            try:
                rating = rating_parent[0].find_element(By.XPATH, './div[2]').text.strip()
                if not rating:
                    rating = np.nan
                print(f"[OK] Rating (/10): {rating}")
            except NoSuchElementException:
                rating = np.nan
                print(f"[ERROR] Found review container but not inner rating div")
        else:
            rating = np.nan
            print(f"[ERROR] Failed to get Rating (/10): No review container found")

        data['Rating (/10)'].append(rating)
        try:
            number_of_reviews = hotel.find_element(
                By.CSS_SELECTOR, 'div.fff1944c52.fb14de7f14.eaa8455879'
            ).text.strip()
            if not number_of_reviews:
                number_of_reviews = np.nan
            print(f"[OK] Reviews: {number_of_reviews}")
        except NoSuchElementException :
            number_of_reviews = np.nan
            print(f"[ERROR] Failed to get Number of Reviews: ")
        data['Number of Reviews'].append(number_of_reviews)

        # Price per night
        try:
            price_per_night = hotel.find_element(
                By.CSS_SELECTOR, 'span[data-testid="price-and-discounted-price"]'
            ).text.strip()
            if not price_per_night:
                price_per_night = np.nan
            print(f"[OK] Price: {price_per_night}")
        except NoSuchElementException :
            price_per_night = np.nan
            print(f"[ERROR] Failed to get Price:")
        data['Price per night'].append(price_per_night)

        # Distance
        try:
            distance = hotel.find_element(By.CSS_SELECTOR, 'span[data-testid="distance"]').text.strip()
            if not distance:
                distance = np.nan
            print(f"[OK] Distance: {distance}")
        except NoSuchElementException:
            distance = np.nan
            print(f"[ERROR] Failed to get Distance from downtown: ")
        data['Distance from downtown'].append(distance)
        
        try:
            taxes_and_fees = hotel.find_element(By.CSS_SELECTOR, 'div[data-testid="taxes-and-charges"]').text.strip()
            if not taxes_and_fees:
                taxes_and_fees = np.nan
            print(f"[OK] Taxes and Fees: {taxes_and_fees}")
        except NoSuchElementException:
            taxes_and_fees = np.nan
            print(f"[ERROR] Failed to get Taxes and Fees: ")
        data['Taxes and Fees'].append(taxes_and_fees)
        
        try:
            review_summary = hotel.find_element(By.CSS_SELECTOR, 'div.f63b14ab7a.f546354b44.becbee2f63').text.strip()
            if not review_summary:
                review_summary = np.nan
            print(f"[OK] Review Summary: {review_summary}")
        except NoSuchElementException:
            review_summary = np.nan
            print(f"[ERROR] Failed to get Review Summary: ")
        data['Review Summary'].append(review_summary)
     self.implicitly_wait(2)  
     self.close_popups()
     self.to_csv(data, city)
     print(f"[DONE] Scraping complete for city: {city}. CSV file saved.")
    
    
    def load_all_hotels(self, max_clicks=20):
      self.close_popups()
      last_height = self.execute_script("return document.body.scrollHeight")
      print(f"Initial page height: {last_height}")
      
      for i in range(max_clicks):
        self.scroll_to_bottom_gradually()
        
        new_height = self.execute_script("return document.body.scrollHeight")
        
        if new_height == last_height:
            break  
        last_height = new_height
        
        try:
            load_more_button = WebDriverWait(self, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, 'button.de576f5064.b46cd7aad7.d0a01e3d83.dda427e6b5.bbf83acb81.a0ddd706cc'))
            )
            load_more_button.click()
            self.close_popups
            time.sleep(3)  
        except (NoSuchElementException, TimeoutException):
            break
      print("Finished loading hotels.")
      self.close_popups()
      
    def close_popups(self):

     try:
        modal_close = self.find_element(By.CSS_SELECTOR, 'button[aria-label="Dismiss sign-in info."]')
        modal_close.click()
        print("Closed a  popup.")
     except NoSuchElementException:
        pass
    
    
    def scroll_to_bottom_gradually(self, step=1500, pause=0.05):
     last_height = self.execute_script("return window.pageYOffset + window.innerHeight")
     total_height = self.execute_script("return document.body.scrollHeight")

     while last_height < total_height:
        self.execute_script(f"window.scrollBy(0, {step});")
        time.sleep(pause)
        last_height = self.execute_script("return window.pageYOffset + window.innerHeight")
        total_height = self.execute_script("return document.body.scrollHeight")

    def to_csv(self, data, city):
        df = pd.DataFrame(data)
        df['Taxes and Fees'] = df['Taxes and Fees'].str.lstrip('+')
        df.to_csv(f'{city} Hotels.csv', index=False, encoding='utf-8')
