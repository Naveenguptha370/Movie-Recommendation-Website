/**
 * CineMatch API Client — CSRF-aware fetch wrapper for all v1 & v2 endpoints.
 */
(function (global) {
  function getCsrfToken() {
    const meta = document.querySelector('meta[name="csrf-token"]');
    return meta ? meta.getAttribute("content") : "";
  }

  async function request(url, options = {}) {
    const method = (options.method || "GET").toUpperCase();
    const headers = Object.assign(
      { Accept: "application/json" },
      options.headers || {}
    );
    if (options.body !== undefined && !(options.body instanceof FormData)) {
      headers["Content-Type"] = "application/json";
    }
    if (!["GET", "HEAD", "OPTIONS"].includes(method)) {
      const token = getCsrfToken();
      if (token) headers["X-CSRFToken"] = token;
    }

    const response = await fetch(url, {
      method,
      headers,
      credentials: "same-origin",
      body:
        options.body !== undefined && typeof options.body !== "string"
          ? JSON.stringify(options.body)
          : options.body,
    });

    const isJson = (response.headers.get("content-type") || "").includes("application/json");
    const payload = isJson ? await response.json() : await response.text();
    if (!response.ok) {
      const message =
        (payload && payload.error) || `Request failed (${response.status})`;
      const err = new Error(message);
      err.status = response.status;
      err.payload = payload;
      throw err;
    }
    return payload;
  }

  global.CineAPI = {
    get: (url) => request(url, { method: "GET" }),
    post: (url, body) => request(url, { method: "POST", body }),
    put: (url, body) => request(url, { method: "PUT", body }),
    del: (url) => request(url, { method: "DELETE" }),
  };
})(window);
