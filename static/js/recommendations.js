(() => {
  const grid = document.querySelector('[data-movie-grid][data-feed="recommendations"]');
  if (!grid) return;
  const { api } = window.CineMatch;
  const { renderMovieCard, emptyState } = window.CineMatchCards;

  async function loadRecommendations() {
    try {
      const data = await api("/api/recommendations?limit=10");
      grid.replaceChildren();
      if (!data.items?.length) {
        grid.append(
          emptyState(
            "fa-wand-magic-sparkles",
            "Your next pick is just around the corner.",
            "Set your favorite genres on your profile, or rate a few movies to help shape your recommendations.",
            "Choose your genres",
            "/profile",
          ),
        );
        return;
      }
      data.items.forEach((movie) => grid.append(renderMovieCard(movie)));
    } catch (error) {
      grid.replaceChildren(
        emptyState("fa-triangle-exclamation", "Recommendations are unavailable.", error.message, "Visit your profile", "/profile"),
      );
    }
  }

  loadRecommendations();
})();
