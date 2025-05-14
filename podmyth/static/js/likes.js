document.querySelectorAll('.like-button').forEach(button => {
    button.addEventListener('click', function() {
        let postId = this.dataset.postId; // Assuming your button has a data attribute for post ID

        fetch('/like', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ post_id: postId })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                this.innerText = `Likes: ${data.likes}`; // Update like count dynamically
            }
        })
        .catch(error => console.error('Error:', error));
    });
});
// This script handles the like button functionality
// It sends a POST request to the server with the post ID when the button is clicked