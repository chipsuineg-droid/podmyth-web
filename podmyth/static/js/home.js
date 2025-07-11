async function getTrends() {
    try {
        const response = await fetch("/getTrends");
        if (!response.ok) {
            console.error("Failed to fetch trends from the API.");
            return null;
        }
        const trends = await response.json();
        sessionStorage.setItem("trends", JSON.stringify(trends));
        console.log("Trends fetched:", trends);
        return trends;
    } catch (error) {
        console.error("Error fetching trends:", error);
        return null;
    }
}

function displayLatestEpisodes(Data){
    if (Data.episodes && Data.episodes.length > 0) {
        const latestEpisodes = Data.episodes;
        const latestPodcastContainer = document.getElementById("latest-Podcast");
        const image = document.getElementById("podcast-image");
        latestPodcastContainer.innerHTML = ""; // Clear previous content
        console.log("Latest episodes:", latestEpisodes);
        latestEpisodes.forEach((episode) => {
            const episodeDiv = document.createElement("div");
            const newimage = image.cloneNode(true);
            episodeDiv.className = "podcast";
            newimage.src = newimage.src.replace("img/default.png", "thumbnails/" + episode.image); // Clear the default image
            console.log("Image source:", newimage.src);
            episodeDiv.appendChild(newimage);
            episodeDiv.innerHTML += `
                        <div class="tile-content">
                            <h3 class="tile-title">${episode.title}</h3>
                            <p class="tile-description">
                                ${limitWords(episode.description, 20)}
                            </p>
                            <p style="color:grey;">
                                <a href="${episode.link}" style="text-decoration:none;">watch</a> <a href="/review/addcomment/${episode.id}" style="text-decoration:none;">comment</a>
                            </p>
                        </div>
            `;
            latestPodcastContainer.appendChild(episodeDiv);
        });
    }
    else {
        const field = document.getElementById("latest-Podcast");
        field.innerHTML = `<span class="skill"> 
                                Welcome to PodMyth, we are currently working on the giving you the latest podcast.
                            <span>`;
        console.error("Failed to fetch or display latest episodes.");
    }
}

function displayPodmerch(Data) {
    if (Data.products && Data.products.length > 0) {  
        const products = Data.products;
        const podmerchContainer = document.getElementById("podmerch");
        const podmerchImage = document.getElementById("podmerch-image");
        podmerchContainer.innerHTML = ""; // Clear previous content
        console.log("Podmerch data:", products);
        products.forEach((product) => {
            const newImage = podmerchImage.cloneNode(true);
            newImage.src = newImage.src.replace("img/default.png", "podmerch/" + product.folder + product.image); // Clear the default image
            const productDiv = document.createElement("div");
            productDiv.className = "tile-horizontal";
            productDiv.appendChild(newImage);
            productDiv.innerHTML += `
                        <div class="tile-text" style="padding-left: 5px;">
                            <h3 class="tile-title">${product.name}</h3>
                            <p class="tile-description">
                                ${limitWords(product.description, 20)}
                            </p>
                            <p class="tile-description">${formatCurrency(product.price)}</p>
                            <p class="tile-title" style="color:grey;">
                                <a href="/podmerch/product/${product.id}" style="text-decoration:none;">Check it out</a>
                            </p>
                        </div> 
            `;
            podmerchContainer.appendChild(productDiv);
        });
      } 
      else {
        const podmerchContainer = document.getElementById("podmerch");
        podmerchContainer.innerHTML = `<span class="skill"> 
                                            Welcome to PodMyth, we are currently working on the Trending Podmerch.
                                        <span>`;
        console.error("Failed to fetch or display podmerch.");
      }


    }

function formatCurrency(value){
    // Format the value as currency
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(value);
}

function limitWords(text, wordLimit) {
    
    const words = text.split(" ");
    if (words.length > wordLimit) {
        return words.slice(0, wordLimit).join(" ") + "...";
    }
    return text;
}


window.onload = function() {
        console.log("Page loaded, fetching trends...");
        getTrends().then((trends) => {
            if (trends && (trends.episodes || trends.products)) {
                console.log("Trends data:", trends);
                displayLatestEpisodes(trends);
                displayPodmerch(trends);
            } else {
                const field = document.getElementById("skills");
                field.innerHTML = `<span class="skill"> 
                                        Welcome to PodMyth, we are currently working on the latest Trends.
                                    <span>`;
                console.error("Failed to fetch or display trends.");
            }
            const updates = document.getElementById("skills");
            updates.style.display = "Block"; // Hide the updates section
        });
}
