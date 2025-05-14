document.addEventListener("DOMContentLoaded", async function () {
    try {

        const response = await fetch("/page/content");
        if (!response.ok) {
            throw new Error("Network response was not ok");
        }

        const data = await response.json();
        console.log("Fetched data:", data);

        sessionStorage.setItem("pageContent", JSON.stringify(data));
        console.log("Data stored in session:", data);

        updateNotifications(data);
        updateUpdates(data);
    } catch (error) {
        console.error("Failed to fetch and store data:", error);
    }
});

function updateNotifications(storedData) {
    if (!storedData || !Array.isArray(storedData.orders)) return;

    let notifications = [];
    if (storedData.orders.length > 0) {
        notifications.push(
            `You have ${storedData.orders.length} pending orders. 
            <a href="/client/orders" style="text-decoration: none;">Check them out.</a>`
        );
            
    console.log("Notifications:", notifications);
    const notificationList = document.getElementById("notificationList");
    notificationList.innerHTML = notifications.map(
        (notification) => `<li>${notification}</li>`
    ).join('');
    
    }


}

function updateUpdates(storedData) {
    if (!storedData || !Array.isArray(storedData.updates)) return;
    if (storedData.updates.length === 0) return;
    let updates = storedData.updates.map(update => `<li>${update.message}</li>`);

    console.log("Updates:", updates);
    const updatesList = document.getElementById("updatesList");
    updatesList.innerHTML = updates.join('');
}
