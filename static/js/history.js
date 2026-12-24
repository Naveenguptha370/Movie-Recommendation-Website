/**
 * Viewing & Recommendation History Controller.
 */
(function () {
  async function loadViewingHistory() {
    const container = document.getElementById("viewing-history-list");
    const data = await CineAPI.get("/api/profile/history");
    container.innerHTML = "";
    if (!data.items || !data.items.length) {
      CineUI.renderEmptyState(container, "No viewing history", "Open any movie detail page to start building your timeline.");
      return;
    }
    data.items.forEach((entry) => {
      const m = entry.movie;
      container.appendChild(
        CineUI.el("div", { className: "cm-list-item" }, [
          CineUI.el("a", {
            href: `/movies/${m.id}`,
            text: `${m.title} (${m.year || "N/A"})`,
            style: "font-weight: 600; color: var(--cm-text-primary); text-decoration: none;",
          }),
          CineUI.el("span", {
            text: new Date(entry.viewed_at).toLocaleDateString(),
            style: "font-size: 0.84rem; color: var(--cm-text-muted);",
          }),
        ])
      );
    });
  }

  async function loadRecHistory() {
    const container = document.getElementById("rec-history-list");
    const data = await CineAPI.get("/api/recommendations/history?limit=25");
    container.innerHTML = "";
    if (!data.items || !data.items.length) {
      CineUI.renderEmptyState(container, "No recommendation logs yet", "Visit your Dashboard or For You page to generate picks.");
      return;
    }
    data.items.forEach((entry) => {
      const title = entry.movie ? entry.movie.title : `Movie #${entry.movie_id}`;
      container.appendChild(
        CineUI.el("div", { className: "cm-list-item" }, [
          CineUI.el("div", {}, [
            CineUI.el("strong", { text: title }),
            CineUI.el("div", {
              text: entry.explanation || entry.algorithm,
              style: "font-size: 0.85rem; color: var(--cm-text-secondary);",
            }),
          ]),
          CineUI.el("span", { className: "cm-badge", text: `#${entry.rank_position} • ${entry.algorithm}` }),
        ])
      );
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("clear-history-btn").addEventListener("click", async () => {
      await CineAPI.del("/api/profile/history");
      CineUI.announce("Viewing history cleared.");
      await loadViewingHistory();
    });
    loadViewingHistory().catch(() => {});
    loadRecHistory().catch(() => {});
  });
})();
