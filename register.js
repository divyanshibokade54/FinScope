function registerUser() {
    const name = document.querySelector("input[type='text']").value;
    const email = document.querySelector("input[type='email']").value;
    const password = document.querySelector("input[type='password']").value;
    
    if (name && email && password) {
        alert("User registered successfully!");
        window.location.href = "home.html";
    } else {
        alert("Please fill out all fields.");
    }
}
