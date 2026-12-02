(() => {
  "use strict";

  const state = {
    currentQuote: null,
    authorQuery: "",
    selectedCategories: new Set(),
    categories: [],
    totalQuotes: 0,
    matchingQuotes: [],
    debounceTimer: null,
    copyResetTimer: null,
  };

  const els = {
    totalBadge: document.getElementById("total-badge"),
    quoteCard: document.getElementById("quote-card"),
    quoteCategories: document.getElementById("quote-categories"),
    quoteText: document.getElementById("quote-text"),
    quoteAuthor: document.getElementById("quote-author"),
    poolIndicator: document.getElementById("pool-indicator"),
    emptyState: document.getElementById("empty-state"),
    emptyResetBtn: document.getElementById("empty-reset-btn"),
    randomBtn: document.getElementById("random-btn"),
    copyBtn: document.getElementById("copy-btn"),
    authorInput: document.getElementById("author-input"),
    authorSuggestions: document.getElementById("author-suggestions"),
    clearAuthorBtn: document.getElementById("clear-author-btn"),
    categoryChips: document.getElementById("category-chips"),
    resetFiltersBtn: document.getElementById("reset-filters-btn"),
    resultsSection: document.getElementById("results-section"),
    resultsHeading: document.getElementById("results-heading"),
    resultsCount: document.getElementById("results-count"),
    resultsList: document.getElementById("results-list"),
  };

  function buildFilterParams(includeExcludeId = false) {
    const params = new URLSearchParams();
    const trimmedAuthor = state.authorQuery.trim();
    if (trimmedAuthor) {
      params.set("author", trimmedAuthor);
    }
    state.selectedCategories.forEach((category) => {
      params.append("category", category);
    });
    if (includeExcludeId && state.currentQuote) {
      params.set("exclude_id", String(state.currentQuote.id));
    }
    return params;
  }

  function hasActiveFilters() {
    return Boolean(state.authorQuery.trim()) || state.selectedCategories.size > 0;
  }

  function syncFilterControls() {
    const active = hasActiveFilters();
    els.clearAuthorBtn.hidden = !state.authorQuery.trim();
    els.resetFiltersBtn.hidden = !active;

    const chipButtons = els.categoryChips.querySelectorAll("button[data-category]");
    chipButtons.forEach((button) => {
      const cat = button.dataset.category;
      const isSelected =
        cat === "__all__"
          ? state.selectedCategories.size === 0
          : state.selectedCategories.has(cat);
      button.classList.toggle("is-active", isSelected);
      button.setAttribute("aria-pressed", String(isSelected));
    });
  }

  function renderAuthorSuggestions(authors) {
    els.authorSuggestions.textContent = "";
    authors.forEach((author) => {
      const option = document.createElement("option");
      option.value = author;
      els.authorSuggestions.appendChild(option);
    });
  }

  function renderCategoryChips() {
    els.categoryChips.textContent = "";

    const allBtn = document.createElement("button");
    allBtn.type = "button";
    allBtn.className = "chip is-active";
    allBtn.dataset.category = "__all__";
    allBtn.textContent = "All";
    const allCount = document.createElement("span");
    allCount.className = "chip-count";
    allCount.textContent = `(${state.totalQuotes})`;
    allBtn.appendChild(allCount);
    allBtn.addEventListener("click", () => {
      state.selectedCategories.clear();
      onFiltersChanged();
    });
    els.categoryChips.appendChild(allBtn);

    state.categories.forEach(({ name, count }) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "chip";
      btn.dataset.category = name;
      btn.textContent = name;

      const countSpan = document.createElement("span");
      countSpan.className = "chip-count";
      countSpan.textContent = `(${count})`;
      btn.appendChild(countSpan);

      btn.addEventListener("click", () => {
        if (state.selectedCategories.has(name)) {
          state.selectedCategories.delete(name);
        } else {
          state.selectedCategories.add(name);
        }
        onFiltersChanged();
      });

      els.categoryChips.appendChild(btn);
    });
  }

  function renderFeaturedQuote(quote, matchingCount) {
    state.currentQuote = quote;

    if (!quote) {
      els.quoteCard.hidden = true;
      els.emptyState.hidden = false;
      els.randomBtn.disabled = true;
      els.copyBtn.disabled = true;
      return;
    }

    els.quoteCard.hidden = false;
    els.emptyState.hidden = true;
    els.randomBtn.disabled = false;
    els.copyBtn.disabled = false;

    els.quoteCategories.textContent = "";
    quote.categories.forEach((category) => {
      const badge = document.createElement("span");
      badge.className = "quote-badge";
      badge.textContent = category;
      els.quoteCategories.appendChild(badge);
    });

    els.quoteText.textContent = quote.text;
    els.quoteAuthor.textContent = quote.author;

    if (hasActiveFilters()) {
      els.poolIndicator.textContent = `Quote #${quote.id} \u00B7 ${matchingCount} matching`;
    } else {
      els.poolIndicator.textContent = `Quote #${quote.id} of ${state.totalQuotes}`;
    }

    highlightSelectedResult();
  }

  function highlightSelectedResult() {
    const buttons = els.resultsList.querySelectorAll(".result-item-btn");
    buttons.forEach((button) => {
      const isCurrent =
        state.currentQuote && Number(button.dataset.quoteId) === state.currentQuote.id;
      button.classList.toggle("is-current", Boolean(isCurrent));
    });
  }

  function renderMatchingResults(quotes) {
    state.matchingQuotes = quotes;
    els.resultsList.textContent = "";

    const active = hasActiveFilters();
    els.resultsHeading.textContent = active ? "Matching Quotes" : "All Quotes";
    els.resultsCount.textContent = `${quotes.length} of ${state.totalQuotes}`;

    if (quotes.length === 0) {
      const emptyItem = document.createElement("li");
      emptyItem.textContent = "No quotes found for this combination.";
      els.resultsList.appendChild(emptyItem);
      return;
    }

    quotes.forEach((quote) => {
      const listItem = document.createElement("li");
      const button = document.createElement("button");
      button.type = "button";
      button.className = "result-item-btn";
      button.dataset.quoteId = String(quote.id);

      const textSpan = document.createElement("span");
      textSpan.className = "result-item-quote";
      textSpan.textContent = `\u201C${quote.text}\u201D`;

      const metaDiv = document.createElement("div");
      metaDiv.className = "result-item-meta";

      const authorSpan = document.createElement("span");
      authorSpan.className = "result-item-author";
      authorSpan.textContent = quote.author;

      const catsSpan = document.createElement("span");
      catsSpan.textContent = quote.categories.join(" \u00B7 ");

      metaDiv.appendChild(authorSpan);
      metaDiv.appendChild(catsSpan);
      button.appendChild(textSpan);
      button.appendChild(metaDiv);

      button.addEventListener("click", () => {
        renderFeaturedQuote(quote, state.matchingQuotes.length);
        els.quoteCard.scrollIntoView({ behavior: "smooth", block: "nearest" });
      });

      listItem.appendChild(button);
      els.resultsList.appendChild(listItem);
    });

    highlightSelectedResult();
  }

  async function fetchMatchingQuotes() {
    const params = buildFilterParams(false);
    const query = params.toString();
    const url = query ? `/api/quotes?${query}` : "/api/quotes";
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error("Failed to load matching quotes.");
    }
    return response.json();
  }

  async function drawRandomQuote() {
    els.quoteCard.classList.add("is-updating");
    try {
      const params = buildFilterParams(true);
      const query = params.toString();
      const url = query ? `/api/quotes/random?${query}` : "/api/quotes/random";
      const response = await fetch(url);
      if (response.status === 404) {
        renderFeaturedQuote(null, 0);
        return;
      }
      if (!response.ok) {
        throw new Error("Failed to fetch random quote.");
      }
      const data = await response.json();
      renderFeaturedQuote(data.quote, data.matching_count);
    } finally {
      els.quoteCard.classList.remove("is-updating");
    }
  }

  async function onFiltersChanged() {
    syncFilterControls();
    const [matchesData] = await Promise.all([fetchMatchingQuotes()]);
    renderMatchingResults(matchesData.quotes);

    const currentStillMatches =
      state.currentQuote &&
      matchesData.quotes.some((quote) => quote.id === state.currentQuote.id);

    if (matchesData.quotes.length === 0) {
      renderFeaturedQuote(null, 0);
    } else if (currentStillMatches) {
      renderFeaturedQuote(state.currentQuote, matchesData.quotes.length);
    } else {
      await drawRandomQuote();
    }
  }

  function resetAllFilters() {
    state.authorQuery = "";
    state.selectedCategories.clear();
    els.authorInput.value = "";
    onFiltersChanged();
  }

  async function copyCurrentQuote() {
    if (!state.currentQuote) {
      return;
    }
    const formatted = `"${state.currentQuote.text}" \u2014 ${state.currentQuote.author}`;
    try {
      await navigator.clipboard.writeText(formatted);
      els.copyBtn.textContent = "Copied!";
    } catch {
      els.copyBtn.textContent = "Copy failed";
    }

    if (state.copyResetTimer) {
      clearTimeout(state.copyResetTimer);
    }
    state.copyResetTimer = setTimeout(() => {
      els.copyBtn.textContent = "Copy Quote";
    }, 1500);
  }

  function bindEvents() {
    els.randomBtn.addEventListener("click", () => {
      drawRandomQuote().catch(console.error);
    });

    els.copyBtn.addEventListener("click", () => {
      copyCurrentQuote().catch(console.error);
    });

    els.authorInput.addEventListener("input", (event) => {
      state.authorQuery = event.target.value;
      clearTimeout(state.debounceTimer);
      state.debounceTimer = setTimeout(() => {
        onFiltersChanged().catch(console.error);
      }, 180);
    });

    els.clearAuthorBtn.addEventListener("click", () => {
      state.authorQuery = "";
      els.authorInput.value = "";
      els.authorInput.focus();
      onFiltersChanged().catch(console.error);
    });

    els.resetFiltersBtn.addEventListener("click", resetAllFilters);
    els.emptyResetBtn.addEventListener("click", resetAllFilters);
  }

  async function init() {
    bindEvents();

    const metadataResp = await fetch("/api/metadata");
    if (!metadataResp.ok) {
      throw new Error("Failed to load quote metadata.");
    }
    const metadata = await metadataResp.json();
    state.totalQuotes = metadata.total_quotes;
    state.categories = metadata.categories;

    els.totalBadge.textContent = `${state.totalQuotes} Quotes`;
    renderAuthorSuggestions(metadata.authors);
    renderCategoryChips();
    syncFilterControls();

    const [matchesData] = await Promise.all([
      fetchMatchingQuotes(),
      drawRandomQuote(),
    ]);
    renderMatchingResults(matchesData.quotes);
  }

  init().catch((err) => {
    console.error(err);
    els.quoteText.textContent = "Unable to load quotes right now. Please refresh.";
  });
})();
