
document.addEventListener("DOMContentLoaded", function () {

    const signInTab = document.getElementById("signInTab");
    const registerTab = document.getElementById("registerTab");

    const loginForm = document.getElementById("loginForm");
    const registerForm = document.getElementById("registerForm");

    const welcomeTitle = document.getElementById("welcomeTitle");
    const welcomeDescription = document.getElementById("welcomeDescription");

    const themeToggle = document.getElementById("themeToggle");
    const html = document.documentElement;

    // Switch to Sign In
    function showSignIn() {
        loginForm.classList.remove("hidden");
        registerForm.classList.add("hidden");

        signInTab.classList.add("active");
        registerTab.classList.remove("active");

        welcomeTitle.textContent = "Welcome back!";
        welcomeDescription.textContent =
            "Sign in to continue exploring trends.";
    }

    // Switch to Create Account
    function showRegister() {
        registerForm.classList.remove("hidden");
        loginForm.classList.add("hidden");

        registerTab.classList.add("active");
        signInTab.classList.remove("active");

        welcomeTitle.textContent = "Create your account";
        welcomeDescription.textContent =
            "Join TrendScope AI and discover new insights.";
    }

    signInTab.addEventListener("click", showSignIn);
    registerTab.addEventListener("click", showRegister);

    // Theme settings
    const savedTheme = localStorage.getItem("trendscope-theme");

    if (savedTheme === "light") {
        html.setAttribute("data-theme", "light");
        themeToggle.textContent = "🌙 Dark mode";
    } else {
        html.setAttribute("data-theme", "dark");
        themeToggle.textContent = "☀ Light mode";
    }

    themeToggle.addEventListener("click", function () {
        const currentTheme = html.getAttribute("data-theme");
        const newTheme = currentTheme === "dark" ? "light" : "dark";

        html.setAttribute("data-theme", newTheme);
        localStorage.setItem("trendscope-theme", newTheme);

        themeToggle.textContent =
            newTheme === "dark" ? "☀ Light mode" : "🌙 Dark mode";
    });

    // Forgot password placeholder
    const forgotButton = document.getElementById("forgotButton");

    if (forgotButton) {
        forgotButton.addEventListener("click", function () {
            alert("Please contact the administrator to reset your password.");
        });
    }

    // Start with Sign In
    showSignIn();

});
