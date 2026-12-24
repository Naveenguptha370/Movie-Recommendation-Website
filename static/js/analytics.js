/**
 * Admin Analytics & Moderation Dashboard Controller.
 */
(function () {
  async function loadAnalytics() {
    const data = await CineAPI.get("/api/admin/analytics");
    document.getElementById("adm-movies").textContent = String(data.overview.movies || 0);
    document.getElementById("adm-users").textContent = String(data.overview.users || 0);
    document.getElementById("adm-ctr").textContent = `${data.recommendations.engagement_rate_percent || 0}%`;
    document.getElementById("adm-cache").textContent = `${data.overview.cache.hit_rate_percent || 0}%`;

    CineCharts.renderHorizontalBars(
      document.getElementById("adm-genre-bars"),
      (data.catalog.genres || []).slice(0, 10),
      "name",
      "count"
    );
    CineCharts.renderSvgBarChart(
      document.getElementById("adm-decade-chart"),
      data.catalog.decades || [],
      "decade",
      "count"
    );
  }

  async function loadReports() {
    const container = document.getElementById("adm-reports-list");
    const data = await CineAPI.get("/api/admin/moderation/reports?status=open");
    container.innerHTML = "";
    if (!data.items || !data.items.length) {
      CineUI.renderEmptyState(container, "No open reports", "Community reviews are in good standing.");
      return;
    }
    data.items.forEach((rep) => {
      const row = CineUI.el("div", { className: "cm-list-item" }, [
        CineUI.el("div", {}, [
          CineUI.el("strong", { text: rep.review_title || `Review #${rep.review_id}` }),
          CineUI.el("div", {
            text: `Reason: ${rep.reason}`,
            style: "font-size: 0.85rem; color: var(--cm-text-secondary);",
          }),
        ]),
      ]);
      const actions = CineUI.el("div", { className: "cm-row" });
      const hideBtn = CineUI.el("button", {
        type: "button",
        className: "button button-small button-primary",
        text: "Hide Review",
      });
      hideBtn.addEventListener("click", async () => {
        await CineAPI.post(`/api/admin/moderation/reports/${rep.id}`, { action: "hide_review" });
        await loadReports();
      });
      const dismissBtn = CineUI.el("button", {
        type: "button",
        className: "button button-small button-outline",
        text: "Dismiss",
      });
      dismissBtn.addEventListener("click", async () => {
        await CineAPI.post(`/api/admin/moderation/reports/${rep.id}`, { action: "dismiss" });
        await loadReports();
      });
      actions.appendChild(hideBtn);
      actions.appendChild(dismissBtn);
      row.appendChild(actions);
      container.appendChild(row);
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("clear-cache-btn").addEventListener("click", async () => {
      const res = await CineAPI.post("/api/admin/cache/clear", {});
      CineUI.announce(`Cleared ${res.cleared_entries} cached entries.`);
      await loadAnalytics();
    });

    document.getElementById("run-quality-audit-btn").addEventListener("click", async () => {
      const res = await CineAPI.get("/api/admin/quality-audit");
      document.getElementById("adm-quality-summary").textContent =
        `Coverage: ${(res.coverage * 100).toFixed(1)}% • Diversity: ${(res.avg_diversity * 100).toFixed(1)}%`;
    });

    loadAnalytics().catch(() => {});
    loadReports().catch(() => {});
  });
})();
