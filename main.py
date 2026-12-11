import os
import time
import re
import logging
import yagmail
from pathlib import Path
from twilio.rest import Client
from dotenv import load_dotenv
from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "products_current_price.txt"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)


def get_driver(match_cleaned_url):
    options = webdriver.ChromeOptions()
    options.add_argument("disable-infobars")
    options.add_argument("start-maximized")
    options.add_argument("disable-dev-shm-usage")
    options.add_argument("no-sandbox")
    options.add_argument("user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_argument("disable-blink-features=AutomationControlled")

    driver = webdriver.Chrome(options=options)
    driver.get(match_cleaned_url)

    return driver

def send_email(element_currency, receivers_email, full_float_price, current_price):
    sender = os.getenv("gmail_email")
    password = os.getenv("gmail_password")
    subject = "The price on amazon for your product has changed!"
    content = f"""Hello How are you? The price changed from {element_currency}{current_price} to {element_currency}{full_float_price}.
    Take care! 
    """
    yag = yagmail.SMTP(user=sender, password=password)
    email = yag.send(to=receivers_email, subject=subject, contents=content)
    return email


def send_sms(receivers_phone_num):
    api_token = os.getenv("Twilio_Auth_Token")
    auth_sid = os.getenv("Twilio_Account_SID")

    client = Client(auth_sid, api_token)
    message = client.messages.create(
        to= receivers_phone_num,
        from_= os.getenv("Twilio_From_phone_num"),
        body="sms_internal_alerts"
    )
    return message

def clean_price(element1, element2):
    clean_price1 = (element1.replace(",", "").strip())
    clean_superscript_price = (element2.strip())
    full_float_price = float(clean_price1 + "." + clean_superscript_price)
    return full_float_price

def writing_current_price(full_float_price, product_name):
    with open(OUTPUT_DIR / f"{product_name}.txt", "w") as file:
        file.write(str(full_float_price))
        return OUTPUT_DIR / f"{product_name}.txt"

def reading_current_price(written_price):
    with open(written_price, "r") as file:
       return file.read()

def regexing_url_input(product_url):
    pattern = re.compile(r"^https://(?:www\.)?amazon\.[a-z]{2,6}.*?(?:/dp/|/gp/product/)[A-Z0-9].*", re.IGNORECASE)
    match_cleaned_url = pattern.search(product_url)
    return match_cleaned_url


def regexing_input(receivers_input):
    pattern = re.compile(r"(?:[^ ]+@[^ ]+\.[a-z]+|(?:\+)?[0-9-]{7,15})")
    matches = pattern.findall(receivers_input)
    return matches

def main():
    logging.info("Establishing price monitoring......")
    receivers_email = None
    receivers_phone_num = None
    time.sleep(2)
    product_name = input("Please input the products name")
    product_url = input("Please input the Amazon URL link for the product you want to monitor: ")
    receivers_input = input("""Pls drop the email of receivers or their phone number(NOTE:start with a '+') or 
both in the order of email followed by phone number: """).strip()

    matches = regexing_input(receivers_input)
    if len(matches) == 2:
        receivers_email = matches[0]
        receivers_phone_num = matches[1]
        logging.info(
            f"Receivers email:({receivers_email}) and phone number:({receivers_phone_num}) has been logged and will each receive notification when price changes.")
    elif len(matches) == 1:
        if "@" in matches[0]:
            receivers_email = matches[0]
            logging.info(f"receivers email:({receivers_email}) has been logged in as the only means of notification.")
        else:
            receivers_phone_num = matches[0]
            logging.info(f"Receivers phone number:({receivers_phone_num}) has been logged in as the only means of notification.")
    elif len(matches) > 2 or len(matches) < 1:
        return f"Error, Please put at least a phone number or an email e.g abcd@gmail.com or +2349389878234"

    match_cleaned_url = regexing_url_input(product_url)
    driver = get_driver(match_cleaned_url)

    while True:
        time.sleep(2)
        try:
            element_currency = driver.find_element(by="xpath", value="//div[@id='corePriceDisplay_desktop_feature_div']//span[@class='a-price-symbol']")
            element1 = driver.find_element(by="xpath", value="//div[@id='corePriceDisplay_desktop_feature_div']//span[@class='a-price-whole']")
            element2 = driver.find_element(by="xpath", value="//div[@id='corePriceDisplay_desktop_feature_div']//span[@class='a-price-fraction']")
        except NoSuchElementException:
            logging.warning("Encountered an error but will retry")
            time.sleep(10)
            driver.refresh()
            continue

        if not OUTPUT_DIR.exists():
            OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
            full_float_price = clean_price(element1.text, element2.text)
            written_price = writing_current_price(full_float_price, product_name)
            reading_current_price(written_price)
            time.sleep(2)
        else:
            full_float_price = clean_price(element1.text, element2.text)
            current_price = reading_current_price(OUTPUT_DIR / f"{product_name}.txt")
            if current_price != str(full_float_price):
                updated_current_price = writing_current_price(full_float_price,product_name)
                reading_current_price(updated_current_price)
                if receivers_email and receivers_phone_num:
                    send_email(element_currency.text, receivers_email, full_float_price, current_price)
                    send_sms(receivers_phone_num)
                    logging.info(f"Update notifications have been sent to receivers email:({receivers_email}) and phone number:({receivers_phone_num}) respectively.")

                elif receivers_email or receivers_phone_num:
                    if receivers_email:
                        send_email(element_currency.text, receivers_email, full_float_price, current_price)
                        logging.info(f"Update notification have been sent to receivers email:({receivers_email}).")
                    elif receivers_phone_num:
                        send_sms(receivers_phone_num)
                        logging.info(f"Update notifications have been sent to phone number:({receivers_phone_num}).")

            else:
                logging.info(f"The Price for {product_name} product has not changed: ({element_currency.text}{full_float_price}).")

            time.sleep(60)
            driver.refresh()



if __name__ == "__main__":
    main()
