import json
import random
from datetime import datetime, timedelta

PRODUCTS = [
    {
        "product_id": "P101",
        "product_name": "UltraNoise Wireless Headphones",
        "category": "Electronics",
        "price": 149.99,
        "sample_reviews": [
            "The noise cancellation is amazing during long flights, but the headband feels a bit tight.",
            "Battery life easily lasts 30 hours. Excellent bass response for music lovers.",
            "Microphone quality is average for business calls, though audio output is crisp."
        ]
    },
    {
        "product_id": "P102",
        "product_name": "ErgoFit Mechanical Keyboard",
        "category": "Electronics",
        "price": 99.50,
        "sample_reviews": [
            "Tactile switches feel super responsive for programming and daily typing.",
            "RGB backlighting looks clean, but software customization is slightly buggy.",
            "Extremely durable aluminum frame. Best mechanical keyboard in this price range."
        ]
    },
    {
        "product_id": "P103",
        "product_name": "EcoBrew Smart Coffee Maker",
        "category": "Home Appliances",
        "price": 120.00,
        "sample_reviews": [
            "Scheduling brews from the smartphone app works seamlessly every morning.",
            "Coffee temperature is perfect, but cleaning the filter unit takes extra effort.",
            "Sleek stainless steel design. Highly recommend for daily espresso drinking."
        ]
    },
    {
        "product_id": "P104",
        "product_name": "FlexiStride Running Shoes",
        "category": "Apparel",
        "price": 85.00,
        "sample_reviews": [
            "Lightweight and breathable fabric. Great cushioning for half-marathon training.",
            "Size runs slightly small, so order half a size up for a comfortable fit.",
            "Sole grip works well on wet roads. Very happy with the overall comfort."
        ]
    }
]

REGIONS = ["North America", "Europe", "Asia-Pacific", "Latin America"]

def generate_mock_sales(num_records=100):
    sales_data = []
    start_date = datetime(2026, 1, 1)

    for i in range(1, num_records + 1):
        product = random.choice(PRODUCTS)
        quantity = random.randint(1, 5)
        total_amount = round(product["price"] * quantity, 2)
        random_days = random.randint(0, 280)
        transaction_date = (start_date + timedelta(days=random_days)).strftime("%Y-%m-%d")
        review_text = random.choice(product["sample_reviews"])

        doc = {
            "transaction_id": f"TXN-{10000 + i}",
            "product_id": product["product_id"],
            "product_name": product["product_name"],
            "category": product["category"],
            "unit_price": product["price"],
            "quantity": quantity,
            "total_amount": total_amount,
            "region": random.choice(REGIONS),
            "transaction_date": transaction_date,
            "customer_review": review_text
        }
        sales_data.append(doc)

    return sales_data

if __name__ == "__main__":
    import os
    os.makedirs("data", exist_ok=True)
    data = generate_mock_sales(150)
    
    with open("data/mock_sales_data.json", "w") as f:
        json.dump(data, f, indent=2)

    print(f"Successfully generated {len(data)} mock sales transactions in 'data/mock_sales_data.json'!")

