
// TravelMate AI - Common JavaScript

document.addEventListener("DOMContentLoaded", function () {

    initializeNavigation();

    initializeDestinationSearch();

    updateFooterYear();

    updateAuthNavigation();

    initializeIcons();

});
// Initialize Lucide Icons

function initializeIcons() {

    if (window.lucide) {

        lucide.createIcons();

    }

}

// Mobile Navigation

function initializeNavigation() {

    const menuToggle = document.getElementById("menuToggle");

    const navLinks = document.getElementById("navLinks");

    if (!menuToggle || !navLinks) {
        return;
    }

    const loginLink = document.createElement("a");

    loginLink.href = "login.html";
    loginLink.textContent = "Log in";
    loginLink.className = "mobile-auth";

    const registerLink = document.createElement("a");

    registerLink.href = "register.html";
    registerLink.textContent = "Get Started";
    registerLink.className = "mobile-auth";

    navLinks.append(loginLink, registerLink);

    menuToggle.addEventListener("click", function () {

        const isOpen = navLinks.classList.toggle("open");

        menuToggle.setAttribute("aria-expanded", String(isOpen));

    });

    navLinks.querySelectorAll("a").forEach(function (link) {

        link.addEventListener("click", function () {

            navLinks.classList.remove("open");

            menuToggle.setAttribute("aria-expanded", "false");

        });

    });

}

// Destination Search

function initializeDestinationSearch() {

    const searchForm = document.getElementById("destinationSearch");

    const destinationInput = document.getElementById("destinationInput");

    if (!searchForm || !destinationInput) {
        return;
    }

    searchForm.addEventListener("submit", function (event) {

        event.preventDefault();

        const destination = destinationInput.value.trim();

        if (destination === "") {

            destinationInput.focus();

            return;

        }

        window.location.href =
            "explore.html?destination=" +
            encodeURIComponent(destination);

    });

}

// Footer Year

function updateFooterYear() {

    const yearElement = document.getElementById("currentYear");

    if (yearElement) {

        yearElement.textContent = new Date().getFullYear();

    }

}

// Update Navigation Based on Login Status

function updateAuthNavigation() {

    if (typeof getToken !== "function") {
        return;
    }

    const navActions = document.querySelector(".nav-actions");

    const navLinks = document.getElementById("navLinks");

    if (!getToken()) {
        return;
    }

    if (navActions) {

        navActions.innerHTML = `
            <a href="dashboard.html" class="btn btn-outline">
                <i data-lucide="user"></i>
                Dashboard
            </a>

            <button class="btn btn-primary logout-button">
                <i data-lucide="log-out"></i>
                Logout
            </button>
        `;

    }

    if (navLinks) {

        navLinks.querySelectorAll(".mobile-auth")
            .forEach(link => link.remove());

        const dashboardLink = document.createElement("a");

        dashboardLink.href = "dashboard.html";

        dashboardLink.className = "mobile-auth";

        dashboardLink.textContent = "Dashboard";

        const logoutLink = document.createElement("a");

        logoutLink.href = "login.html";

        logoutLink.className = "mobile-auth logout-button";

        logoutLink.textContent = "Logout";

        navLinks.append(dashboardLink, logoutLink);

    }

    document.querySelectorAll(".logout-button")
        .forEach(function (button) {

            button.addEventListener("click", function (event) {

                event.preventDefault();

                removeToken();

                window.location.replace("login.html");

            });

        });

    initializeIcons();

}