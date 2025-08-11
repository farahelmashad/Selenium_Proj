# instance methods that will be responsible for interacting with our website after we have some results to apply filtrations
from tkinter import W
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait         
from selenium.webdriver.support import expected_conditions as EC        
from selenium.common.exceptions import NoSuchElementException, TimeoutException 
from Booking.constants import BASE_URL  
from selenium.webdriver.support.ui import Select    
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver import Chrome
from selenium.webdriver import ChromeOptions
from selenium.webdriver.remote.webdriver import WebDriver 
class BookingFiltration:
    def __init__(self,driver:WebDriver):
        self.driver=driver
        
    def apply_star_rating(self, star_rating):
        star_filtration_box=self.driver.find_element(By.CSS_SELECTOR,'div[data-testid="filters-group-container"]')
        star_child_elements=star_filtration_box.find_elements(By.CSS_SELECTOR,'*')
        WebDriverWait(self.driver, 10).until(
            EC.visibility_of(star_filtration_box)
        )
        for child in star_child_elements:
            if child.text.strip() == f"{star_rating} stars":
                child.click()