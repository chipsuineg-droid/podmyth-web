class Message:
    def __init__(self, title, message):
        self.title = title
        self.message = message
    
    def getMessage(self):
        return self.title + ": " + self.message
    
class Order_Product:
    def __init__(self, order_id, items,total_cost, order_date,  order_status):
        self.id = order_id
        self.items = items
        self.date = order_date
        self.status = order_status
        self.total_cost = total_cost
        
class ClientPage:
    def __init__(self, current_user):
        self.orders = []
        self.ordersHistory = []
        self.messages = []
        self.notification = []
        self.viewOrders(current_user)
        self.viewOrdersHistory(current_user)
        # self.viewMessages(current_user)
        self.viewNotifications(current_user)
        
    def viewOrdersHistory(self, current_user):
        from .. import db
        from sqlalchemy import or_
        from ..models import Order, Cart_item, Podmerch
        orders = Order.query.filter(
            Order.user_id.like(f"{current_user.id}"),
            or_(Order.status.like(f"completed"), Order.status.like(f"cancelled"))).all()
        items = []
        # if not order:
        #     return
        for order in orders:
            cart_items = Cart_item.query.filter( Cart_item.order_id.like(order.id)).all()
            for cart_item in cart_items:
    
                if cart_item.product_type == "podmerch":
                    product = Podmerch.query.filter_by(id = cart_item.product_id).first()
                    # code for getting the list of items
                    if product:
                        items.append([product.name, product.price, cart_item.quantity, cart_item.size])
            self.ordersHistory.append(Order_Product(order.id, items, order.total_price, order.date_ordered, order.status))

    
    # def viewMessages(self, current_user):
    #     from .. import db
    #     from ..models import Messages
    #     messages = Messages.query.filter_by(user_id=current_user.id).all()
        
    #     for message in messages:
    #         self.messages.append(Message(message.type, message.message))
        
    def viewNotifications(self, current_user):
        from .. import db
        from ..models import Notifications
        notifications = Notifications.query.filter_by(user_id=current_user.id).all()
        
        for notification in notifications:
            self.notification.append(Message(notification.type, notification.message))
        
    def viewOrders(self, current_user):
        from .. import db
        from sqlalchemy import or_
        from ..models import Order, Cart_item, Podmerch
        orders = Order.query.filter(
            Order.user_id.like(f"{current_user.id}"),
            Order.status.like(f"pending")).all()
        
        items = []
        # if not order:
        #     return
        for order in orders:
            cart_items = Cart_item.query.filter( Cart_item.order_id.like(order.id)).all()
            
            for cart_item in cart_items:
                if cart_item.product_type == "podmerch":
                    product = Podmerch.query.filter_by(id = cart_item.product_id).first()
                    
                    # code for getting the list of items
                    if product:
                        items.append([product.name, product.price, cart_item.quantity, cart_item.size])
                    
            self.orders.append(Order_Product(order.id, items, order.total_price, order.date_ordered, order.status))