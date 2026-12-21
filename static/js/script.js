
// FoodBridge - Navigation functionality

const menuToggle = document.getElementById("menuToggle");
const navLinks = document.getElementById("navLinks");

if (menuToggle && navLinks) {

    menuToggle.addEventListener("click", () => {

        const isOpen = navLinks.classList.toggle("active");

        menuToggle.setAttribute("aria-expanded", isOpen);

        menuToggle.textContent = isOpen ? "✕" : "☰";

    });

    // Close mobile menu after clicking a navigation link
    navLinks.querySelectorAll("a").forEach(link => {

        link.addEventListener("click", () => {

            navLinks.classList.remove("active");
            menuToggle.setAttribute("aria-expanded", "false");
            menuToggle.textContent = "☰";

        });

    });

}

// =================================
// FOODBRIDGE AUTHENTICATION
// =================================

// Show and hide password

document.querySelectorAll(".password-toggle").forEach(button => {

    button.addEventListener("click", () => {

        const input = document.getElementById(button.dataset.target);

        if (!input) return;

        const isPassword = input.type === "password";

        input.type = isPassword ? "text" : "password";

        button.textContent = isPassword ? "Hide" : "Show";

    });

});


// Confirm password validation

const registerForm = document.querySelector(
    'form[action*="register"]'
);

if (registerForm) {

    registerForm.addEventListener("submit", event => {

        const password = document.getElementById("registerPassword");
        const confirmPassword = document.getElementById("confirmPassword");
        const error = document.getElementById("passwordError");

        if (password.value !== confirmPassword.value) {

            event.preventDefault();

            error.textContent = "Passwords do not match.";

            confirmPassword.focus();

        } else {

            error.textContent = "";

        }

    });

}


// Update organization label according to role

const roleSelect = document.getElementById("role");
const organizationGroup = document.getElementById("organizationGroup");
const organizationInput = document.getElementById("organization");

function updateOrganizationField() {

    if (!roleSelect || !organizationGroup || !organizationInput) {
        return;
    }

    const role = roleSelect.value;

    organizationGroup.style.display =
        role === "admin" ? "none" : "block";

    organizationInput.required = role !== "admin";

    if (role === "ngo") {

        organizationGroup.querySelector("label").textContent =
            "NGO / Charity Organization Name";

        organizationInput.placeholder =
            "Enter registered NGO name";

    } else {

        organizationGroup.querySelector("label").textContent =
            "Business / Organization Name";

        organizationInput.placeholder =
            "Enter restaurant, hotel or business name";

    }

}

if (roleSelect) {

    roleSelect.addEventListener("change", updateOrganizationField);

    updateOrganizationField();

}
