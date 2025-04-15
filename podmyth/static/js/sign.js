    const overlay = document.getElementById('overlay');
    const signUpForm = document.getElementById('signUpForm');
    const signInForm = document.getElementById('signInForm');
    const modalTitle = document.getElementById('modalTitle');

    function openModal() {
      overlay.style.display = 'flex';
    }

    function closeModal() {
      overlay.style.display = 'none';
    }

    function toggleForm() {
      if (signUpForm.classList.contains('active')) {
        signUpForm.classList.remove('active');
        signInForm.classList.add('active');
        modalTitle.textContent = 'Sign In';
      } else {
        signInForm.classList.remove('active');
        signUpForm.classList.add('active');
        modalTitle.textContent = 'Sign Up';
      }
    }