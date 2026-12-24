/**
 * CineMatch Accessibility Utilities — ARIA live announcements, keyboard tabs, and spoiler toggles.
 */
(function (global) {
  function ensureLiveRegion() {
    let region = document.getElementById("cm-aria-live");
    if (!region) {
      region = document.createElement("div");
      region.id = "cm-aria-live";
      region.className = "cm-sr-only";
      region.setAttribute("aria-live", "polite");
      region.setAttribute("aria-atomic", "true");
      document.body.appendChild(region);
    }
    return region;
  }

  function announce(message) {
    const region = ensureLiveRegion();
    region.textContent = "";
    window.setTimeout(() => {
      region.textContent = String(message || "");
    }, 30);
  }

  function initTabs(tablistSelector) {
    document.querySelectorAll(tablistSelector).forEach((tablist) => {
      const tabs = Array.from(tablist.querySelectorAll('[role="tab"]'));
      tabs.forEach((tab, index) => {
        tab.addEventListener("keydown", (event) => {
          if (event.key === "ArrowRight") {
            tabs[(index + 1) % tabs.length].focus();
          } else if (event.key === "ArrowLeft") {
            tabs[(index - 1 + tabs.length) % tabs.length].focus();
          }
        });
      });
    });
  }

  global.CineA11y = { announce, initTabs };
})(window);
