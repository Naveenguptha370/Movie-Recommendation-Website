/**
 * Personalized User Dashboard Controller.
 */
(function () {
  async function loadTasteProfile() {
    const data = await CineAPI.get("/api/profile/taste");
    document.getElementById("kpi-ratings").textContent = String(data.counts.ratings || 0);
    document.getElementById("kpi-watchlist").textContent = String(data.counts.watchlist || 0);
    document.getElementById("kpi-favorites").textContent = String(data.counts.favorites || 0);
    document.getElementById("kpi-hours").textContent = `${data.estimated_watch_hours || 0}h`;
    document.getElementById("avg-rating-badge").textContent = data.average_rating
      ? `Avg: ${data.average_rating} ★`
      : "Avg: —";

    CineCharts.renderHorizontalBars(
      document.getElementById("taste-genre-bars"),
      data.top_genres || [],
      "genre",
      "weight"
    );
    const distItems = Object.entries(data.rating_distribution || {}).map(([star, count]) => ({
      label: `${star}★`,
      value: count,
    }));
    CineCharts.renderSvgBarChart(document.getElementById("rating-dist-chart"), distItems);
  }

  async function loadRecommendations(algorithm) {
    const container = document.getElementById("dashboard-recs-list");
    CineUI.renderSkeletons(container, 4);
    const data = await CineAPI.get(
      `/api/v2/recommendations?limit=8&algorithm=${encodeURIComponent(algorithm)}`
    );
    container.innerHTML = "";
    if (!data.items || !data.items.length) {
      CineUI.renderEmptyState(
        container,
        "No recommendations yet",
        "Rate a few films or choose favorite genres to personalize your feed."
      );
      return;
    }

    data.items.forEach((movie) => {
      const rec = movie.recommendation || {};
      const row = CineUI.el("div", { className: "cm-list-item" });
      const info = CineUI.el("div", {}, [
        CineUI.el("a", {
          href: `/movies/${movie.id}`,
          text: `${movie.title} (${movie.year || "N/A"})`,
          style: "font-weight: 700; color: var(--cm-text-primary); text-decoration: none;",
        }),
        CineUI.el("div", {
          text: rec.explanation || "Recommended for you",
          style: "font-size: 0.88rem; color: var(--cm-text-secondary); margin-top: 0.2rem;",
        }),
      ]);

      const actions = CineUI.el("div", { className: "cm-row" });
      const saveBtn = CineUI.el("button", {
        type: "button",
        className: "button button-small button-outline",
        text: "Save",
      });
      saveBtn.addEventListener("click", async () => {
        try {
          await CineAPI.post("/api/watchlist", { movie_id: movie.id });
          await CineAPI.post("/api/recommendations/feedback", {
            movie_id: movie.id,
            action: "saved",
            algorithm: rec.algorithm || algorithm,
          });
          CineUI.announce(`Saved ${movie.title} to your watchlist.`);
          saveBtn.disabled = true;
          saveBtn.textContent = "Saved";
        } catch (err) {
          CineUI.announce(err.message, "error");
        }
      });

      const dismissBtn = CineUI.el("button", {
        type: "button",
        className: "button button-small button-outline",
        text: "Dismiss",
      });
      dismissBtn.addEventListener("click", async () => {
        try {
          await CineAPI.post("/api/recommendations/feedback", {
            movie_id: movie.id,
            action: "dismissed",
            algorithm: rec.algorithm || algorithm,
          });
          row.remove();
          CineUI.announce(`Dismissed ${movie.title}.`);
        } catch (err) {
          CineUI.announce(err.message, "error");
        }
      });

      actions.appendChild(saveBtn);
      actions.appendChild(dismissBtn);
      row.appendChild(info);
      row.appendChild(actions);
      container.appendChild(row);
    });
  }

  async function loadNotifications() {
    const container = document.getElementById("dashboard-notifications");
    const data = await CineAPI.get("/api/notifications");
    container.innerHTML = "";
    if (!data.items || !data.items.length) {
      CineUI.renderEmptyState(container, "All caught up", "No new notifications.");
      return;
    }
    data.items.forEach((n) => {
      const card = CineUI.el(
        "div",
        { className: `cm-list-item ${n.is_read ? "" : "cm-notif-unread"}` },
        [
          CineUI.el("div", {}, [
            CineUI.el("strong", { text: n.title }),
            CineUI.el("p", {
              text: n.message,
              style: "margin: 0.2rem 0 0; font-size: 0.86rem; color: var(--cm-text-secondary);",
            }),
          ]),
        ]
      );
      container.appendChild(card);
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    const algoSelect = document.getElementById("algo-select");
    algoSelect.addEventListener("change", () => loadRecommendations(algoSelect.value));
    document.getElementById("mark-all-read-btn").addEventListener("click", async () => {
      await CineAPI.post("/api/notifications/read-all", {});
      await loadNotifications();
      CineUI.announce("All notifications marked as read.");
    });

    loadTasteProfile().catch(() => {});
    loadRecommendations("hybrid").catch(() => {});
    loadNotifications().catch(() => {});
  });
})();
