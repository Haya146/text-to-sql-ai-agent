# seed_data.py — شغّله مرة واحدة: python seed_data.py
from faker import Faker
from database import SessionLocal, init_db, Customer, Product, Order, OrderItem
import random

fake = Faker()
random.seed(42)

def seed():
    init_db()
    db = SessionLocal()
    db.query(OrderItem).delete()
    db.query(Order).delete()
    db.query(Product).delete()
    db.query(Customer).delete()
    db.commit()

    customers = []
    for _ in range(50):
        c = Customer(
            first_name=fake.first_name(),
            last_name=fake.last_name(),
            email=fake.unique.email(),
            phone=fake.phone_number()[:20],
            address=fake.address().replace("\n", ", "),
            created_at=fake.date_time_between(start_date="-2y", end_date="now")
        )
        db.add(c); customers.append(c)
    db.commit()

    categories = ["Electronics", "Clothing", "Books", "Home", "Sports", "Food"]
    names = [
        "Wireless Headphones", "Running Shoes", "Python Book", "Coffee Maker",
        "Yoga Mat", "Laptop Stand", "Mechanical Keyboard", "Water Bottle",
        "Desk Lamp", "Backpack", "Smartwatch", "Sunglasses", "Notebook Set",
        "USB Hub", "Phone Case", "Gaming Mouse", "Monitor", "Electric Toothbrush",
        "Air Purifier", "Blender", "Protein Powder", "Resistance Bands",
        "Wireless Charger", "Tablet Stand", "Earbuds", "Portable Speaker",
        "Webcam", "Ring Light", "Standing Desk", "Office Chair"
    ]
    products = []
    for name in names:
        p = Product(
            name=name,
            description=fake.text(max_nb_chars=150),
            price=round(random.uniform(9.99, 499.99), 2),
            category=random.choice(categories),
            in_stock=random.choices([True, False], weights=[80, 20])[0],
            created_at=fake.date_time_between(start_date="-2y", end_date="now")
        )
        db.add(p); products.append(p)
    db.commit()

    statuses = ["pending", "shipped", "delivered", "cancelled"]
    for _ in range(100):
        customer = random.choice(customers)
        order_date = fake.date_time_between(start_date="-1y", end_date="now")
        order = Order(
            customer_id=customer.id,
            order_date=order_date,
            status=random.choices(statuses, weights=[15, 20, 55, 10])[0],
            total_amount=0, created_at=order_date
        )
        db.add(order); db.commit()
        total = 0
        for product in random.sample(products, k=random.randint(1, 4)):
            qty = random.randint(1, 5)
            db.add(OrderItem(order_id=order.id, product_id=product.id,
                            quantity=qty, price_per_unit=product.price))
            total += qty * product.price
        order.total_amount = round(total, 2)
        db.commit()

    db.close()
    print("✅ Done! 50 customers, 30 products, 100 orders")

if __name__ == "__main__":
    seed()
