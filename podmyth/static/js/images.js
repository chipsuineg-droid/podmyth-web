async function slideShow() {
    const img = document.getElementById("img");
    const imageList = document.getElementById("carousel");
    if (!img || !imageList) {
        console.error("Image or carousel element not found.");  
        return;
    }
    try {
        const response = await fetch("/getImages");
        if (!response.ok) {
            console.error("Failed to fetch images from the API.");
            return;
        }
        const images = await response.json();
        console.log("Images fetched:", images);

        imageList.innerHTML = ""; // Clear existing content
        let i = 0;
        images.images.forEach(image => {
            const newImage = img.cloneNode(true);
            newImage.src = img.src.replace("image", image);

            imageList.innerHTML += `<div class="carousel-item ${i === 0 ? 'active' : ''}">
                           ${newImage.outerHTML}
                        </div>`;
            i++;
        });
    } catch (error) {
        console.error("Error fetching images:", error);
    }
}

window.addEventListener("load", function () {
    slideShow();
});

