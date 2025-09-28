import requests
from bs4 import BeautifulSoup
import pandas as pd
import datetime
import time
import os
import re 
import matplotlib.pyplot as plt # <-- Re-added for plotting

# --- Configuration ---
# Define the product and the site URL you want to track
# NOTE: Updated URL to the BOGG-BAG product you provided.
PRODUCT_URL = 'https://www.amazon.com/BOGG-BAG-Boysenberry-Lightweight-Washable/dp/B0F15NHTM4/ref=Sept_thelist_fashm_grid?pf_rd_p=0135cd20-fdf0-4901-b0b3-f853c8078870&pf_rd_r=PG3APJGGDZH6T503HRHA&sr=1-1-23ae6021-42dc-4518-8857-22571f28a85a' 
CSV_FILE = 'price_history.csv'
PLOT_FILE = 'price_history.png' # <-- Added file path for the chart
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'

def get_product_price(url):
    """
    Fetches the HTML content of the product URL and extracts the price using
    a robust selector and regular expression against the main price container.
    """
    print(f"-> Fetching data from: {url}")
    
    headers = {
        'User-Agent': USER_AGENT,
        'Accept-Language': 'en-US,en;q=0.9',
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status() # Raise exception for bad status codes (4xx or 5xx)
        
        soup = BeautifulSoup(response.text, 'lxml')
        
        # --- CRITICAL: Targeted Price Extraction for Amazon using Container and Regex ---
        price_container = soup.find('div', id='corePriceDisplay_desktop_feature_div')

        if price_container:
            price_text_raw = price_container.text
            price_match = re.search(r'(\d[\d,]*\.\d{2})', price_text_raw)
            
            if price_match:
                price_text_cleaned = price_match.group(1).replace(',', '')
                price = float(price_text_cleaned)
            
                title_tag = soup.find('span', id='productTitle')
                product_title = title_tag.text.strip() if title_tag else "Unknown Product"
                
                print(f"-> Successfully extracted price: ${price} for {product_title[:30]}...")
                return product_title, price
            else:
                print(f"ERROR: Could not find a valid price pattern (XXX.XX) in the container.")
                print(f"DEBUG: Raw container text was: {price_text_raw.strip().replace('\n', ' ')}")
                return None, None
        else:
            print("ERROR: Main price container selector failed. Check the website's HTML structure.")
            print("HINT: Try inspecting the page manually to find the main price block's ID.")
            return None, None
            
    except requests.exceptions.RequestException as e:
        print(f"ERROR: Failed to fetch URL {url}. Exception: {e}")
        return None, None
    except ValueError as e:
        # Catches conversion errors if the regex matched something unexpected
        print(f"ERROR: Could not convert cleaned price text to float. Exception: {e}")
        return None, None

def save_to_csv(title, price):
    """Saves the scraped price and timestamp to a CSV file."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    new_data = pd.DataFrame([{
        'timestamp': timestamp,
        'title': title,
        'price': price,
        'url': PRODUCT_URL
    }])

    if os.path.exists(CSV_FILE):
        new_data.to_csv(CSV_FILE, mode='a', header=False, index=False)
        print(f"-> Appended data to {CSV_FILE}.")
    else:
        new_data.to_csv(CSV_FILE, mode='w', header=True, index=False)
        print(f"-> Created new data file: {CSV_FILE}.")

def visualize_history():
    """Reads the CSV file, creates a time series plot, and saves it as an image."""
    if not os.path.exists(CSV_FILE):
        print(f"WARNING: Cannot visualize. {CSV_FILE} does not exist yet.")
        return

    try:
        # Load the data from the CSV file
        df = pd.read_csv(CSV_FILE)
        
        # Convert the timestamp column to datetime objects
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Determine the product title for the plot title (using the last entry)
        product_title = df['title'].iloc[-1].split(' - ')[0] if not df.empty else "Price History"
        
        # Create the plot
        plt.figure(figsize=(10, 6))
        plt.plot(df['timestamp'], df['price'], marker='o', linestyle='-', color='#1e90ff') # dodger blue
        
        # Add labels and title
        plt.title(f'Price Tracking for: {product_title}', fontsize=14, pad=20)
        plt.xlabel('Date and Time', fontsize=12)
        plt.ylabel('Price ($)', fontsize=12)
        plt.grid(True, linestyle='--', alpha=0.7)
        
        # Format the x-axis to display dates clearly
        plt.xticks(rotation=45, ha='right')
        
        # Display the current price as a final label (optional)
        current_price = df['price'].iloc[-1]
        plt.text(df['timestamp'].iloc[-1], current_price, f' ${current_price:.2f}', ha='left', va='center', color='red', weight='bold')
        
        plt.tight_layout()
        
        # Save the plot to a PNG file
        plt.savefig(PLOT_FILE)
        print(f"-> Successfully generated price history plot: {PLOT_FILE}")
        
    except Exception as e:
        print(f"ERROR during visualization: {e}")

def main():
    """Main execution function to run the tracking process."""
    print("--- Starting Price Tracker Script ---")
    
    title, price = get_product_price(PRODUCT_URL)
    
    if price is not None:
        save_to_csv(title, price)
    
    # Run visualization after saving the data <-- THIS WAS THE MISSING STEP
    visualize_history()

if __name__ == '__main__':
    main()
