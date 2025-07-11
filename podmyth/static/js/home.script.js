// Loading animation
let percentage = 0;
const percentText = document.getElementById('percentage');
const loader = document.getElementById('loader');
const hero = document.getElementById('hero');
const footer = document.getElementById('footer');
try {
    const opened = sessionStorage.getItem("logged");
    console.log(opened);
    if (!opened){
      const interval = setInterval(() => {

            percentage++;
            percentText.textContent = `${percentage}%`;

            if (percentage >= 100) {
                      sessionStorage.setItem("logged", true);
                      clearInterval(interval);
                      loader.style.display = 'none';
                      hero.classList.remove('hidden');
                      footer.classList.remove('hidden');

                }
        }, 40);


       } else {

               
                loader.style.display = 'none';
                hero.classList.remove('hidden');
                footer.classList.remove('hidden');

       }

} catch (error) {

    sessionStorage.setItem("logged", true);

}





// Floating image animation
const container = document.getElementById("floatingContainer");
const numberOfCards = 20;
const radius = 250;
const centerX = window.innerWidth / 2;
const centerY = window.innerHeight / 2;

// Add your image URLs here
const images = [
  "https://images.unsplash.com/photo-1506744038136-46273834b3fb",
  "https://cdn.pixabay.com/photo/2015/04/23/22/00/tree-736885_1280.jpg",
  "https://images.unsplash.com/photo-1601758123927-196b8f6f7b6a",
  "https://cdn.pixabay.com/photo/2020/02/20/18/39/technology-4868268_1280.jpg"
];

for (let i = 0; i < numberOfCards; i++) {
  const card = document.createElement("div");
  card.className = "floating-card";
  card.style.backgroundImage = `url(${images[i % images.length]})`;

  const angle = (2 * Math.PI * i) / numberOfCards;
  const speed = 0.0005 + Math.random() * 0.0005;

  container.appendChild(card);
  animateCard(card, angle, speed);
}

function animateCard(card, angle, speed) {
  function update(time) {
    const x = centerX + Math.cos(time * speed + angle) * radius;
    const y = centerY + Math.sin(time * speed + angle) * radius;
    card.style.left = `${x}px`;
    card.style.top = `${y}px`;

    const scale = 1 + (y - centerY) / 1000;
    card.style.transform = `translate(-50%, -50%) scale(${scale})`;

    requestAnimationFrame(update);
  }
  requestAnimationFrame(update);
}

const flickerWords = ["podGuide", "podAI", "podArticles", "podTech", "podMerch","podDonations"];
const flickerContainer = document.querySelector(".flicker-words");
let flickerIndex = 0;

function updateFlickerWord() {
  flickerContainer.textContent = flickerWords[flickerIndex];
  flickerContainer.classList.remove("fade");
  void flickerContainer.offsetWidth; // trigger reflow
  flickerContainer.classList.add("fade");

  flickerIndex = (flickerIndex + 1) % flickerWords.length;
}

setInterval(updateFlickerWord, 2000); 
updateFlickerWord();


const menuToggle = document.getElementById("menuToggle");
const navContainer = document.getElementById("navContainer");

menuToggle.addEventListener("click", () => {
  navContainer.classList.toggle("active");
});


function subscribe() {
    window.location.href = "https://www.youtube.com/@podmedmyth";
}
