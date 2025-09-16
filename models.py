from datetime import datetime, timedelta
import hashlib

class Product:
    def __init__(self, id, name, price, category, image, reviews=None, unbox_available=False):
        self.id = id
        self.name = name
        self._price = float(price)
        self.category = category
        self.image = image
        self.reviews = reviews or []
        self.unbox_available = bool(unbox_available)

    def get_price(self, currency="USD", is_unbox=False):
        price = self._price * 0.8 if is_unbox and self.unbox_available else self._price
        return price if currency == "USD" else price * 83

    def add_review(self, rating, comment):
        self.reviews.append({"rating": float(rating), "comment": comment})

    def average_rating(self):
        if not self.reviews:
            return 0.0
        return sum(r.get("rating", 0) for r in self.reviews) / len(self.reviews)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "price": self._price,
            "category": self.category,
            "image": self.image,
            "reviews": self.reviews,
            "unbox_available": self.unbox_available,
        }

class UnboxProduct(Product):
    def get_price(self, currency="USD", is_unbox=True):
        return super().get_price(currency=currency, is_unbox=is_unbox)

class Order:
    def __init__(self, order_id, items, total, date, address="N/A", payment_method="N/A", payment_details=None, is_unbox=False):
        self.order_id = int(order_id)
        self.items = items or []
        self.total = float(total)
        self.date = date
        self.address = address
        self.payment_method = payment_method
        self.payment_details = payment_details or {}
        self.is_unbox = bool(is_unbox)

    def _datetime(self):
        return datetime.strptime(self.date, "%Y-%m-%d %H:%M:%S")

    def is_cancellable(self):
        return datetime.now() - self._datetime() <= timedelta(hours=24)

    def is_returnable(self):
        return datetime.now() - self._datetime() <= timedelta(days=7)

    def to_dict(self):
        return {
            "order_id": self.order_id,
            "items": self.items,
            "total": self.total,
            "date": self.date,
            "address": self.address,
            "payment_method": self.payment_method,
            "payment_details": self.payment_details,
            "is_unbox": self.is_unbox,
        }

class User:
    def __init__(self, email, name, hashed_password):
        self.email = email.lower()
        self.name = name
        self._hashed_password = hashed_password

    def check_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest() == self._hashed_password

    def to_dict(self):
        return {"hashed_password": self._hashed_password, "name": self.name}
