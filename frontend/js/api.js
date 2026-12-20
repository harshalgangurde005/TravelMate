
// TravelMate AI - Common API Service

const TOKEN_KEY = "travelmate_access_token";

// Token Management

function getToken() {
    return sessionStorage.getItem(TOKEN_KEY);
}

function saveToken(token) {
    sessionStorage.setItem(TOKEN_KEY, token);
}

function removeToken() {
    sessionStorage.removeItem(TOKEN_KEY);
}

// Common API Request

async function apiRequest(endpoint, options = {}) {

    const headers = {
        "Accept": "application/json",
        ...options.headers
    };

    const token = getToken();

    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }

    if (options.body && typeof options.body !== "string") {

        headers["Content-Type"] = "application/json";

        options.body = JSON.stringify(options.body);

    }

    const controller = new AbortController();

    const timeout = setTimeout(
        () => controller.abort(),
        CONFIG.REQUEST_TIMEOUT
    );

    try {

        const response = await fetch(
            CONFIG.API_BASE_URL + endpoint,
            {
                ...options,
                headers: headers,
                signal: controller.signal
            }
        );

        const data = await response.json().catch(() => null);

        if (!response.ok) {

            if (response.status === 401 && token) {
                removeToken();
            }

            let message = data?.detail || "Request failed.";

            if (Array.isArray(message)) {

                message = message
                    .map(error => error.msg)
                    .join(", ");

            }

            throw new Error(
                typeof message === "string"
                    ? message
                    : "Request failed."
            );

        }

        return data;

    } catch (error) {

        if (error.name === "AbortError") {
            throw new Error("Request timed out. Please try again.");
        }

        if (error instanceof TypeError) {
            throw new Error("Unable to connect to the backend server.");
        }

        throw error;

    } finally {

        clearTimeout(timeout);

    }

}

// API Methods

const API = {

    get(endpoint) {

        return apiRequest(endpoint, {
            method: "GET"
        });

    },

    post(endpoint, data) {

        return apiRequest(endpoint, {
            method: "POST",
            body: data
        });

    },

    patch(endpoint, data) {

        return apiRequest(endpoint, {
            method: "PATCH",
            body: data
        });

    },

    put(endpoint, data) {

        return apiRequest(endpoint, {
            method: "PUT",
            body: data
        });

    },

    delete(endpoint) {

        return apiRequest(endpoint, {
            method: "DELETE"
        });

    }

};