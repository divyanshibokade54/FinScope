function loginUser() {
    const email = document.querySelector("input[type='email']").value;
    const password = document.querySelector("input[type='password']").value;
    
    if (email && password) {
        alert("Login successful!");
        window.location.href = "home.html";
    } else {
        alert("Please enter your credentials.");
    }
}
