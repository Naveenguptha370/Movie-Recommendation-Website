/**
 * CineMatch Accessible Search Autocomplete Widget.
 */
(function (global) {
  function attachAutocomplete(inputSelector) {
    const input = document.querySelector(inputSelector);
    if (!input) return;

    const parent = input.parentElement;
    if (!parent) return;
    parent.style.position = "relative";

    const list = document.createElement("ul");
    list.setAttribute("role", "listbox");
    list.className = "cm-autocomplete-list";
    list.style.cssText =
      "position:absolute;top:100%;left:0;right:0;z-index:200;margin:4px 0 0;padding:4px 0;" +
      "list-style:none;background:#14141c;border:1px solid rgba(255,255,255,0.14);" +
      "border-radius:10px;box-shadow:0 12px 30px rgba(0,0,0,0.5);display:none;max-height:320px;overflow:auto;";
    parent.appendChild(list);

    input.setAttribute("role", "combobox");
    input.setAttribute("aria-autocomplete", "list");
    input.setAttribute("aria-expanded", "false");

    let timer = null;
    let activeIdx = -1;

    function closeList() {
      list.style.display = "none";
      list.innerHTML = "";
      activeIdx = -1;
      input.setAttribute("aria-expanded", "false");
    }

    function renderItems(items) {
      list.innerHTML = "";
      activeIdx = -1;
      if (!items || !items.length) {
        closeList();
        return;
      }
      items.forEach((item) => {
        const li = document.createElement("li");
        li.setAttribute("role", "option");
        li.style.cssText =
          "padding:8px 12px;cursor:pointer;display:flex;justify-content:space-between;gap:8px;font-size:0.9rem;";
        const titleSpan = document.createElement("span");
        titleSpan.textContent = `${item.title}${item.year ? ` (${item.year})` : ""}`;
        const ratingSpan = document.createElement("span");
        ratingSpan.textContent = item.rating ? `★ ${item.rating}` : "";
        ratingSpan.style.color = "#f5c518";
        li.appendChild(titleSpan);
        li.appendChild(ratingSpan);
        li.addEventListener("mousedown", (e) => {
          e.preventDefault();
          window.location.href = `/movies/${item.id}`;
        });
        list.appendChild(li);
      });
      list.style.display = "block";
      input.setAttribute("aria-expanded", "true");
    }

    input.addEventListener("input", () => {
      const q = input.value.trim();
      window.clearTimeout(timer);
      if (q.length < 2) {
        closeList();
        return;
      }
      timer = window.setTimeout(async () => {
        try {
          const data = await CineAPI.get(`/api/autocomplete?q=${encodeURIComponent(q)}&limit=7`);
          renderItems(data.items || []);
        } catch (_err) {
          closeList();
        }
      }, 220);
    });

    input.addEventListener("keydown", (e) => {
      const options = Array.from(list.querySelectorAll('[role="option"]'));
      if (!options.length) return;
      if (e.key === "ArrowDown") {
        e.preventDefault();
        activeIdx = (activeIdx + 1) % options.length;
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        activeIdx = (activeIdx - 1 + options.length) % options.length;
      } else if (e.key === "Escape") {
        closeList();
        return;
      } else if (e.key === "Enter" && activeIdx >= 0) {
        e.preventDefault();
        options[activeIdx].dispatchEvent(new MouseEvent("mousedown"));
        return;
      }
      options.forEach((opt, i) => {
        opt.style.background = i === activeIdx ? "rgba(229,9,20,0.22)" : "transparent";
      });
    });

    input.addEventListener("blur", () => window.setTimeout(closeList, 150));
  }

  document.addEventListener("DOMContentLoaded", () => {
    attachAutocomplete('.nav-search input[name="q"]');
  });

  global.CineAutocomplete = { attachAutocomplete };
})(window);
