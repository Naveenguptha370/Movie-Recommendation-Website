/**
 * Custom Lists and Favorites Page Controller.
 */
(function () {
  async function loadLists() {
    const container = document.getElementById("custom-lists-container");
    const data = await CineAPI.get("/api/lists");
    container.innerHTML = "";
    if (!data.items || !data.items.length) {
      CineUI.renderEmptyState(container, "No custom lists yet", "Create your first themed movie list on the right.");
      return;
    }
    data.items.forEach((lst) => {
      const row = CineUI.el("div", { className: "cm-list-item" }, [
        CineUI.el("div", {}, [
          CineUI.el("strong", { text: lst.name }),
          CineUI.el("div", {
            text: `${lst.item_count} films • ${lst.is_public ? "Public" : "Private"}`,
            style: "font-size: 0.85rem; color: var(--cm-text-secondary);",
          }),
        ]),
      ]);
      const delBtn = CineUI.el("button", {
        type: "button",
        className: "button button-small button-outline",
        text: "Delete",
      });
      delBtn.addEventListener("click", async () => {
        await CineAPI.del(`/api/lists/${lst.id}`);
        CineUI.announce(`Deleted list ${lst.name}.`);
        await loadLists();
      });
      row.appendChild(delBtn);
      container.appendChild(row);
    });
  }

  async function loadFavorites() {
    const container = document.getElementById("favorites-container");
    const data = await CineAPI.get("/api/favorites");
    container.innerHTML = "";
    if (!data.items || !data.items.length) {
      CineUI.renderEmptyState(container, "No favorites yet", "Mark movies as favorites from any movie detail page.");
      return;
    }
    data.items.forEach((entry) => {
      const m = entry.movie;
      const row = CineUI.el("div", { className: "cm-list-item" }, [
        CineUI.el("a", {
          href: `/movies/${m.id}`,
          text: `${m.title} (${m.year || "N/A"})`,
          style: "font-weight: 600; color: var(--cm-text-primary); text-decoration: none;",
        }),
      ]);
      const rmBtn = CineUI.el("button", {
        type: "button",
        className: "button button-small button-outline",
        text: "Remove",
      });
      rmBtn.addEventListener("click", async () => {
        await CineAPI.del(`/api/favorites/${m.id}`);
        CineUI.announce(`Removed ${m.title} from favorites.`);
        await loadFavorites();
      });
      row.appendChild(rmBtn);
      container.appendChild(row);
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("create-list-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        await CineAPI.post("/api/lists", {
          name: document.getElementById("list-name").value,
          description: document.getElementById("list-desc").value,
          is_public: document.getElementById("list-public").checked,
        });
        e.target.reset();
        CineUI.announce("Custom list created.");
        await loadLists();
      } catch (err) {
        CineUI.announce(err.message, "error");
      }
    });

    loadLists().catch(() => {});
    loadFavorites().catch(() => {});
  });
})();
