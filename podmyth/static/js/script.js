
const showPopupBtn = document.querySelector(".nav-btn.login");
const formPopup = document.querySelector(".form-popup");
const hidePopupBtn = formPopup.querySelector(".close-btn");
const signupLoginLink = formPopup.querySelectorAll(".bottom-link a");



// Show login popup
showPopupBtn.addEventListener("click", () => {
    const menuToggle = document.getElementById("menuToggle");
    menuToggle.click();
    document.body.classList.toggle("show-popup");
});

// Hide login popup
hidePopupBtn.addEventListener("click", () => showPopupBtn.click());

// Show or hide signup form
signupLoginLink.forEach(link => {
    link.addEventListener("click", (e) => {
        e.preventDefault();
        formPopup.classList[link.id === 'signup-link' ? 'add' : 'remove']("show-signup");
    });
});


let sessionTimeout = setTimeout(logOutUser, 900000); // 15 minutes

function logOutUser() {
  alert("Session expired due to inactivity.");
  // Redirect or clean up session here
}
function resetTimer() {
  clearTimeout(sessionTimeout);
  sessionTimeout = setTimeout(logOutUser, 900000); // 15 minutes again
}

// Attach to activity events
document.addEventListener("mousemove", resetTimer);
document.addEventListener("keydown", resetTimer);
document.addEventListener("click", resetTimer);
