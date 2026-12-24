/**
 * CineMatch Movie Reviews, Spoiler Toggle, Helpfulness Voting, and Reporting Controller.
 */
(function (global) {
  function renderReviewCard(review, onReload) {
    const card = CineUI.el("article", { className: "cm-review-card" });
    const header = CineUI.el("div", { className: "cm-panel-header", style: "margin-bottom:0.5rem;" }, [
      CineUI.el("strong", { text: review.title }),
      CineUI.el("span", {
        className: "cm-badge",
        text: `by ${review.username || "Member"}`,
      }),
    ]);
    card.appendChild(header);

    const bodyEl = CineUI.el("p", {
      text: review.body,
      className: review.contains_spoilers ? "cm-spoiler-blur" : "",
      style: "margin:0.4rem 0 0.8rem;color:var(--cm-text-secondary);",
    });
    if (review.contains_spoilers) {
      bodyEl.title = "Click to reveal spoiler";
      bodyEl.addEventListener("click", () => bodyEl.classList.toggle("is-revealed"));
    }
    card.appendChild(bodyEl);

    const actions = CineUI.el("div", { className: "cm-row" });
    const helpfulBtn = CineUI.el("button", {
      type: "button",
      className: "button button-small button-outline",
      text: `Helpful (${review.helpful_count || 0})`,
    });
    helpfulBtn.addEventListener("click", async () => {
      try {
        await CineAPI.post(`/api/reviews/${review.id}/vote`, { is_helpful: true });
        await onReload();
      } catch (err) {
        CineUI.announce(err.message, "error");
      }
    });

    const reportBtn = CineUI.el("button", {
      type: "button",
      className: "button button-small button-outline",
      text: "Report",
    });
    reportBtn.addEventListener("click", async () => {
      const reason = window.prompt("Reason for reporting this review (min 5 chars):");
      if (!reason) return;
      try {
        await CineAPI.post(`/api/reviews/${review.id}/report`, { reason });
        CineUI.announce("Review reported for moderator review.");
      } catch (err) {
        CineUI.announce(err.message, "error");
      }
    });

    actions.appendChild(helpfulBtn);
    actions.appendChild(reportBtn);
    card.appendChild(actions);
    return card;
  }

  async function initMovieReviews(movieId, containerId, formId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    async function load() {
      const data = await CineAPI.get(`/api/movies/${movieId}/reviews`);
      container.innerHTML = "";
      if (!data.items || !data.items.length) {
        CineUI.renderEmptyState(container, "No reviews yet", "Be the first to share your thoughts.");
        return;
      }
      data.items.forEach((rev) => container.appendChild(renderReviewCard(rev, load)));
    }

    const form = document.getElementById(formId);
    if (form) {
      form.addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
          await CineAPI.post(`/api/movies/${movieId}/reviews`, {
            title: form.querySelector('[name="title"]').value,
            body: form.querySelector('[name="body"]').value,
            contains_spoilers: Boolean(form.querySelector('[name="contains_spoilers"]')?.checked),
          });
          form.reset();
          CineUI.announce("Review published.");
          await load();
        } catch (err) {
          CineUI.announce(err.message, "error");
        }
      });
    }

    await load().catch(() => {});
  }

  global.CineReviews = { initMovieReviews };
})(window);
