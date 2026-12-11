# Automated Amazon Price Monitor 🛒📉

A resilient Python automation pipeline built with **Selenium**, **Regex**, **yagmail**, and **Twilio** that monitors any valid Amazon product URL in real time and dispatches automated **Email** and **SMS** alerts whenever a price change is detected.

---

## ✨ Key Features

- **Dynamic Amazon URL Validation:** Uses compiled regular expressions (`re`) to validate user-supplied Amazon product links (`/dp/` and `/gp/product/` formats) before launching a browser session.
- **Per-Product State Persistence:** Automatically creates a `products_current_price/` directory and stores each tracked item's baseline price in its own `<product_name>.txt` file, allowing multiple products to be monitored without state collisions.
- **Flexible Multi-Channel Alerting:** Parses an email address, an international phone number (`+...`), or both from a single prompt—dispatching Email-only, SMS-only, or dual alerts with graceful partial-failure handling.
- **Resilient Scraping & Logging:** Anchors XPath selectors to Amazon's primary price container (`corePriceDisplay_desktop_feature_div`), handles temporary DOM load delays (`NoSuchElementException`) with automatic retries, and logs every check and notification event.
- **Credential Hygiene:** Loads all Gmail SMTP and Twilio API credentials securely from environment variables (`.env`).

---

## 🛠️ Tech Stack

- **Language:** Python 3.x
- **Browser Automation:** Selenium WebDriver (`webdriver.Chrome`)
- **Input & URL Parsing:** Python `re` (Regular Expressions), `pathlib`
- **Notifications:** `yagmail` (Gmail SMTP) & `twilio` (SMS REST API)
- **Configuration & Logging:** `python-dotenv`, `logging`

---

## 🚀 Setup & Usage

### 1. Clone the Repository
```bash
git clone https://github.com/itsloni/ecommerce-price-monitor
cd ecommerce-price-monitor
```

### 2. Install Dependencies
```bash
pip install selenium yagmail twilio python-dotenv
```

### 3. Configure Environment Variables
Create a `.env` file in the root directory and add your credentials:
```env
gmail_email=your_email@gmail.com
gmail_password=your_gmail_app_password
Twilio_Account_SID=your_twilio_account_sid
Twilio_Auth_Token=your_twilio_auth_token
Twilio_From_phone_num=+1234567890
```

### 4. Run the Monitor
```bash
python main.py
```
Follow the terminal prompts to enter:
1. **Product name** (used to name the state tracking file)
2. **Amazon product URL**
3. **Recipient email, phone number (`+...`), or both**

---

## 🔒 Security & Operational Notes

- `.env` and `products_current_price/` are excluded via `.gitignore` so API secrets and local runtime state files are never committed to version control.
- Built for educational and personal price-monitoring workflows; adjust refresh intervals responsibly to respect target site rate limits.
