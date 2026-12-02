"use strict";

const form = document.querySelector("#audit-form");
const button = document.querySelector("#submit-button");
const buttonLabel = document.querySelector("#button-label");
const statusBox = document.querySelector("#status");
const results = document.querySelector("#results");

const stateLabels = {
  verified: "Vérifié",
  failed: "Échec",
  not_evaluable: "Non évalué",
};

function showStatus(message, isError = false) {
  statusBox.hidden = false;
  statusBox.classList.toggle("error", isError);
  statusBox.textContent = message;
}

function addCell(row, value, className = "") {
  const cell = document.createElement("td");
  cell.textContent = value;
  if (className) cell.className = className;
  row.append(cell);
  return cell;
}

function renderReport(data, outputDir) {
  const report = data.report;
  const level = document.querySelector("#level-badge");
  level.textContent = `${report.level} — ${report.level_label}`;
  level.className = `level-badge ${String(report.level).toLowerCase()}`;

  const score = report.indicative_score;
  const coverage = report.coverage;
  document.querySelector("#score").textContent =
    score === null || coverage === null ? "Non disponible" : `${Math.round(score)}/100`;
  document.querySelector("#coverage").textContent =
    coverage === null ? "Couverture non disponible" : `Couverture : ${Math.round(coverage * 100)} %`;
  document.querySelector("#target-result").textContent = report.target.input;
  document.querySelector("#commit").textContent =
    `Commit / empreinte : ${report.target.commit_or_hash || "non disponible"}`;

  const body = document.querySelector("#criteria");
  body.replaceChildren();
  for (const criterion of report.criteria) {
    const row = document.createElement("tr");
    addCell(row, criterion.id);
    const stateCell = addCell(row, "");
    const state = document.createElement("span");
    state.className = `state ${criterion.status}`;
    state.textContent = stateLabels[criterion.status] || criterion.status;
    stateCell.append(state);
    addCell(row, `${Number(criterion.points).toFixed(1)}/${criterion.weight}`);
    const evidence = addCell(row, "");
    evidence.textContent = criterion.reason && criterion.reason !== criterion.evidence
      ? `${criterion.evidence} — ${criterion.reason}`
      : criterion.evidence;
    body.append(row);
  }
  document.querySelector("#output-dir").textContent = outputDir;
  results.hidden = false;
  results.scrollIntoView({ behavior: "smooth", block: "start" });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  results.hidden = true;
  button.disabled = true;
  buttonLabel.textContent = "Audit en cours…";
  showStatus("Analyse en cours. Un audit Docker peut prendre quelques minutes.");

  try {
    const response = await fetch("/api/audit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        target: document.querySelector("#target").value,
        skip_sandbox: !document.querySelector("#sandbox").checked,
      }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || `Erreur HTTP ${response.status}`);
    renderReport(data, data.output_dir);
    showStatus("Audit terminé. Les preuves et rapports sont enregistrés dans le dossier indiqué.");
  } catch (error) {
    showStatus(`L'audit n'a pas abouti : ${error.message}`, true);
  } finally {
    button.disabled = false;
    buttonLabel.textContent = "Lancer l'audit";
  }
});
