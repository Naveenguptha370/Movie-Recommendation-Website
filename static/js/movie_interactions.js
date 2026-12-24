/**
 * CineMatch Movie Detail Interactions — Favorites, Custom List Picker, and Similar Movies.
 */
(function (global) {
  async function initFavoriteToggle(movieId, buttonId) {
    const btn = document.getElementById(buttonId);
    if (!btn) return;
    let isFav = false;
    try {
      const data = await CineAPI.get("/api/favorites");
      isFav = (data.items || []).some((entry) => entry.movie_id === movieId);
      btn.textContent = isFav ? "Favorited ♥" : "Add to Favorites ♡";
    } catch (_err) {
      // Signed-out user
    }

    btn.addEventListener("click", async () => {
      try {
        if (isFav) {
          await CineAPI.del(`/api/favorites/${movieId}`);
          isFav = false;
          btn.textContent = "Add to Favorites ♡";
          CineUI.announce("Removed from favorites.");
        } else {
          await CineAPI.post("/api/favorites", { movie_id: movieId });
          isFav = true;
          btn.textContent = "Favorited ♥";
          CineUI.announce("Added to favorites.");
        }
      } catch (err) {
        CineUI.announce(err.message, "error");
      }
    });
  }

  async function loadSimilarMovies(movieId, containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;
    try {
      const data = await CineAPI.get(`/api/movies/${movieId}/similar?limit=6`);
      container.innerHTML = "";
      (data.items || []).forEach((m) => {
        container.appendChild(
          CineUI.el("a", {
            href: `/movies/${m.id}`,
            className: "cm-badge",
            text: `${m.title} (${m.year || "N/A"}) • ★ ${m.rating}`,
            style: "text-decoration:none;padding:0.45rem 0.85rem;",
          })
        );
      });
    } catch (_err) {
      // Ignore
    }
  }

  global.CineMovieInteractions = { initFavoriteToggle, loadSimilarMovies };
})(window);
