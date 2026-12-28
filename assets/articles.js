/* davidprush.com — Progressive Articles Enhancements
 * Zero-JS fallback: all links, pagination, tags, archives, and <details> TOC work natively.
 */
(function () {
  "use strict";

  /* 1. Code block 1-click Copy */
  document.querySelectorAll("[data-copy-code]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var wrap = btn.closest(".code-block");
      var codeEl = wrap ? wrap.querySelector("pre code") : null;
      if (!codeEl) return;
      var text = codeEl.innerText || codeEl.textContent || "";
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () {
          var prev = btn.textContent;
          btn.textContent = "Copied";
          setTimeout(function () { btn.textContent = prev; }, 1500);
        });
      }
    });
  });

  /* 2. Reader TOC active highlight & reading progress */
  var prose = document.querySelector(".prose");
  var tocLinks = Array.prototype.slice.call(document.querySelectorAll(".toc-list a[href^='#']"));
  var progressFill = document.querySelector("[data-progress-fill]");
  var progressLabel = document.querySelector("[data-progress-label]");

  if (prose && (tocLinks.length || progressFill)) {
    var headings = tocLinks
      .map(function (a) {
        var id = a.getAttribute("href").slice(1);
        return { link: a, el: document.getElementById(id) };
      })
      .filter(function (item) { return Boolean(item.el); });

    function updateProgress() {
      if (!progressFill || !progressLabel) return;
      var rect = prose.getBoundingClientRect();
      var total = Math.max(1, prose.offsetHeight - window.innerHeight * 0.6);
      var scrolled = Math.max(0, -rect.top + window.innerHeight * 0.2);
      var pct = Math.max(0, Math.min(100, Math.round((scrolled / total) * 100)));
      progressFill.style.width = pct + "%";
      progressLabel.textContent = pct + "% read";
    }

    function updateActiveToc() {
      if (!headings.length) return;
      var active = headings[0];
      for (var i = 0; i < headings.length; i++) {
        if (headings[i].el.getBoundingClientRect().top <= 120) {
          active = headings[i];
        }
      }
      headings.forEach(function (h) {
        h.link.classList.toggle("is-active", h === active);
      });
    }

    window.addEventListener("scroll", function () {
      updateProgress();
      updateActiveToc();
    }, { passive: true });
    updateProgress();
    updateActiveToc();
  }

  /* 3. Index instant search & sort (lazy-loads /articles/search-index.json) */
  var searchInput = document.querySelector("[data-article-search]");
  var sortBtns = Array.prototype.slice.call(document.querySelectorAll("[data-article-sort]"));
  var staticContainer = document.querySelector("[data-static-articles]");
  var dynamicGrid = document.querySelector("[data-search-results]");
  var statusBanner = document.querySelector("[data-search-status]");
  var statusText = document.querySelector("[data-search-status-text]");
  var clearBtn = document.querySelector("[data-search-clear]");

  if (!searchInput || !staticContainer || !dynamicGrid) return;

  var indexCache = null;
  var currentSort = "newest";

  function loadIndex() {
    if (indexCache) return Promise.resolve(indexCache);
    return fetch("/articles/search-index.json", { credentials: "same-origin" })
      .then(function (res) { return res.ok ? res.json() : []; })
      .then(function (data) {
        indexCache = Array.isArray(data) ? data : [];
        return indexCache;
      })
      .catch(function () { return []; });
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function renderCard(item) {
    var coverHtml = item.cover
      ? '<div class="article-card-cover"><img src="' + escapeHtml(item.cover) + '" alt="" loading="lazy" decoding="async"></div>'
      : "";
    var tagsHtml = (item.tags || []).slice(0, 4).map(function (t) {
      return '<span class="tag-chip">#' + escapeHtml(t) + "</span>";
    }).join("");
    return (
      '<a class="article-card" href="' + escapeHtml(item.url) + '">' +
        coverHtml +
        '<div class="article-card-body">' +
          '<div class="article-card-meta">' +
            "<span>" + escapeHtml(item.date_display) + "</span>" +
            '<span class="amber">' + escapeHtml(item.reading_time) + " min · " + escapeHtml(item.word_count) + " words</span>" +
          "</div>" +
          '<h3 class="article-card-title">' + escapeHtml(item.title) + "</h3>" +
          '<p class="article-card-summary">' + escapeHtml(item.summary) + "</p>" +
          '<div class="tag-list">' + tagsHtml + "</div>" +
        "</div>" +
      "</a>"
    );
  }

  function applyFilterAndSort() {
    var q = (searchInput.value || "").trim().toLowerCase();
    var isDefault = !q && currentSort === "newest";
    if (isDefault) {
      staticContainer.hidden = false;
      dynamicGrid.hidden = true;
      dynamicGrid.innerHTML = "";
      if (statusBanner) statusBanner.hidden = true;
      return;
    }

    loadIndex().then(function (items) {
      var filtered = items.filter(function (it) {
        if (!q) return true;
        var hay = [it.title, it.summary, (it.tags || []).join(" "), it.series || "", it.excerpt || ""].join(" ").toLowerCase();
        return hay.indexOf(q) !== -1;
      });

      filtered.sort(function (a, b) {
        if (currentSort === "oldest") return String(a.date).localeCompare(String(b.date));
        if (currentSort === "reading") return (b.reading_time || 0) - (a.reading_time || 0);
        return String(b.date).localeCompare(String(a.date));
      });

      staticContainer.hidden = true;
      dynamicGrid.hidden = false;
      if (statusBanner && statusText) {
        statusBanner.hidden = false;
        statusText.textContent = filtered.length + " article" + (filtered.length === 1 ? "" : "s") +
          (q ? ' matching "' + searchInput.value.trim() + '"' : " sorted by " + currentSort);
      }

      if (!filtered.length) {
        dynamicGrid.innerHTML = '<div class="empty-state" style="grid-column:1/-1;grid-template-columns:1fr;padding:28px"><div><h2 style="font-size:28px">No matching articles</h2><p>Try a different keyword, tag, or clear the search filter.</p></div></div>';
        return;
      }
      dynamicGrid.innerHTML = filtered.map(renderCard).join("");
    });
  }

  searchInput.addEventListener("focus", loadIndex, { once: true });
  searchInput.addEventListener("input", applyFilterAndSort);

  sortBtns.forEach(function (btn) {
    btn.addEventListener("click", function () {
      currentSort = btn.getAttribute("data-article-sort") || "newest";
      sortBtns.forEach(function (b) {
        b.setAttribute("aria-pressed", b === btn ? "true" : "false");
      });
      applyFilterAndSort();
    });
  });

  if (clearBtn) {
    clearBtn.addEventListener("click", function () {
      searchInput.value = "";
      currentSort = "newest";
      sortBtns.forEach(function (b) {
        b.setAttribute("aria-pressed", b.getAttribute("data-article-sort") === "newest" ? "true" : "false");
      });
      applyFilterAndSort();
    });
  }

  document.addEventListener("keydown", function (e) {
    if (e.key === "/" && document.activeElement !== searchInput && !/INPUT|TEXTAREA|SELECT/.test((document.activeElement && document.activeElement.tagName) || "")) {
      e.preventDefault();
      searchInput.focus();
    } else if (e.key === "Escape" && document.activeElement === searchInput) {
      searchInput.blur();
    }
  });
})();
