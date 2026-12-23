(() => {
  const { api, toast, makeNode } = window.CineMatch;

  function emptyState(icon, title, message, linkText, linkHref) {
    const state = makeNode("div", "empty-state");
    const iconNode = makeNode("i", `fa-solid ${icon}`);
    iconNode.setAttribute("aria-hidden", "true");
    state.append(iconNode, makeNode("h3", "", title), makeNode("p", "", message));
    if (linkText && linkHref) {
      const link = makeNode("a", "button button-outline", linkText);
      link.href = linkHref;
      state.append(link);
    }
    return state;
  }

  function renderMovieCard(movie, watchlistId = null) {
    const card = makeNode("article", "movie-card");
    const posterWrap = makeNode("div", "movie-poster-wrap");
    const posterFallback = makeNode("div", "poster-fallback", movie.title);
    const image = makeNode("img", "movie-poster");
    image.alt = `${movie.title} poster`;
    image.loading = "lazy";
    const posterUrl = safeUrl(movie.poster_url);
    if (posterUrl) {
      image.src = posterUrl;
      image.addEventListener("error", () => {
        image.remove();
        posterFallback.hidden = false;
      }, { once: true });
      posterFallback.hidden = true;
    }
    const link = makeNode("a", "movie-poster-link");
    link.href = `/movies/${movie.id}`;
    link.setAttribute("aria-label", `View ${movie.title} details`);
    link.append(image, posterFallback);
    const rating = makeNode("span", "poster-rating");
    const star = makeNode("i", "fa-solid fa-star");
    rating.append(star, document.createTextNode(` ${Number(movie.rating || 0).toFixed(1)}`));
    const save = makeNode("button", `card-save${watchlistId ? " is-saved" : ""}`);
    save.type = "button";
    save.setAttribute("aria-label", watchlistId ? `Remove ${movie.title} from watchlist` : `Add ${movie.title} to watchlist`);
    save.title = watchlistId ? "Remove from watchlist" : "Add to watchlist";
    save.innerHTML = watchlistId
      ? '<i class="fa-solid fa-bookmark"></i>'
      : '<i class="fa-regular fa-bookmark"></i>';
    save.addEventListener("click", async (event) => {
      event.preventDefault();
      event.stopPropagation();
      save.disabled = true;
      try {
        if (watchlistId) {
          await api(`/api/watchlist/${watchlistId}`, { method: "DELETE" });
          toast("Removed from your watchlist.");
        } else {
          await api("/api/watchlist", {
            method: "POST",
            body: JSON.stringify({ movie_id: movie.id }),
          });
          toast("Added to your watchlist.");
        }
        await loadGrid(card.closest("[data-movie-grid]"));
      } catch (error) {
        toast(error.message, "error");
        save.disabled = false;
      }
    });
    posterWrap.append(link, rating, save);

    const info = makeNode("div", "movie-card-info");
    const title = makeNode("a", "movie-card-title", movie.title);
    title.href = `/movies/${movie.id}`;
    const meta = makeNode("div", "movie-card-meta");
    const genre = makeNode("span", "movie-card-genres", (movie.genre || []).slice(0, 2).join(" · ") || "Feature film");
    const year = makeNode("span", "", movie.year || "—");
    meta.append(genre, year);
    info.append(title, meta);
    card.append(posterWrap, info);
    return card;
  }

  async function loadGrid(grid, page = 1) {
    if (!grid) return;
    const feed = grid.dataset.feed;
    try {
      let movies = [];
      let watchlistIds = [];
      let total = null;
      let pages = 1;
      if (feed === "trending" || feed === "top-rated") {
        const result = await api(feed === "trending" ? "/api/trending" : "/api/top-rated");
        movies = result.items || [];
      } else if (feed === "watchlist") {
        const result = await api("/api/watchlist");
        movies = result.items || [];
        watchlistIds = result.watchlist_ids || [];
      } else if (feed === "catalog") {
        const params = new URLSearchParams();
        const search = grid._search ?? new URLSearchParams(window.location.search).get("q") ?? "";
        const genre = grid._genre ?? "";
        const year = grid._year ?? "";
        const sort = grid._sort || grid.dataset.initialSort || "popularity";
        if (search) params.set("q", search);
        if (genre) params.set("genre", genre);
        if (year) params.set("year", year);
        params.set("sort", sort);
        params.set("page", page);
        params.set("per_page", "12");
        const result = await api(`/api/movies?${params}`);
        movies = result.items || [];
        total = result.total;
        pages = result.pages;
        grid._page = result.page;
        updateCatalogSummary(grid, total, search, genre, year);
        renderPagination(grid, pages);
      } else {
        return;
      }

      const count = grid.dataset.limit ? Number(grid.dataset.limit) : movies.length;
      grid.replaceChildren();
      movies.slice(0, count).forEach((movie, index) => {
        const entryId = watchlistIds[index] ?? null;
        grid.append(renderMovieCard(movie, entryId));
      });
      if (!movies.length) {
        grid.append(
          emptyState(
            feed === "watchlist" ? "fa-bookmark" : "fa-film",
            feed === "watchlist" ? "Your watchlist is ready for a first pick." : "No movies found just yet.",
            feed === "watchlist"
              ? "Browse the collection and save a film for later."
              : "Try a different search or remove one of your filters.",
            feed === "watchlist" ? "Explore movies" : "Clear filters",
            feed === "watchlist" ? "/discover" : "/discover",
          ),
        );
      }
    } catch (error) {
      grid.replaceChildren(
        emptyState("fa-triangle-exclamation", "We couldn't load these movies.", error.message, "Try again", window.location.pathname),
      );
    }
  }

  function updateCatalogSummary(grid, total, search, genre, year) {
    const summary = document.querySelector("[data-catalog-count]");
    if (!summary) return;
    const filters = [genre, year, search ? `“${search}”` : ""].filter(Boolean);
    summary.textContent = `${total} ${total === 1 ? "movie" : "movies"}${filters.length ? ` matching ${filters.join(" · ")}` : " in the collection"}`;
  }

  function renderPagination(grid, pages) {
    const container = document.querySelector("[data-pagination]");
    if (!container) return;
    container.replaceChildren();
    if (pages <= 1) return;
    const current = grid._page || 1;
    const addButton = (label, page, selected = false) => {
      const button = makeNode("button", `page-button${selected ? " current" : ""}`, label);
      button.type = "button";
      button.setAttribute("aria-label", `Page ${page}`);
      if (selected) button.setAttribute("aria-current", "page");
      button.addEventListener("click", () => {
        grid.scrollIntoView({ behavior: "smooth", block: "start" });
        loadGrid(grid, page);
      });
      container.append(button);
    };
    if (current > 1) addButton("‹", current - 1);
    const start = Math.max(1, current - 2);
    const end = Math.min(pages, current + 2);
    for (let index = start; index <= end; index += 1) {
      addButton(String(index), index, index === current);
    }
    if (current < pages) addButton("›", current + 1);
  }

  function setupCatalog(grid) {
    const search = document.querySelector("[data-catalog-search]");
    const genre = document.querySelector("[data-filter-genre]");
    const year = document.querySelector("[data-filter-year]");
    const sort = document.querySelector("[data-filter-sort]");
    const params = new URLSearchParams(window.location.search);
    grid._search = params.get("q") || "";
    grid._genre = params.get("genre") || "";
    grid._year = params.get("year") || "";
    grid._sort = grid.dataset.initialSort || params.get("sort") || "popularity";
    if (search) search.value = grid._search;
    if (genre) genre.value = grid._genre;
    if (year) year.value = grid._year;
    if (sort) sort.value = grid._sort;
    let timer;
    const refresh = () => {
      window.clearTimeout(timer);
      timer = window.setTimeout(() => loadGrid(grid, 1), 220);
    };
    search?.addEventListener("input", () => {
      grid._search = search.value.trim();
      refresh();
    });
    genre?.addEventListener("change", () => {
      grid._genre = genre.value;
      refresh();
    });
    year?.addEventListener("input", () => {
      grid._year = year.value;
      refresh();
    });
    sort?.addEventListener("change", () => {
      grid._sort = sort.value;
      refresh();
    });
    document.querySelectorAll("[data-genre-chip]").forEach((chip) => {
      chip.addEventListener("click", () => {
        grid._genre = chip.dataset.genreChip;
        if (genre) genre.value = grid._genre;
        document.querySelectorAll("[data-genre-chip]").forEach((item) => item.classList.toggle("active", item === chip));
        loadGrid(grid, 1);
      });
    });
    loadGrid(grid, 1);
  }

  function addButton(parent, className, label, iconClass, handler) {
    const button = makeNode("button", className);
    button.type = "button";
    button.append(makeNode("i", iconClass), document.createTextNode(` ${label}`));
    button.addEventListener("click", handler);
    parent.append(button);
    return button;
  }

  function safeUrl(url) {
    try {
      const parsed = new URL(url);
      return ["http:", "https:"].includes(parsed.protocol) ? parsed.href : "";
    } catch {
      return "";
    }
  }

  async function loadDetails(root) {
    const movieId = root.dataset.movieId;
    try {
      const { movie } = await api(`/api/movies/${movieId}`);
      root.replaceChildren();
      const hero = makeNode("section", "detail-backdrop");
      const backdropUrl = safeUrl(movie.backdrop_url);
      if (backdropUrl) {
        const backdrop = makeNode("img", "detail-backdrop-image");
        backdrop.src = backdropUrl;
        backdrop.alt = "";
        backdrop.addEventListener("error", () => backdrop.remove(), { once: true });
        hero.append(backdrop);
      }
      const copy = makeNode("div", "detail-hero-copy");
      copy.append(makeNode("span", "eyebrow", (movie.genre || []).slice(0, 2).join(" · ") || "CineMatch pick"));
      copy.append(makeNode("h1", "", movie.title));
      const meta = makeNode("div", "detail-meta");
      const rating = makeNode("span");
      rating.append(makeNode("i", "fa-solid fa-star"), document.createTextNode(` ${Number(movie.rating || 0).toFixed(1)} / 10`));
      meta.append(rating);
      if (movie.year) meta.append(makeNode("span", "", String(movie.year)));
      if (movie.runtime) meta.append(makeNode("span", "", `${movie.runtime} min`));
      if (movie.average_user_rating !== null) {
        meta.append(makeNode("span", "", `CineMatch ${Number(movie.average_user_rating).toFixed(1)} ★ (${movie.rating_count})`));
      }
      copy.append(meta, makeNode("p", "", movie.overview || "No overview is available for this movie yet."));
      const actions = makeNode("div", "detail-actions");
      addButton(actions, "button button-primary", "Add to watchlist", "fa-solid fa-bookmark", async (event) => {
        const button = event.currentTarget;
        button.disabled = true;
        try {
          await api("/api/watchlist", { method: "POST", body: JSON.stringify({ movie_id: movie.id }) });
          toast("Added to your watchlist.");
        } catch (error) {
          toast(error.message, "error");
        } finally {
          button.disabled = false;
        }
      });
      const trailer = safeUrl(movie.trailer_url);
      if (trailer) {
        const trailerLink = makeNode("a", "button button-outline");
        trailerLink.href = trailer;
        trailerLink.target = "_blank";
        trailerLink.rel = "noopener noreferrer";
        trailerLink.append(makeNode("i", "fa-solid fa-play"), document.createTextNode(" Watch trailer"));
        actions.append(trailerLink);
      }
      copy.append(actions);
      hero.append(copy);
      root.append(hero);

      const body = makeNode("div", "detail-body");
      const story = makeNode("div");
      story.append(makeNode("h2", "", "The story"));
      story.append(makeNode("p", "detail-overview", movie.overview || "An overview for this title is not available yet."));
      const ratingBlock = makeNode("div", "rating-panel");
      ratingBlock.append(makeNode("h2", "", "Your rating"));
      const stars = makeNode("div", "star-rating");
      stars.setAttribute("role", "group");
      stars.setAttribute("aria-label", "Rate this movie from one to five stars");
      for (let value = 1; value <= 5; value += 1) {
        const star = makeNode("button", movie.user_rating >= value ? "selected" : "");
        star.type = "button";
        star.innerHTML = '<i class="fa-solid fa-star"></i>';
        star.setAttribute("aria-label", `${value} ${value === 1 ? "star" : "stars"}`);
        star.addEventListener("click", async () => {
          try {
            await api("/api/ratings", {
              method: "POST",
              body: JSON.stringify({ movie_id: movie.id, rating: value }),
            });
            toast("Your rating has been saved.");
            stars.querySelectorAll("button").forEach((item, index) => item.classList.toggle("selected", index < value));
          } catch (error) {
            toast(error.message, "error");
          }
        });
        stars.append(star);
      }
      ratingBlock.append(stars);
      story.append(ratingBlock);
      const facts = makeNode("aside", "detail-facts");
      [
        ["Release date", movie.release_date || "Not available"],
        ["Runtime", movie.runtime ? `${movie.runtime} minutes` : "Not available"],
        ["Director", movie.director || "Not available"],
        ["Genres", (movie.genre || []).join(", ") || "Not available"],
        ["Cast", (movie.cast || []).join(", ") || "Not available"],
        ["Community rating", movie.average_user_rating === null ? "No ratings yet" : `${Number(movie.average_user_rating).toFixed(1)} / 5 · ${movie.rating_count} ratings`],
      ].forEach(([label, value]) => {
        const fact = makeNode("div", "detail-fact");
        fact.append(makeNode("span", "", label), makeNode("strong", "", value));
        facts.append(fact);
      });
      body.append(story, facts);
      root.append(body);

      const genreName = (movie.genre || [])[0];
      if (genreName) {
        const related = await api(`/api/movies?genre=${encodeURIComponent(genreName)}&per_page=5&sort=rating`);
        const similar = (related.items || []).filter((item) => item.id !== movie.id);
        if (similar.length) {
          const section = makeNode("section", "similar-section");
          const heading = makeNode("div", "section-heading");
          heading.append(makeNode("div", "", ""));
          heading.firstChild.append(makeNode("span", "eyebrow", "A similar kind of story"), makeNode("h2", "", "You might also like"));
          section.append(heading);
          const grid = makeNode("div", "movie-grid");
          similar.slice(0, 4).forEach((item) => grid.append(renderMovieCard(item)));
          section.append(grid);
          root.append(section);
        }
      }
    } catch (error) {
      root.replaceChildren(emptyState("fa-film", "Movie details unavailable.", error.message, "Back to discovery", "/discover"));
    }
  }

  document.querySelectorAll("[data-movie-grid]").forEach((grid) => {
    if (grid.dataset.feed === "catalog") setupCatalog(grid);
    else if (grid.dataset.feed !== "recommendations") loadGrid(grid);
  });
  const detail = document.querySelector("[data-movie-detail]");
  if (detail) loadDetails(detail);

  window.CineMatchCards = { renderMovieCard, emptyState, loadGrid };
})();
