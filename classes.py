class Order:
    def __init__(self, order_number, pickup_branch, order_date, pickup_date, description, total_price, customer_name, customer_phone, customer_email):
        self.order_number = order_number
        self.pickup_branch = pickup_branch
        self.order_date = order_date
        self.pickup_date = pickup_date
        self.description = description
        self.total_price = total_price
        self.customer_name = customer_name
        self.customer_phone = customer_phone
        self.customer_email = customer_email

    def new_order():
        return Order(None, None, None, None, None, None, None, None, None)
