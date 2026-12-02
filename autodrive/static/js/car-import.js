(() => {
  const form = document.getElementById("car-import-form");
  const file = document.getElementById("workbook");
  const selected = document.getElementById("selected-file");
  const validation = document.getElementById("file-validation");
  const button = document.getElementById("upload-button");
  const loading = document.getElementById("upload-loading");
  if (!form || !file) return;
  file.addEventListener("change", () => {
    validation.textContent = "";
    selected.textContent = file.files.length ? file.files[0].name : "No file selected.";
    if (file.files.length && file.files[0].size > 5 * 1024 * 1024) validation.textContent = "Choose a workbook no larger than 5 MB.";
    else if (file.files.length && !file.files[0].name.toLowerCase().endsWith(".xlsx")) validation.textContent = "Choose an .xlsx workbook.";
  });
  form.addEventListener("submit", (event) => {
    validation.textContent = "";
    if (!file.files.length) { event.preventDefault(); validation.textContent = "Choose an Excel workbook."; return; }
    if (file.files[0].size > 5 * 1024 * 1024) { event.preventDefault(); validation.textContent = "Choose a workbook no larger than 5 MB."; return; }
    if (button.disabled) { event.preventDefault(); return; }
    button.disabled = true;
    loading.hidden = false;
  });
})();
