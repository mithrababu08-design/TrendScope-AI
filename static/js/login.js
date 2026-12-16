
// ======================================
// TRENDSCOPE AI — LOGIN INTERACTIONS
// Mira & Nova Edition
// ======================================

const themeToggle = document.getElementById("themeToggle");
const themeIcon = document.getElementById("themeIcon");
const themeText = document.getElementById("themeText");

const signInTab = document.getElementById("signInTab");
const registerTab = document.getElementById("registerTab");

const loginForm = document.getElementById("loginForm");
const registerForm = document.getElementById("registerForm");
const forgotForm = document.getElementById("forgotForm");

const welcomeTitle = document.getElementById("welcomeTitle");
const welcomeDescription = document.getElementById("welcomeDescription");
const formMessage = document.getElementById("formMessage");

const forgotButton = document.getElementById("forgotButton");
const backToLogin = document.getElementById("backToLogin");

// --------------------------------------
// 1. DARK AND LIGHT MODE
// --------------------------------------

function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);

    themeIcon.textContent = theme === "dark" ? "☀" : "☾";
    themeText.textContent = theme === "dark" ? "Light" : "Dark";

    try {
        localStorage.setItem("trendscope-theme", theme);
    } catch (error) {
        console.warn("Theme preference could not be saved.");
    }
}

let savedTheme = "dark";

try {
    savedTheme = localStorage.getItem("trendscope-theme") || "dark";
} catch (error) {
    console.warn("Using default dark theme.");
}

applyTheme(savedTheme);

themeToggle.addEventListener("click", () => {
    const currentTheme =
        document.documentElement.getAttribute("data-theme");

    applyTheme(currentTheme === "dark" ? "light" : "dark");
});

// --------------------------------------
// 2. FORM SWITCHING
// --------------------------------------


function showSignIn() {
    loginForm.classList.remove("hidden");
    registerForm.classList.add("hidden");
    forgotForm.classList.add("hidden");

    signInTab.classList.add("active");
    registerTab.classList.remove("active");

    welcomeTitle.textContent = "Welcome Back!";
    welcomeDescription.textContent =
        "Sign in to continue your journey";
}

function showRegister() {
    loginForm.classList.add("hidden");
    registerForm.classList.remove("hidden");
    forgotForm.classList.add("hidden");

    signInTab.classList.remove("active");
    registerTab.classList.add("active");

    welcomeTitle.textContent = "Join TrendScope AI!";
    welcomeDescription.textContent =
        "Create your account and explore the world";
}

function showForgotPassword() {
    loginForm.classList.add("hidden");
    registerForm.classList.add("hidden");
    forgotForm.classList.remove("hidden");

    signInTab.classList.remove("active");
    registerTab.classList.remove("active");

    welcomeTitle.textContent = "Forgot Password?";
    welcomeDescription.textContent =
        "Let's help you get back into your account";

    formMessage.textContent = "";
}

signInTab.addEventListener("click", showSignIn);
registerTab.addEventListener("click", showRegister);

forgotButton.addEventListener("click", showForgotPassword);
backToLogin.addEventListener("click", showSignIn);

// --------------------------------------
// 3. SHOW / HIDE PASSWORD
// --------------------------------------

document.querySelectorAll(".password-toggle").forEach(button => {
    button.addEventListener("click", () => {
        const input = document.getElementById(
            button.dataset.target
        );

        if (!input) return;

        if (input.type === "password") {
            input.type = "text";
            button.textContent = "◎";
            button.setAttribute("aria-label", "Hide password");
        } else {
            input.type = "password";
            button.textContent = "◉";
            button.setAttribute("aria-label", "Show password");
        }
    });
});

// --------------------------------------
// 4. STARTER LANGUAGE SUPPORT
// --------------------------------------

const translations = {
    en: {
        signIn: "♟ Sign In",
        register: "✚ Create Account",
        welcome: "Welcome Back!",
        description: "Sign in to continue your journey",
        email: "Email Address",
        password: "Password",
        remember: "Remember Me",
        forgot: "Forgot Password?",
        submit: "Sign In"
    },

    ta: {
        signIn: "உள்நுழை",
        register: "கணக்கு உருவாக்கு",
        welcome: "மீண்டும் வரவேற்கிறோம்!",
        description: "தொடர உள்நுழையவும்",
        email: "மின்னஞ்சல் முகவரி",
        password: "கடவுச்சொல்",
        remember: "என்னை நினைவில் கொள்",
        forgot: "கடவுச்சொல் மறந்துவிட்டதா?",
        submit: "உள்நுழை"
    },

    hi: {
        signIn: "साइन इन",
        register: "खाता बनाएं",
        welcome: "वापसी पर स्वागत है!",
        description: "जारी रखने के लिए साइन इन करें",
        email: "ईमेल पता",
        password: "पासवर्ड",
        remember: "मुझे याद रखें",
        forgot: "पासवर्ड भूल गए?",
        submit: "साइन इन"
    },

    te: {
        signIn: "సైన్ ఇన్",
        register: "ఖాతా సృష్టించండి",
        welcome: "మళ్లీ స్వాగతం!",
        description: "కొనసాగించడానికి సైన్ ఇన్ చేయండి",
        email: "ఇమెయిల్ చిరునామా",
        password: "పాస్‌వర్డ్",
        remember: "నన్ను గుర్తుంచుకో",
        forgot: "పాస్‌వర్డ్ మర్చిపోయారా?",
        submit: "సైన్ ఇన్"
    },

    ml: {
        signIn: "സൈൻ ഇൻ",
        register: "അക്കൗണ്ട് സൃഷ്ടിക്കുക",
        welcome: "വീണ്ടും സ്വാഗതം!",
        description: "തുടരാൻ സൈൻ ഇൻ ചെയ്യുക",
        email: "ഇമെയിൽ വിലാസം",
        password: "പാസ്‌വേഡ്",
        remember: "എന്നെ ഓർക്കുക",
        forgot: "പാസ്‌വേഡ് മറന്നോ?",
        submit: "സൈൻ ഇൻ"
    },

    kn: {
        signIn: "ಸೈನ್ ಇನ್",
        register: "ಖಾತೆ ರಚಿಸಿ",
        welcome: "ಮತ್ತೆ ಸ್ವಾಗತ!",
        description: "ಮುಂದುವರಿಸಲು ಸೈನ್ ಇನ್ ಮಾಡಿ",
        email: "ಇಮೇಲ್ ವಿಳಾಸ",
        password: "ಪಾಸ್‌ವರ್ಡ್",
        remember: "ನನ್ನನ್ನು ನೆನಪಿಡಿ",
        forgot: "ಪಾಸ್‌ವರ್ಡ್ ಮರೆತಿರಾ?",
        submit: "ಸೈನ್ ಇನ್"
    },

    fr: {
        signIn: "Connexion",
        register: "Créer un compte",
        welcome: "Bon retour !",
        description: "Connectez-vous pour continuer",
        email: "Adresse e-mail",
        password: "Mot de passe",
        remember: "Se souvenir de moi",
        forgot: "Mot de passe oublié ?",
        submit: "Connexion"
    },

    es: {
        signIn: "Iniciar sesión",
        register: "Crear cuenta",
        welcome: "¡Bienvenido de nuevo!",
        description: "Inicia sesión para continuar",
        email: "Correo electrónico",
        password: "Contraseña",
        remember: "Recordarme",
        forgot: "¿Olvidaste tu contraseña?",
        submit: "Iniciar sesión"
    },

    de: {
        signIn: "Anmelden",
        register: "Konto erstellen",
        welcome: "Willkommen zurück!",
        description: "Melde dich an, um fortzufahren",
        email: "E-Mail-Adresse",
        password: "Passwort",
        remember: "Angemeldet bleiben",
        forgot: "Passwort vergessen?",
        submit: "Anmelden"
    },

    ja: {
        signIn: "ログイン",
        register: "アカウント作成",
        welcome: "おかえりなさい！",
        description: "続けるにはログインしてください",
        email: "メールアドレス",
        password: "パスワード",
        remember: "ログイン状態を保持",
        forgot: "パスワードをお忘れですか？",
        submit: "ログイン"
    },

    zh: {
        signIn: "登录",
        register: "创建账户",
        welcome: "欢迎回来！",
        description: "登录以继续",
        email: "电子邮件地址",
        password: "密码",
        remember: "记住我",
        forgot: "忘记密码？",
        submit: "登录"
    },

    ar: {
        signIn: "تسجيل الدخول",
        register: "إنشاء حساب",
        welcome: "مرحباً بعودتك!",
        description: "سجل الدخول للمتابعة",
        email: "البريد الإلكتروني",
        password: "كلمة المرور",
        remember: "تذكرني",
        forgot: "هل نسيت كلمة المرور؟",
        submit: "تسجيل الدخول"
    }
};

const languageSelect = document.getElementById("languageSelect");

function applyLanguage(language) {
    const t = translations[language] || translations.en;

    signInTab.textContent = t.signIn;
    registerTab.textContent = t.register;

    welcomeTitle.textContent = t.welcome;
    welcomeDescription.textContent = t.description;

    document.getElementById("loginEmail").placeholder = t.email;
    document.getElementById("loginPassword").placeholder = t.password;

    document.querySelector(".remember-option span").textContent =
        t.remember;

    forgotButton.textContent = t.forgot;

    loginForm.querySelector(".submit-button").innerHTML =
        `${t.submit} <span>→</span>`;

    document.documentElement.lang = language;
    document.documentElement.dir =
        language === "ar" ? "rtl" : "ltr";

    try {
        localStorage.setItem("trendscope-language", language);
    } catch (error) {
        console.warn("Language preference could not be saved.");
    }
}

let savedLanguage = "en";

try {
    savedLanguage =
        localStorage.getItem("trendscope-language") || "en";
} catch (error) {
    console.warn("Using default language.");
}

if ([...languageSelect.options].some(
    option => option.value === savedLanguage
)) {
    languageSelect.value = savedLanguage;
}

applyLanguage(languageSelect.value);

languageSelect.addEventListener("change", () => {
    applyLanguage(languageSelect.value);
});


// --------------------------------------
// 5. FORM SUBMISSION
// --------------------------------------

// Login and registration are now handled by Flask.
// Do not prevent their normal form submission.

// Forgot password is still a demo feature.
// Real email-based password recovery will be added later.
forgotForm.addEventListener("submit", event => {
    event.preventDefault();

    if (!forgotForm.reportValidity()) return;

    formMessage.textContent =
        "Password recovery is not available yet. Please contact the administrator.";
});

// --------------------------------------
// 6. INITIAL PAGE
// --------------------------------------

showSignIn();

console.log("TrendScope AI login interface loaded!");
