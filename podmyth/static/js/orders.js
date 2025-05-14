document.addEventListener("DOMContentLoaded", function () {

    const storedData = JSON.parse(sessionStorage.getItem('pageContent'));
    console.log(storedData.orders[1].id);

    const ordersList = document.getElementById("ordersList");
    const orders=storedData.orders;
    function renderOrders() {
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
            <span>Status: ${order.status}</span>
            <span>Date: ${new Date(order.date).toLocaleDateString()}</span>
            ${order.status === "Pending" ? `<button onclick="cancelOrder(${order.id})">Cancel Order</button>` : ""}
            </div>
        `).join('');
    }

    function cancelOrder(orderId) {
        const orderIndex = orders.findIndex(order => order.id === orderId);
        if (orderIndex !== -1) {
            orders.splice(orderIndex, 1);
            renderOrders();
        }
    }

    renderOrders();
});

function formatPrice(amount) {
    return new Intl.NumberFormat('en-US', { 
        style: 'currency', 
        currency: 'USD' 
    }).format(amount);
}