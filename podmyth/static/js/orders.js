document.addEventListener("DOMContentLoaded", function () {

    const storedData = JSON.parse(sessionStorage.getItem('pageContent'));
    

    const ordersList = document.getElementById("ordersList");
    const orders=storedData.orders;
    const orderHistory=storedData.ordersHistory;
    function renderOrders() {
        if (!orders || orders.length === 0) {
            ordersList.innerHTML = `<div class="order-card" 
            style="padding: 10px; margin: 5px; border-radius:10px; 
            justify-content: center; ">You haven't made any orders yet.</div>`;
            return;
        }
        ordersList.innerHTML = orders.map(order => `
            <div class="order-card" id="order-${order.id}">
            <ul>
            ${order.items.map(item => 
            `<li align= "left" style="padding: 10px; background: #ccc; margin: 5px; border-radius:10px;">
            ${item[0].toUpperCase()} </br>
                Price: ${formatPrice(item[1])} Qnty: ${item[2]} Size(s): ${item[3]} </li>`).join('')}
            <li align="right" style="padding: 10px; background: #ccc; margin: 5px;  border-bottom-right-radius:10px ;">
                    Total : ${formatPrice(order.total)}
            </li>
            </ul>
            <span>Status: <span style="color: orange">${order.status}</span></span>
            <span>Date: ${new Date(order.date).toLocaleDateString()}</span>
            ${order.status === "Pending" ? `<button onclick="cancelOrder(${order.id})">Cancel Order</button>` : ""}
            </div>
        `).join('');
    }

    function renderOrderHistory() {
        const orderHistoryList = document.getElementById("orderHistoryList");

        console.log("Order History:", orderHistory);

        if (!orderHistory || orderHistory.length === 0) {
            orderHistoryList.innerHTML = `<div class="order-card" 
            style="padding: 10px; margin: 5px; border-radius:10px; 
            justify-content: center; ">No order history available.</div>`;
            return;
        }

        orderHistoryList.innerHTML = orderHistory.map(order => `
            <div class="order-card" id="history-order-${order.id}">
            <ul>
            ${order.items.map(item => 
            `<li align= "left" style="padding: 10px; background: #ccc; margin: 5px; border-radius:10px;">
            ${item[0].toUpperCase()} </br>
                Price: ${formatPrice(item[1])} Qnty: ${item[2]} Size(s): ${item[3]} </li>`).join('')}
            <li align="right" style="padding: 10px; background: #ccc; margin: 5px;  border-bottom-right-radius:10px ;">
                    Total : ${formatPrice(order.total)}
            </li>
            </ul>
            <span>Status: ${order.status == "processed" ? `<span style="color: green;">${order.status}</span>` : `<span style="color: red;">${order.status}</span>`}</span>
            <span>Date: ${new Date(order.date).toLocaleDateString()}</span>
            </div>
        `).join('');
    }

    renderOrderHistory();
    renderOrders();
});

function formatPrice(amount) {
    return new Intl.NumberFormat('en-US', { 
        style: 'currency', 
        currency: 'USD' 
    }).format(amount);
}

function cancelOrder(orderId) {
        const storedData = JSON.parse(sessionStorage.getItem('pageContent'));
        const orders=storedData.orders;
        const orderIndex = orders.findIndex(order => order.id === orderId);
        if (orderIndex !== -1) {
            orders.splice(orderIndex, 1);
            sessionStorage.setItem('pageContent', JSON.stringify(storedData));
            // Optionally, you can also send a request to the server to cancel the order
            fetch(`/client/cancel-order/${orderId}`, { method: 'POST' })
                .then(response => {
                    if (!response.ok) {
                        throw new Error('Network response was not ok');
                    }
                    // Optionally, you can handle the response from the server
                    // For example, you can show a success message or update the UI
                    document.getElementById(`order-${orderId}`).remove();
                    // Show a success message

                    document.getElementById("message").innerHTML = "Order cancelled successfully!";
                    document.getElementById("message").style.display = "block";
                    setTimeout(() => {
                        document.getElementById("message").innerHTML = "";
                        document.getElementById("message").style.display = "none";
                    }, 3000);

                    // Hide the message after 3 seconds
                    // Optionally, you can also update the UI to reflect the cancellation
                   

                    return response.json();
                })
                .then(data => {
                    console.log('Order cancelled:', data);
                })
                .catch(error => {
                    console.error('Error cancelling order:', error);
                });
        }
    }


document.addEventListener("click", function (event) {
    if (event.target && event.target.tagName === "BUTTON" && event.target.textContent === "Cancel Order") {
        const orderId = parseInt(event.target.getAttribute("onclick").match(/\d+/)[0], 10);
        cancelOrder(orderId);
    }
});