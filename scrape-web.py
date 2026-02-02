import requests
from bs4 import BeautifulSoup
import pandas as pd
import matplotlib.pyplot as plt
import re

# ---------------------------------------------
# STEP 1: SCRAPE PRODUCT DATA WITH PAGINATION
# ---------------------------------------------

base_url = "https://books.toscrape.com/catalogue/"
page_url = "page-1.html"

product_list = []

while True:
    print(f"Scraping: {page_url}")
    response = requests.get(base_url + page_url)
    soup = BeautifulSoup(response.text, "html.parser")

    products = soup.select("article.product_pod")

    for p in products:
        title = p.h3.a["title"] 

        # Clean price (fix for characters like Â£)
        price_raw = p.select_one(".price_color").text
        clean_price = re.sub(r"[^\d\.]", "", price_raw)
        price = float(clean_price)

        rating = p.select_one(".star-rating")["class"][1]

        product_list.append({
            "Title": title,
            "Price": price,
            "Rating": rating
        })

    # Check if a "next" button exists
    next_button = soup.select_one(".next > a")
    if next_button:
        page_url = next_button["href"]     # move to next page
    else:
        break                              # no next page → exit loop

# Convert to DataFrame
df = pd.DataFrame(product_list)

print("\nTotal Products Scraped:", len(df))
print(df.head())


# ---------------------------------------------
# STEP 2: BASIC PROCESSING
# ---------------------------------------------

rating_map = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5
}

df["Rating_Score"] = df["Rating"].map(rating_map)

# Create dummy sales column (optional)
df["Sales"] = df["Rating_Score"] * 20


# ---------------------------------------------
# STEP 3: VISUALIZATION
# ---------------------------------------------

# Avg price by rating
avg_price = df.groupby("Rating_Score")["Price"].mean()

plt.figure(figsize=(8, 5))
plt.plot(avg_price.index, avg_price.values, marker='o')
plt.title("Average Product Price by Rating")
plt.xlabel("Rating Score")
plt.ylabel("Average Price")
plt.grid(True)
plt.show()

# Total sales by rating
total_sales = df.groupby("Rating_Score")["Sales"].sum()

plt.figure(figsize=(8, 5))
plt.bar(total_sales.index, total_sales.values)
plt.title("Total Sales by Rating Score")
plt.xlabel("Rating Score")
plt.ylabel("Total Sales")
plt.show()


# ---------------------------------------------
# STEP 4: EXPORT TO EXCEL
# ---------------------------------------------

output_file = "processed_product_data.xlsx"
df.to_excel(output_file, index=False)

print(f"\nData exported successfully to: {output_file}")
