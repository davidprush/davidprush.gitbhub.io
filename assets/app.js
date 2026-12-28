(() => {
  // Progressive enhancement: keep version badges synced with data/projects.json when fetched over HTTP.
  fetch("data/projects.json")
    .then((res) => (res.ok ? res.json() : null))
    .then((data) => {
      if (!data || !Array.isArray(data.suite)) return;
      for (const app of data.suite) {
        const el = document.querySelector(`[data-ver="${app.slug}"]`);
        if (el) {
          el.textContent = app.badge || app.version;
          if (app.prerelease && app.version) {
            el.setAttribute("title", `Prerelease ${app.version}`);
          }
        }
      }
    })
    .catch(() => {
      // Static HTML already contains the verified versions.
    });
})();
