const page = document.querySelector("[data-run-id]");

function setText(id, value) {
  const element = document.getElementById(id);
  if (element) {
    element.textContent = value || "Pending";
  }
}

function renderList(title, items) {
  const listItems = (items || []).map((item) => `<li>${item}</li>`).join("");
  return `
    <section class="report-section">
      <h3>${title}</h3>
      <ul>${listItems}</ul>
    </section>
  `;
}

function renderReport(result) {
  if (!result) {
    return "";
  }

  return `
    <h3>${result.title}</h3>
    <p class="muted">${result.overview}</p>
    ${renderList("Key points", result.key_points)}
    ${renderList("Risks", result.risks)}
    ${renderList("Recommendations", result.recommendations)}
    <section class="report-section">
      <h3>Conclusion</h3>
      <p class="muted">${result.conclusion}</p>
    </section>
  `;
}

async function refreshRun() {
  if (!page) {
    return;
  }

  const runId = page.dataset.runId;
  const response = await fetch(`/reports/api/${runId}`);
  const run = await response.json();

  const badge = document.getElementById("status-badge");
  badge.textContent = run.status;
  badge.className = `badge ${run.status.toLowerCase()}`;

  setText("created-at", run.created_at);
  setText("started-at", run.started_at);
  setText("finished-at", run.finished_at);

  const resultCard = document.getElementById("result-card");
  const resultContent = document.getElementById("result-content");
  if (run.result) {
    resultCard.classList.remove("hidden");
    resultContent.innerHTML = renderReport(run.result);
  }

  const errorCard = document.getElementById("error-card");
  const errorMessage = document.getElementById("error-message");
  if (run.error) {
    errorCard.classList.remove("hidden");
    errorMessage.textContent = run.error;
  }

  if (run.status === "SUCCESS" || run.status === "FAILED") {
    clearInterval(window.reportPoller);
  }
}

if (page) {
  refreshRun();
  window.reportPoller = setInterval(refreshRun, 2000);
}
