from tracemalloc import start
from Booking.booking import Booking
import time

cities=['Dubai','London','Istanbul','New York','Barcelona','Berlin','Rome','Madrid','Venice','Paris']
start_time = time.time()
try:

    with Booking() as bot:
        bot.land_first_page()
        bot.close_popups()
        bot.choose_currency('USD')
        bot.close_popups()
        bot.select_a_place('Cairo')
        bot.dates('2025-08-10', '2025-08-11')
        bot.occupancy(adults=2)
        bot.search()

        for city in cities:
            bot.close_popups()
            bot.select_a_place(city)
            bot.search()
            bot.close_popups()
            time.sleep(2)
            bot.load_all_hotels()
            bot.close_popups()
            bot.scrape_hotels(city=city)
            print(f"Scraped: {city}")
            time.sleep(5)

except Exception as e:
    print(f"error occurred: {e}")
end_time = time.time()
print(f"total time taken: {end_time - start_time} seconds")
