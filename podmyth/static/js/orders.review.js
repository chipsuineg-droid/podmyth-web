


function cancelOrder(orderId) {
    const storedData = JSON.parse(sessionStorage.getItem('pageContent'));
    
    if (!storedData || !storedData.order || storedData.order.id !== orderId) {
        console.error("Order not found.");
        return;
    }

    storedData.order.status = "cancelled";
    sessionStorage.setItem('pageContent', JSON.stringify(storedData));
    
    fetch(`/client/cancel-order/${orderId}`  , { method: 'POST', method: 'GET' })
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok');
            }
            return response.json();
        })
        .then(data => {

            renderOrder(storedData);
            console.log('Order cancelled:', data);
            // Show a success message
            showMessage(data.message || "Order cancelled successfully!");
        })
        .catch(error => {
            console.error('Error cancelling order:', error);
            showMessage("Error cancelling order. Please try again later.");
        });
}

function showMessage(message) {
    const messageElement = document.getElementById("message");
    messageElement.innerHTML = message;
    messageElement.style.display = "block";
    setTimeout(() => {
        messageElement.innerHTML = "";
        messageElement.style.display = "none";
    }, 3000);
}




function renderOrder(data) {
    const storedData = data || JSON.parse(sessionStorage.getItem('pageContent'));
    const orderList = document.getElementById("orderList");

    if (!orderList) {
        console.error("Element with ID 'orderList' not found.");
        return;
    }

    const order = storedData.order;

    if (!order) {
        orderList.innerHTML = `<div class="order-card" 
            style="padding: 10px; margin: 5px; border-radius:10px; 
            justify-content: center;">There are no orders made yet.</div>`;
        return;
    }

    orderList.innerHTML = `
        <div class="order-card" id="order-${order.id}">
        <ul>
        ${order.items.map(item => 
        `<li align="left" style="padding: 10px; background: #ccc; margin: 5px; border-radius:10px;">
        ${item.name.toUpperCase()} </br>
            Price: ${formatPrice(item.price)} Qnty: ${item.quantity} Size(s): ${item.size} </li>`).join('')}
        <li align="right" style="padding: 10px; background: #ccc; margin: 5px; border-bottom-right-radius:10px;">
                Total : ${formatPrice(order.total)}
        </li>
        </ul>
        <span>Status: <span style="color: orange">${order.status}</span></span>
        <span>Date: ${new Date(order.date).toLocaleDateString()}</span>
        ${order.status === "Pending" ? `<button onclick="processOrder(${order.id})" style="background: #00bf26;">Process Order</button> <button onclick="cancelOrder(${order.id})">Cancel Order</button>`   
        : `<button onclick="makePending(${order.id})" style="background:rgb(191, 159, 0);">Change to Pending</button>`}
        </div>
    `;
}


function makePending(orderId) {
    console.log(`Changing order with ID: ${orderId} to Pending`);

    fetch(`/auth/podmerch/order/pending/${orderId}`, { method: 'POST', method:'GET' }) // Fixed method issue
        .then(response => response.json())
        .then(data => {
            console.log('Order status changed to Pending:', data);
            showMessage("Order status changed to Pending successfully!");

            const storedData = JSON.parse(sessionStorage.getItem('pageContent'));
            if (storedData.order && storedData.order.id === orderId) {
                storedData.order.status = "Pending";
                sessionStorage.setItem('pageContent', JSON.stringify(storedData));
                renderOrder(storedData);
            }
        })
        .catch(error => console.error('Error changing order status:', error));
}