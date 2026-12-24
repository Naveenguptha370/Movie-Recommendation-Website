/**
 * Curated Editorial Collections Page Controller.
 */
(function () {
  document.addEventListener("DOMContentLoaded", async () => {
    const container = document.getElementById("collections-grid");
    CineUI.renderSkeletons(container, 3);
    try {
      const data = await CineAPI.get("/api/collections");
      container.innerHTML = "";
      (data.items || []).forEach((col) => {
        const card = CineUI.el("article", {
          className: "cm-collection-card",
          style: `border-left-color: ${col.accent_color || "#e50914"};`,
        });
        card.appendChild(CineUI.el("h2", { text: col.title, style: "margin: 0 0 0.4rem;" }));
        card.appendChild(
          CineUI.el("p", {
            text: col.description,
            style: "color: var(--cm-text-secondary); margin: 0 0 1rem;",
          })
        );
        const chips = CineUI.el("div", { className: "cm-row" });
        (col.movies || []).forEach((m) => {
          chips.appendChild(
            CineUI.el("a", {
              href: `/movies/${m.id}`,
              className: "cm-badge",
              text: `${m.title} (${m.rating})`,
              style: "text-decoration: none;",
            })
          );
        });
        card.appendChild(chips);
        container.appendChild(card);
      });
    } catch (err) {
      CineUI.renderEmptyState(container, "Unable to load collections", err.message);
    }
  });
})();
