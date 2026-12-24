/**
 * CineMatch Pure-SVG Charting Library (Zero External Dependencies).
 */
(function (global) {
  const SVG_NS = "http://www.w3.org/2000/svg";

  function svgEl(tag, attrs = {}) {
    const node = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      node.setAttribute(k, String(v));
    }
    return node;
  }

  function renderHorizontalBars(container, items, labelKey = "label", valueKey = "value") {
    container.innerHTML = "";
    if (!items || !items.length) {
      container.textContent = "No data available yet.";
      return;
    }
    const maxVal = Math.max(...items.map((item) => Number(item[valueKey]) || 0), 1);
    items.forEach((item) => {
      const val = Number(item[valueKey]) || 0;
      const pct = Math.max(4, Math.round((val / maxVal) * 100));
      const row = document.createElement("div");
      row.className = "cm-bar-row";

      const lbl = document.createElement("span");
      lbl.textContent = String(item[labelKey]);
      const track = document.createElement("div");
      track.className = "cm-bar-track";
      const fill = document.createElement("div");
      fill.className = "cm-bar-fill";
      fill.style.width = `${pct}%`;
      track.appendChild(fill);

      const num = document.createElement("span");
      num.textContent = String(val);
      num.style.textAlign = "right";
      num.style.color = "var(--cm-text-secondary)";

      row.appendChild(lbl);
      row.appendChild(track);
      row.appendChild(num);
      container.appendChild(row);
    });
  }

  function renderSvgBarChart(container, items, labelKey = "label", valueKey = "value") {
    container.innerHTML = "";
    if (!items || !items.length) {
      container.textContent = "No chart data available.";
      return;
    }
    const width = 480;
    const height = 210;
    const padBottom = 34;
    const padTop = 18;
    const maxVal = Math.max(...items.map((i) => Number(i[valueKey]) || 0), 1);
    const barSlot = (width - 24) / items.length;
    const barW = Math.max(14, barSlot * 0.62);

    const svg = svgEl("svg", {
      viewBox: `0 0 ${width} ${height}`,
      width: "100%",
      height: "210",
      role: "img",
      "aria-label": "Distribution bar chart",
    });

    items.forEach((item, idx) => {
      const val = Number(item[valueKey]) || 0;
      const usableH = height - padBottom - padTop;
      const barH = Math.max(2, (val / maxVal) * usableH);
      const x = 12 + idx * barSlot + (barSlot - barW) / 2;
      const y = height - padBottom - barH;

      svg.appendChild(
        svgEl("rect", {
          x: x.toFixed(1),
          y: y.toFixed(1),
          width: barW.toFixed(1),
          height: barH.toFixed(1),
          rx: "4",
          fill: "#e50914",
        })
      );

      const valText = svgEl("text", {
        x: (x + barW / 2).toFixed(1),
        y: (y - 5).toFixed(1),
        "text-anchor": "middle",
        fill: "#b4b6c4",
        "font-size": "11",
      });
      valText.textContent = String(val);
      svg.appendChild(valText);

      const lblText = svgEl("text", {
        x: (x + barW / 2).toFixed(1),
        y: String(height - 12),
        "text-anchor": "middle",
        fill: "#b4b6c4",
        "font-size": "11",
      });
      lblText.textContent = String(item[labelKey]).slice(0, 8);
      svg.appendChild(lblText);
    });

    container.appendChild(svg);
  }

  global.CineCharts = { renderHorizontalBars, renderSvgBarChart };
})(window);
