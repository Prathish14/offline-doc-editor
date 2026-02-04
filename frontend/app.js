(function () {
  const API = ""; // same origin
  const el = (id) => document.getElementById(id);
  const errEl = el("error");
  const docListEl = el("docList");
  const templateSelect = el("templateSelect");
  const currentDocEl = el("currentDoc");

  const quill = new Quill("#editor", {
    theme: "snow",
    placeholder: "Start writing…",
  });

  let currentDocId = null;

  function showError(msg) {
    errEl.textContent = msg || "";
  }

  function setCurrentDoc(id, title) {
    currentDocId = id;
    currentDocEl.textContent = title ? `Editing: ${title} (id: ${id})` : "";
  }

  function getContent() {
    const d = quill.getContents();
    return { ops: d.ops || [] };
  }

  function setContent(delta) {
    quill.setContents(delta || { ops: [{ insert: "\n" }] });
  }

  async function listDocuments() {
    const r = await fetch(API + "/documents");
    if (!r.ok) throw new Error("Failed to list documents");
    return r.json();
  }

  async function loadDocument(id) {
    const r = await fetch(API + "/documents/" + id);
    if (!r.ok) throw new Error("Failed to load document");
    const data = await r.json();
    setContent(data.content);
    setCurrentDoc(data.id, data.title);
    return data;
  }

  async function saveDocument() {
    const title = prompt("Document title:", currentDocId ? "" : "Untitled") || "Untitled";
    const body = {
      id: currentDocId,
      title: title,
      content: getContent(),
      template_ref: null,
    };
    const r = await fetch(API + "/documents", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!r.ok) {
      const e = await r.json().catch(() => ({}));
      throw new Error(e.detail || "Failed to save");
    }
    const data = await r.json();
    setCurrentDoc(data.id, data.title);
    refreshDocList();
    showError("");
  }

  async function loadTemplates() {
    const r = await fetch(API + "/templates");
    if (!r.ok) return [];
    return r.json();
  }

  async function loadTemplate(id) {
    const r = await fetch(API + "/templates/" + encodeURIComponent(id));
    if (!r.ok) throw new Error("Template not found");
    const content = await r.json();
    setContent(content);
    setCurrentDoc(null, null);
    showError("");
  }

  function refreshDocList() {
    listDocuments()
      .then((list) => {
        docListEl.innerHTML = list
          .map(
            (d) =>
              `<li><span>${escapeHtml(d.title)} (${d.id})</span><button data-id="${d.id}" data-title="${escapeHtml(d.title)}">Open</button></li>`
          )
          .join("");
        docListEl.querySelectorAll("button").forEach((btn) => {
          btn.addEventListener("click", () => {
            loadDocument(Number(btn.dataset.id)).catch((e) => showError(e.message));
          });
        });
      })
      .catch((e) => (docListEl.innerHTML = "<li>Failed to load list</li>"));
  }

  function escapeHtml(s) {
    const div = document.createElement("div");
    div.textContent = s;
    return div.innerHTML;
  }

  el("btnNew").addEventListener("click", () => {
    setContent({ ops: [{ insert: "\n" }] });
    setCurrentDoc(null, null);
    showError("");
  });

  el("btnSave").addEventListener("click", () => {
    saveDocument().catch((e) => showError(e.message));
  });

  el("btnLoadTemplate").addEventListener("click", async () => {
    if (templateSelect.style.display === "none") {
      const list = await loadTemplates();
      templateSelect.innerHTML = "<option value=''>-- Choose template --</option>" + list.map((t) => `<option value="${escapeHtml(t.id)}">${escapeHtml(t.name)}</option>`).join("");
      templateSelect.style.display = "inline-block";
      templateSelect.addEventListener("change", function onPick() {
        const id = templateSelect.value;
        if (id) loadTemplate(id).catch((e) => showError(e.message));
        templateSelect.removeEventListener("change", onPick);
        templateSelect.style.display = "none";
      });
    }
  });

  refreshDocList();
})();
