"use strict";

const form = document.getElementById("rule-form");
const editors = form.querySelectorAll("textarea");
const runStatus = document.getElementById("run-status");
const initialStatus = runStatus.textContent;
const hasResults = Boolean(document.querySelector(".table-wrap"));
const inspection = document.querySelector("[data-inspected-rule]");
const inspectedEditor = inspection && document.getElementById(inspection.dataset.inspectedRule);
const submitButtons = form.querySelectorAll("button[type='submit']");
const pendingFiles = new Set();

function updateSubmitButtons() {
  for (const button of submitButtons) button.disabled = pendingFiles.size > 0;
}

function updateRunStatus() {
  const edited = Array.from(editors).some((editor) => editor.value !== editor.defaultValue);
  if (edited && hasResults) {
    runStatus.textContent = "Rule edits pending · Showing previous run";
  } else if (inspectedEditor && inspectedEditor.value !== inspectedEditor.defaultValue) {
    runStatus.textContent = "Rule edits pending · Showing previous inspection";
  } else {
    runStatus.textContent = edited ? "Rule edits pending" : initialStatus;
  }
}

form.addEventListener("input", updateRunStatus);
window.addEventListener("pageshow", updateRunStatus);

for (const editor of editors) {
  const chooser = document.getElementById(editor.id + "-file");
  const feedback = document.getElementById(editor.id + "-file-status");
  const panel = editor.closest(".editor");
  const open = panel.querySelector(".open-file");
  const download = panel.querySelector(".download-rule");
  let selection = 0;

  function showFileStatus(message, isError = false) {
    feedback.textContent = message;
    feedback.classList.toggle("error", isError);
  }

  function finishLoading() {
    pendingFiles.delete(editor);
    updateSubmitButtons();
  }

  editor.addEventListener("input", () => {
    if (!pendingFiles.has(editor)) return;
    selection += 1;
    finishLoading();
    showFileStatus("File opening canceled because the rule was edited.");
  });

  chooser.addEventListener("change", async () => {
    const file = chooser.files[0];
    if (!file) return;
    chooser.value = "";
    const current = ++selection;
    const maximum = editor.maxLength;
    const tooLong = "Choose a rule with at most " + maximum.toLocaleString("en-US") + " characters.";
    if (!/\.cql$/i.test(file.name)) {
      finishLoading();
      showFileStatus("Choose a .cql rule file.", true);
      return;
    }
    // A UTF-8 code point uses at most four bytes. Allow three more for a BOM.
    if (file.size > maximum * 4 + 3) {
      finishLoading();
      showFileStatus(tooLong, true);
      return;
    }

    pendingFiles.add(editor);
    updateSubmitButtons();
    showFileStatus("Opening " + file.name + "…");
    let source;
    try {
      const bytes = await file.arrayBuffer();
      source = new TextDecoder("utf-8", {fatal: true}).decode(bytes).replace(/\r\n?/g, "\n");
    } catch {
      if (current === selection) {
        finishLoading();
        showFileStatus("Could not read this file as UTF-8.", true);
      }
      return;
    }
    if (current !== selection) return;
    finishLoading();
    if (source.length > maximum) {
      showFileStatus(tooLong, true);
      return;
    }
    editor.value = source;
    showFileStatus("Loaded " + file.name);
    updateRunStatus();
  });

  open.addEventListener("click", () => chooser.click());
  open.hidden = false;

  download.addEventListener("click", () => {
    const source = new Blob([editor.value], {type: "text/plain;charset=utf-8"});
    const url = URL.createObjectURL(source);
    const link = document.createElement("a");
    link.href = url;
    link.download = editor.dataset.downloadName || "rule-" + editor.id + ".cql";
    document.body.append(link);
    link.click();
    link.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  });
  download.hidden = false;
}

for (const button of document.querySelectorAll(".evidence-toggle")) {
  const evidence = document.getElementById(button.getAttribute("aria-controls"));
  const stay = button.closest("tr").id;

  function showEvidence(expanded) {
    evidence.hidden = !expanded;
    const action = expanded ? "Hide" : "View";
    button.textContent = action;
    button.setAttribute("aria-label", action + " evidence for " + stay);
    button.setAttribute("aria-expanded", String(expanded));
  }

  showEvidence(false);
  button.hidden = false;
  button.addEventListener("click", () => showEvidence(evidence.hidden));
}

const stayFilter = document.getElementById("stay-filter");
if (stayFilter) {
  const select = stayFilter.querySelector("select");
  const categories = document.querySelectorAll("#stay-results .category");
  function filterStays() {
    let visible = 0;
    for (const cell of categories) {
      const row = cell.closest("tr");
      const button = row.querySelector(".evidence-toggle");
      const evidence = document.getElementById(button.getAttribute("aria-controls"));
      row.hidden = select.value !== "" && (cell.dataset.category ?? cell.textContent) !== select.value;
      evidence.hidden = row.hidden || button.getAttribute("aria-expanded") !== "true";
      if (!row.hidden) visible++;
    }
    stayFilter.querySelector('[role="status"]').textContent =
      select.value ? `Showing ${visible} of ${categories.length} stays · Counts cover all stays` : "";
  }
  select.addEventListener("change", filterStays);
  window.addEventListener("pageshow", filterStays);
  filterStays();
  stayFilter.hidden = false;
}

const errors = document.getElementById("run-errors");
if (errors) {
  errors.focus();
  for (const link of errors.querySelectorAll("a")) {
    link.addEventListener("click", (event) => {
      event.preventDefault();
      const editor = document.getElementById(link.hash.slice(1));
      if (link.dataset.line && editor.value === editor.defaultValue) {
        const lines = editor.value.split("\n");
        const line = Number(link.dataset.line) - 1;
        // ANTLR columns count code points, while textarea offsets count UTF-16 units.
        const prefix = Array.from(lines[line] ?? "").slice(0, Number(link.dataset.column)).join("");
        const offset = lines.slice(0, line).reduce((length, text) => length + text.length + 1, 0);
        editor.setSelectionRange(offset + prefix.length, offset + prefix.length);
      }
      editor.focus();
    });
  }
} else {
  document.querySelector("[data-run-target]")?.focus();
}
