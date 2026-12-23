(() => {
  const token = document.querySelector('meta[name="csrf-token"]')?.content || "";

  function toast(message, kind = "success") {
    const region = document.querySelector(".toast-region");
    if (!region) return;
    const item = document.createElement("div");
    item.className = `toast ${kind}`;
    item.setAttribute("role", kind === "error" ? "alert" : "status");
    item.textContent = message;
    region.append(item);
    window.setTimeout(() => item.remove(), 3800);
  }

  async function api(url, options = {}) {
    const headers = new Headers(options.headers || {});
    headers.set("Accept", "application/json");
    if (options.body && !headers.has("Content-Type")) {
      headers.set("Content-Type", "application/json");
    }
    if (options.method && !["GET", "HEAD", "OPTIONS"].includes(options.method.toUpperCase())) {
      headers.set("X-CSRFToken", token);
    }
    const response = await fetch(url, { ...options, headers, credentials: "same-origin" });
    let data;
    try {
      data = await response.json();
    } catch {
      data = {};
    }
    if (!response.ok) {
      throw new Error(data.error || "Something went wrong. Please try again.");
    }
    return data;
  }

  function buttonBusy(button, busy) {
    button.disabled = busy;
    if (busy) {
      button.dataset.originalText = button.innerHTML;
      button.innerHTML = '<span class="spinner" aria-hidden="true"></span> Please wait';
    } else if (button.dataset.originalText) {
      button.innerHTML = button.dataset.originalText;
      delete button.dataset.originalText;
    }
  }

  function wireNavigation() {
    const toggle = document.querySelector(".nav-toggle");
    const links = document.querySelector(".nav-links");
    toggle?.addEventListener("click", () => {
      const open = links.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(open));
      toggle.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
      toggle.innerHTML = open
        ? '<i class="fa-solid fa-xmark"></i>'
        : '<i class="fa-solid fa-bars"></i>';
    });

    document.querySelector(".nav-search")?.addEventListener("submit", (event) => {
      const input = event.currentTarget.querySelector("input");
      if (!input.value.trim()) event.preventDefault();
    });

    document.querySelector("[data-logout]")?.addEventListener("click", async (event) => {
      const button = event.currentTarget;
      buttonBusy(button, true);
      try {
        await api("/api/logout", { method: "POST", body: "{}" });
        window.location.assign("/");
      } catch (error) {
        toast(error.message, "error");
        buttonBusy(button, false);
      }
    });
  }

  function wireAuthForms() {
    document.querySelectorAll("[data-auth-form]").forEach((form) => {
      form.addEventListener("submit", async (event) => {
        event.preventDefault();
        if (!form.reportValidity()) return;
        const button = form.querySelector('button[type="submit"]');
        const values = Object.fromEntries(new FormData(form).entries());
        values.remember = form.elements.remember?.checked || false;
        buttonBusy(button, true);
        try {
          await api(`/api/${form.dataset.authAction}`, {
            method: "POST",
            body: JSON.stringify(values),
          });
          toast(form.dataset.authAction === "register" ? "Welcome to CineMatch!" : "Welcome back!");
          const next = new URLSearchParams(window.location.search).get("next");
          const destination = next ? new URL(next, window.location.origin) : null;
          window.setTimeout(() => {
            window.location.assign(
              destination?.origin === window.location.origin ? destination.href : "/discover",
            );
          }, 450);
        } catch (error) {
          toast(error.message, "error");
          buttonBusy(button, false);
        }
      });
    });
  }

  async function loadProfile() {
    const form = document.querySelector("[data-profile-form]");
    if (!form) return;
    try {
      const data = await api("/api/profile");
      const stats = document.querySelector("[data-profile-stats]");
      if (stats) {
        const values = [data.stats.watchlist, data.stats.ratings, data.stats.views];
        stats.querySelectorAll("strong").forEach((node, index) => {
          node.textContent = values[index] ?? 0;
        });
      }
      const choices = new Set(data.preferences.favorite_genres || []);
      form.querySelectorAll('input[name="favorite_genres"]').forEach((input) => {
        input.checked = choices.has(input.value);
      });
      form.elements.preferred_language.value = data.preferences.preferred_language || "en";
      form.addEventListener("submit", async (event) => {
        event.preventDefault();
        if (!form.reportValidity()) return;
        const button = form.querySelector('button[type="submit"]');
        buttonBusy(button, true);
        const payload = {
          username: form.elements.username.value,
          preferred_language: form.elements.preferred_language.value,
          favorite_genres: Array.from(
            form.querySelectorAll('input[name="favorite_genres"]:checked'),
            (input) => input.value,
          ),
        };
        try {
          const updated = await api("/api/profile", {
            method: "PUT",
            body: JSON.stringify(payload),
          });
          toast("Your profile has been updated.");
          document.querySelector(".profile-card h2").textContent = updated.user.username;
          document.querySelector(".profile-avatar").textContent = updated.user.username[0].toUpperCase();
        } catch (error) {
          toast(error.message, "error");
        } finally {
          buttonBusy(button, false);
        }
      });
    } catch (error) {
      toast(error.message, "error");
    }
  }

  function makeNode(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  async function loadAdmin() {
    if (!document.querySelector("[data-admin-stats]")) return;
    const statsContainer = document.querySelector("[data-admin-stats]");
    const usersContainer = document.querySelector("[data-admin-users]");
    const moviesContainer = document.querySelector("[data-admin-movies]");
    try {
      const [stats, users, movies] = await Promise.all([
        api("/api/admin/stats"),
        api("/api/admin/users"),
        api("/api/movies?per_page=48&sort=title"),
      ]);
      statsContainer.replaceChildren();
      [
        ["Members", stats.users],
        ["Movies", stats.movies],
        ["Watchlist saves", stats.watchlist_entries],
        ["Ratings", stats.ratings],
      ].forEach(([label, value]) => {
        const card = makeNode("div", "stat-card");
        card.append(makeNode("span", "", label), makeNode("strong", "", value));
        statsContainer.append(card);
      });
      renderAdminUsers(usersContainer, users.items);
      renderAdminMovies(moviesContainer, movies.items);
    } catch (error) {
      toast(error.message, "error");
    }

    const adminForm = document.querySelector("[data-admin-movie-form]");
    if (adminForm && adminForm.dataset.bound !== "true") {
      adminForm.dataset.bound = "true";
      adminForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      const form = event.currentTarget;
      if (!form.reportValidity()) return;
      const button = form.querySelector('button[type="submit"]');
      const fields = Object.fromEntries(new FormData(form).entries());
      fields.genre = fields.genre.split(",").map((genre) => genre.trim()).filter(Boolean);
      fields.runtime = fields.runtime ? Number(fields.runtime) : null;
      fields.rating = Number(fields.rating || 0);
      fields.popularity = Number(fields.popularity || 0);
      buttonBusy(button, true);
      try {
        await api("/api/admin/movies", { method: "POST", body: JSON.stringify(fields) });
        form.reset();
        toast("Movie added to the collection.");
        await loadAdmin();
      } catch (error) {
        toast(error.message, "error");
      } finally {
        buttonBusy(button, false);
      }
      });
    }
  }

  function renderAdminUsers(container, users) {
    container.replaceChildren();
    if (!users.length) {
      container.append(makeNode("p", "muted", "No members yet."));
      return;
    }
    users.forEach((user) => {
      const row = makeNode("div", "admin-user-row");
      const details = makeNode("div");
      details.append(makeNode("strong", "", user.username), makeNode("span", "", user.email));
      const actions = makeNode("div", "admin-user-actions");
      const role = makeNode("button", "", user.role === "admin" ? "Admin" : "Make admin");
      role.disabled = user.role === "admin";
      role.addEventListener("click", async () => {
        try {
          await api(`/api/admin/users/${user.id}`, {
            method: "PUT",
            body: JSON.stringify({ role: "admin" }),
          });
          toast(`${user.username} is now an administrator.`);
          await loadAdmin();
        } catch (error) {
          toast(error.message, "error");
        }
      });
      const remove = makeNode("button", "", "Remove");
      remove.addEventListener("click", async () => {
        if (!window.confirm(`Remove ${user.username}'s account?`)) return;
        try {
          await api(`/api/admin/users/${user.id}`, { method: "DELETE" });
          toast("Member removed.");
          await loadAdmin();
        } catch (error) {
          toast(error.message, "error");
        }
      });
      actions.append(role, remove);
      row.append(details, actions);
      container.append(row);
    });
  }

  function renderAdminMovies(container, movies) {
    container.replaceChildren();
    if (!movies.length) {
      container.append(makeNode("p", "muted", "No movies in the collection."));
      return;
    }
    movies.forEach((movie) => {
      const row = makeNode("div", "admin-movie-row");
      const info = makeNode("div");
      info.append(
        makeNode("strong", "", movie.title),
        makeNode("span", "", `${movie.year || "Year unknown"} · ${(movie.genre || []).join(", ") || "No genres"}`),
      );
      const actions = makeNode("div", "admin-row-actions");
      const edit = makeNode("button", "", "Edit");
      edit.addEventListener("click", () => {
        const existing = row.querySelector(".admin-edit-form");
        if (existing) {
          existing.remove();
          return;
        }
        const form = document.createElement("form");
        form.className = "admin-edit-form";
        const title = makeNode("input");
        title.name = "title";
        title.value = movie.title;
        title.required = true;
        const genres = makeNode("input");
        genres.name = "genre";
        genres.value = (movie.genre || []).join(", ");
        const rating = makeNode("input");
        rating.name = "rating";
        rating.type = "number";
        rating.min = "0";
        rating.max = "10";
        rating.step = "0.1";
        rating.value = movie.rating;
        const overview = makeNode("textarea");
        overview.name = "overview";
        overview.placeholder = "Overview";
        overview.value = movie.overview || "";
        const save = makeNode("button", "button button-primary", "Save changes");
        save.type = "submit";
        form.append(title, genres, rating, overview, save);
        form.addEventListener("submit", async (event) => {
          event.preventDefault();
          if (!form.reportValidity()) return;
          try {
            const data = Object.fromEntries(new FormData(form).entries());
            data.genre = data.genre.split(",").map((name) => name.trim()).filter(Boolean);
            data.rating = Number(data.rating);
            await api(`/api/admin/movies/${movie.id}`, { method: "PUT", body: JSON.stringify(data) });
            toast("Movie details updated.");
            await loadAdmin();
          } catch (error) {
            toast(error.message, "error");
          }
        });
        row.append(form);
      });
      const remove = makeNode("button", "", "Delete");
      remove.addEventListener("click", async () => {
        if (!window.confirm(`Delete "${movie.title}"? This also removes associated ratings and saves.`)) return;
        try {
          await api(`/api/admin/movies/${movie.id}`, { method: "DELETE" });
          toast("Movie deleted.");
          await loadAdmin();
        } catch (error) {
          toast(error.message, "error");
        }
      });
      actions.append(edit, remove);
      row.append(info, actions);
      container.append(row);
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    wireNavigation();
    wireAuthForms();
    loadProfile();
    loadAdmin();
  });

  window.CineMatch = { api, toast, makeNode };
})();
