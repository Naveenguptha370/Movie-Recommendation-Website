/**
 * CineMatch UI Helpers — safe text creation, empty/loading states, and toast announcements.
 */
(function (global) {
  function el(tag, attrs = {}, children = []) {
    const node = document.createElement(tag);
    for (const [key, val] of Object.entries(attrs)) {
      if (key === "className") node.className = val;
      else if (key === "text") node.textContent = val;
      else if (key.startsWith("aria-") || key === "role" || key === "type" || key === "href") {
        node.setAttribute(key, val);
      } else {
        node[key] = val;
      }
    }
    for (const child of children) {
      if (typeof child === "string") node.appendChild(document.createTextNode(child));
      else if (child) node.appendChild(child);
    }
    return node;
  }

  function renderEmptyState(container, title, subtitle) {
    container.innerHTML = "";
    container.appendChild(
      el("div", { className: "cm-empty-state" }, [
        el("h3", { text: title }),
        el("p", { text: subtitle }),
      ])
    );
  }

  function renderSkeletons(container, count = 4) {
    container.innerHTML = "";
    for (let i = 0; i < count; i += 1) {
      container.appendChild(
        el("div", { className: "cm-skeleton", style: "height: 110px;" })
      );
    }
  }

  function announce(message, kind = "info") {
    if (global.CineA11y) global.CineA11y.announce(message);
    if (typeof global.showToast === "function") {
      global.showToast(message, kind === "error" ? "error" : "success");
    }
  }

  global.CineUI = { el, renderEmptyState, renderSkeletons, announce };
})(window);
