from flask import Blueprint, render_template, request, redirect, url_for
from . import db
from flask_login import login_required, current_user

client = Blueprint('client', __name__)

@client.route('/client')
@login_required
def client_page():
    return render_template("dashboard.home.html", user=current_user)

@client.route('/client/changepassword', methods=['GET', 'POST'])
@login_required
def change_password():
    return render_template("main.password.html", user=current_user)

@client.route('/client/profile', methods=['GET', 'POST'])
@login_required
def profile():
    return render_template("main.profile.html", user=current_user, mainUser = current_user)

@client.route("/client/orders")
@login_required
def orders():
    return render_template("dashboard.orders.html", user=current_user)

@client.route("/client/cancel-order/<order_id>", methods=["POST"])
@login_required
def cancel_order(order_id):
    from .models import Order
    from . import db
    from flask import jsonify
    order = Order.query.filter_by(id=order_id).first()
    if order:
        order.status = "cancelled"
        db.session.commit()
    return jsonify({"status": "success", "message": "Order cancelled successfully."})


@client.route('/page/content', methods=["Post", "Get"])
def getpageContent():
    from flask import jsonify
    from .controller.client import ClientPage
    pageContent = ClientPage(current_user)
    
    orders = pageContent.orders
    data = {}
    data["orders"]=[]
    for order in orders:
        data["orders"].append({"id":order.id,
                               "items":order.items,
                               "date":order.date,
                               "status":order.status,
                               "total":order.total_cost
                               })
    if "ordersHistory" not in data:
        data["ordersHistory"] = []
        for order in pageContent.ordersHistory:
            data["ordersHistory"].append({"id":order.id,
                                          "items":order.items,
                                          "date":order.date,
                                          "status":order.status,
                                          "total":order.total_cost
                                          })
    
    if "updates" not in data:
        data["updates"] = []
        for notification in pageContent.notification:
            data["updates"].append({"title":notification.title,
                                         "message":notification.message
                                         })
    
    return jsonify(data)
    



