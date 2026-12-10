const SECTIONS = [
  {
    id: "edit-read",
    title: "Edit & Read",
    subtitle: "30+ tools to edit, merge, crop, highlight, etc. PDF",
    tools: [
      { id: "edit-pdf", name: "Edit PDF", desc: "Editing PDF is as easy as editing Microsoft Word.", cta: "Edit Now", color: "green", badge: "ED", endpoint: "/api/edit-pdf", accept: ".pdf" },
      { id: "read-pdf", name: "Read PDF", desc: "Read your PDF books and leave bookmarks wherever you like.", cta: "Read Now", color: "red", badge: "RD", endpoint: "/api/read-pdf", accept: ".pdf" },
      { id: "compress-pdf", name: "Compress PDF", desc: "Reduce PDF file size by 90% or without quality loss.", cta: "Compress Now", color: "blue", badge: "CP", endpoint: "/api/compress-pdf", accept: ".pdf" },
      { id: "compress-100kb", name: "Compress PDF to 100KB", desc: "Make your PDF smaller less than 100KB.", cta: "Compress Now", color: "blue", badge: "100", endpoint: "/api/compress-pdf-100kb", accept: ".pdf" },
      { id: "merge-pdf", name: "Merge PDF", desc: "Combine multiple PDF documents into one.", cta: "Merge Now", color: "green", badge: "MG", endpoint: "/api/merge-pdf", accept: ".pdf", multiple: true },
      { id: "crop-pdf", name: "Crop PDF", desc: "Crop the PDF to a selected area.", cta: "Crop Now", color: "blue", badge: "CR", endpoint: "/api/crop-pdf", accept: ".pdf" },
      { id: "highlight-pdf", name: "Highlight PDF", desc: "Highlight text in PDF and document areas.", cta: "Highlight Now", color: "red", badge: "HL", endpoint: "/api/highlight-pdf", accept: ".pdf" },
      { id: "annotate-pdf", name: "Annotate PDF", desc: "Add customizable comments and annotations.", cta: "Annotate Now", color: "green", badge: "AN", endpoint: "/api/annotate-pdf", accept: ".pdf" },
      { id: "unlock-pdf", name: "Unlock PDF", desc: "Remove password from your PDF files.", cta: "Unlock Now", color: "green", badge: "UL", endpoint: "/api/unlock-pdf", accept: ".pdf" },
      { id: "split-pdf", name: "Split PDF", desc: "Separate PDF pages into multiple PDF files.", cta: "Split Now", color: "red", badge: "SP", endpoint: "/api/split-pdf", accept: ".pdf" },
      { id: "flatten-pdf", name: "Flatten PDF", desc: "Flatten all PDF layers into one for easier printing and sharing.", cta: "Flatten Now", color: "blue", badge: "FL", endpoint: "/api/flatten-pdf", accept: ".pdf" }
    ]
  },
  {
    id: "convert-from",
    title: "Convert from PDF",
    subtitle: "Convert PDF documents into Word, Excel, PowerPoint, images, and PSD.",
    tools: [
      { id: "pdf-to-word", name: "PDF to Word", desc: "Convert PDF files to Microsoft Word documents.", cta: "Convert Now", color: "blue", badge: "W", endpoint: "/api/pdf-to-word", accept: ".pdf" },
      { id: "pdf-to-png", name: "PDF to PNG", desc: "Convert PDF files to PNG images.", cta: "Convert Now", color: "blue", badge: "PNG", endpoint: "/api/pdf-to-png", accept: ".pdf" },
      { id: "pdf-to-jpg", name: "PDF to JPG", desc: "Turn PDF files into high-quality JPG images.", cta: "Convert Now", color: "red", badge: "JPG", endpoint: "/api/pdf-to-jpg", accept: ".pdf" },
      { id: "pdf-to-excel", name: "PDF to Excel", desc: "Convert PDF files to Microsoft Excel documents.", cta: "Convert Now", color: "green", badge: "XLS", endpoint: "/api/pdf-to-excel", accept: ".pdf" },
      { id: "pdf-to-ppt", name: "PDF to PPT", desc: "Convert PDF files to PowerPoint documents.", cta: "Convert Now", color: "red", badge: "PPT", endpoint: "/api/pdf-to-ppt", accept: ".pdf" },
      { id: "pdf-to-pptx", name: "PDF to PPTX", desc: "Convert PDF files to PowerPoint presentations.", cta: "Convert Now", color: "red", badge: "PPX", endpoint: "/api/pdf-to-pptx", accept: ".pdf" },
      { id: "pdf-to-psd", name: "PDF to PSD", desc: "Convert PDF to Photoshop PSD documents.", cta: "Convert Now", color: "blue", badge: "PSD", endpoint: "/api/pdf-to-psd", accept: ".pdf" }
    ]
  },
  {
    id: "convert-to",
    title: "Convert to PDF",
    subtitle: "Free and fast convert documents, texts, images, and presentations to PDF.",
    tools: [
      { id: "heic-to-pdf", name: "HEIC to PDF", desc: "The best free HEIC to PDF converter.", cta: "Convert Now", color: "red", badge: "HEI", endpoint: "/api/heic-to-pdf", accept: ".heic,.heif", multiple: true },
      { id: "excel-to-pdf", name: "Excel to PDF", desc: "Convert Microsoft Excel to PDF documents.", cta: "Convert Now", color: "green", badge: "XLS", endpoint: "/api/excel-to-pdf", accept: ".xlsx,.xls" },
      { id: "xls-to-pdf", name: "XLS to PDF", desc: "Convert XLS spreadsheets to PDF documents.", cta: "Convert Now", color: "green", badge: "XLS", endpoint: "/api/xls-to-pdf", accept: ".xls" },
      { id: "xlsx-to-pdf", name: "XLSX to PDF", desc: "Convert XLSX spreadsheets to PDF documents.", cta: "Convert Now", color: "green", badge: "XLX", endpoint: "/api/xlsx-to-pdf", accept: ".xlsx" },
      { id: "rtf-to-pdf", name: "RTF to PDF", desc: "Convert RTF documents to PDF documents.", cta: "Convert Now", color: "blue", badge: "RTF", endpoint: "/api/rtf-to-pdf", accept: ".rtf" },
      { id: "txt-to-pdf", name: "TXT to PDF", desc: "Convert TXT documents to PDF documents.", cta: "Convert Now", color: "green", badge: "TXT", endpoint: "/api/txt-to-pdf", accept: ".txt" },
      { id: "psd-to-pdf", name: "PSD to PDF", desc: "Convert Photoshop document PSD to PDF.", cta: "Convert Now", color: "blue", badge: "PSD", endpoint: "/api/psd-to-pdf", accept: ".psd" },
      { id: "word-to-pdf", name: "Word to PDF", desc: "Convert Microsoft Word documents to PDF files.", cta: "Convert Now", color: "blue", badge: "DOC", endpoint: "/api/word-to-pdf", accept: ".docx,.doc" },
      { id: "jpg-to-pdf", name: "JPG to PDF", desc: "Turn JPG images into PDF files.", cta: "Convert Now", color: "red", badge: "JPG", endpoint: "/api/jpg-to-pdf", accept: ".jpg,.jpeg", multiple: true },
      { id: "png-to-pdf", name: "PNG to PDF", desc: "Convert PNG pictures to PDF files.", cta: "Convert Now", color: "blue", badge: "PNG", endpoint: "/api/png-to-pdf", accept: ".png", multiple: true },
      { id: "ppt-to-pdf", name: "PPT to PDF", desc: "Convert Microsoft PowerPoint to PDF files.", cta: "Convert Now", color: "red", badge: "PPT", endpoint: "/api/ppt-to-pdf", accept: ".ppt" },
      { id: "pptx-to-pdf", name: "PPTX to PDF", desc: "Convert PPTX presentations to PDF documents.", cta: "Convert Now", color: "red", badge: "PPX", endpoint: "/api/pptx-to-pdf", accept: ".pptx" }
    ]
  },
  {
    id: "organize",
    title: "Organize",
    subtitle: "Insert, delete, rearrange, and rotate PDF pages.",
    tools: [
      { id: "extract-pdf", name: "Extract PDF", desc: "Extract pages from PDF documents.", cta: "Extract Now", color: "red", badge: "EX", endpoint: "/api/extract-pdf", accept: ".pdf" },
      { id: "rotate-pdf", name: "Rotate PDF", desc: "Rotate PDF documents or PDF pages.", cta: "Rotate Now", color: "red", badge: "RT", endpoint: "/api/rotate-pdf", accept: ".pdf" },
      { id: "delete-pdf-pages", name: "Delete PDF Pages", desc: "Delete pages from PDF documents.", cta: "Delete Now", color: "red", badge: "DL", endpoint: "/api/delete-pdf-pages", accept: ".pdf" },
      { id: "add-pages-pdf", name: "Add Pages to PDF", desc: "Add pages to your PDF documents.", cta: "Add Now", color: "green", badge: "AD", endpoint: "/api/add-pages-pdf", accept: ".pdf" }
    ]
  },
  {
    id: "sign",
    title: "Sign",
    subtitle: "Sign and fill out PDF forms securely and free.",
    tools: [
      { id: "sign-pdf", name: "Sign PDF", desc: "Sign, stamp, and fill PDF forms.", cta: "Sign Now", color: "blue", badge: "SG", endpoint: "/api/sign-pdf", accept: ".pdf" },
      { id: "fill-out-pdf", name: "Fill out PDF", desc: "Fill out fillable PDF forms.", cta: "Fill out Now", color: "red", badge: "FO", endpoint: "/api/fill-out-pdf", accept: ".pdf" },
      { id: "create-fillable-pdf", name: "Create fillable PDF", desc: "Generate customized and fillable PDF forms.", cta: "Create Now", color: "blue", badge: "CF", endpoint: "/api/create-fillable-pdf" }
    ]
  }
];

const catalogRoot = document.getElementById("catalogRoot");
const modal = document.getElementById("toolModal");
const modalTitle = document.getElementById("modalTitle");
const modalDesc = document.getElementById("modalDesc");
const modalBody = document.getElementById("modalBody");
const modalStatus = document.getElementById("modalStatus");

function renderCatalog(filterText = "") {
  const q = filterText.trim().toLowerCase();
  catalogRoot.innerHTML = "";
  for (const sec of SECTIONS) {
    const matched = sec.tools.filter(
      (t) => !q || t.name.toLowerCase().includes(q) || t.desc.toLowerCase().includes(q)
    );
    if (!matched.length) continue;
    const block = document.createElement("section");
    block.className = "section-block";
    block.id = sec.id;
    block.innerHTML = `
      <h2 class="section-title">${sec.title}</h2>
      <p class="section-sub">${sec.subtitle}</p>
      <div class="tool-grid"></div>
    `;
    const grid = block.querySelector(".tool-grid");
    for (const tool of matched) {
      const card = document.createElement("div");
      card.className = "tool-card";
      card.innerHTML = `
        <div>
          <div class="card-head">
            <div class="tool-icon icon-${tool.color}">${tool.badge}</div>
            <h3>${tool.name}</h3>
          </div>
          <p>${tool.desc}</p>
        </div>
        <button class="btn">${tool.cta}</button>
      `;
      card.querySelector("button").addEventListener("click", () => openTool(tool));
      grid.appendChild(card);
    }
    catalogRoot.appendChild(block);
  }
}

function setStatus(msg, type = "info") {
  modalStatus.textContent = msg;
  modalStatus.className = `status-bar status-${type}`;
}

function clearStatus() {
  modalStatus.className = "status-bar hidden";
}

function triggerDownload(blob, filename) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

async function postAndDownload(endpoint, formData, fallbackName) {
  setStatus("Processing...", "info");
  const resp = await fetch(endpoint, { method: "POST", body: formData });
  if (!resp.ok) {
    let msg = "Processing failed.";
    try {
      const err = await resp.json();
      msg = err.detail || msg;
    } catch (_) {}
    setStatus(msg, "err");
    return;
  }
  const cd = resp.headers.get("content-disposition") || "";
  const match = cd.match(/filename="([^"]+)"/);
  const filename = match ? match[1] : fallbackName;
  const blob = await resp.blob();
  triggerDownload(blob, filename);
  setStatus(`Done! Downloaded ${filename} (${(blob.size / 1024).toFixed(1)} KB).`, "ok");
}

function openTool(tool) {
  modalTitle.textContent = tool.name;
  modalDesc.textContent = tool.desc;
  clearStatus();
  modal.classList.remove("hidden");

  if (tool.id === "read-pdf") {
    renderReadPdfUI();
  } else if (tool.id === "sign-pdf") {
    renderSignPdfUI();
  } else if (tool.id === "fill-out-pdf") {
    renderFillOutUI();
  } else if (tool.id === "create-fillable-pdf") {
    renderCreateFillableUI();
  } else {
    renderStandardToolUI(tool);
  }
}

function renderStandardToolUI(tool) {
  let extraFields = "";
  if (tool.id === "edit-pdf") {
    extraFields = `
      <div class="field"><label>Text to add</label><textarea name="text" rows="2">Updated with T4US PDF</textarea></div>
      <div class="form-grid">
        <div class="field"><label>Page Number</label><input name="page_number" type="number" value="1" min="1" /></div>
        <div class="field"><label>Font Size</label><input name="font_size" type="number" value="14" /></div>
        <div class="field"><label>X Position (pt)</label><input name="x" type="number" value="72" /></div>
        <div class="field"><label>Y Position (pt)</label><input name="y" type="number" value="700" /></div>
        <div class="field"><label>Text Color</label><input name="color" type="color" value="#111827" /></div>
      </div>`;
  } else if (tool.id === "compress-pdf") {
    extraFields = `
      <div class="field"><label>Compression Level</label>
        <select name="level">
          <option value="low">Low (Lossless stream compression)</option>
          <option value="medium" selected>Medium (Balanced size &amp; quality)</option>
          <option value="high">High (Maximum size reduction)</option>
        </select>
      </div>`;
  } else if (tool.id === "compress-100kb") {
    extraFields = `<div class="field"><label>Target Max Size (KB)</label><input name="target_kb" type="number" value="100" min="20" /></div>`;
  } else if (tool.id === "crop-pdf") {
    extraFields = `
      <div class="form-grid">
        <div class="field"><label>Left Margin (%)</label><input name="left_pct" type="number" value="10" min="0" max="45" /></div>
        <div class="field"><label>Top Margin (%)</label><input name="top_pct" type="number" value="10" min="0" max="45" /></div>
        <div class="field"><label>Right Margin (%)</label><input name="right_pct" type="number" value="10" min="0" max="45" /></div>
        <div class="field"><label>Bottom Margin (%)</label><input name="bottom_pct" type="number" value="10" min="0" max="45" /></div>
      </div>
      <div class="field"><label>Pages (optional, e.g. 1,3-5; blank = all)</label><input name="pages_spec" type="text" placeholder="All pages" /></div>`;
  } else if (tool.id === "highlight-pdf") {
    extraFields = `
      <div class="field"><label>Text to Highlight (leave blank to highlight default region)</label><input name="search_text" type="text" placeholder="Enter word or phrase" /></div>
      <div class="form-grid">
        <div class="field"><label>Fallback Page</label><input name="page_number" type="number" value="1" min="1" /></div>
        <div class="field"><label>Highlight Color</label><input name="color" type="color" value="#FFF176" /></div>
      </div>`;
  } else if (tool.id === "annotate-pdf") {
    extraFields = `
      <div class="field"><label>Comment Text</label><textarea name="comment" rows="2">Please review this section.</textarea></div>
      <div class="form-grid">
        <div class="field"><label>Author</label><input name="author" type="text" value="T4US PDF User" /></div>
        <div class="field"><label>Style</label><select name="style"><option value="callout">Callout Box</option><option value="note">Sticky Note</option></select></div>
        <div class="field"><label>Page Number</label><input name="page_number" type="number" value="1" min="1" /></div>
      </div>`;
  } else if (tool.id === "unlock-pdf") {
    extraFields = `<div class="field"><label>PDF Password</label><input name="password" type="password" placeholder="Enter password to unlock" /></div>`;
  } else if (tool.id === "split-pdf") {
    extraFields = `
      <div class="field"><label>Split Mode</label>
        <select name="mode">
          <option value="all">Every page into its own PDF</option>
          <option value="ranges">Custom page ranges (semicolon-separated)</option>
        </select>
      </div>
      <div class="field"><label>Ranges (for custom mode, e.g. 1-2;3-5)</label><input name="ranges" type="text" placeholder="1-2;3-5" /></div>`;
  } else if (tool.id === "extract-pdf" || tool.id === "delete-pdf-pages") {
    extraFields = `<div class="field"><label>Page Numbers / Ranges (e.g. 1,3-4)</label><input name="pages_spec" type="text" value="1" required /></div>`;
  } else if (tool.id === "rotate-pdf") {
    extraFields = `
      <div class="form-grid">
        <div class="field"><label>Rotation Angle</label><select name="angle"><option value="90">90° Clockwise</option><option value="180">180°</option><option value="270">270° Clockwise</option></select></div>
        <div class="field"><label>Pages (blank = all)</label><input name="pages_spec" type="text" placeholder="All pages" /></div>
      </div>`;
  } else if (tool.id === "add-pages-pdf") {
    extraFields = `
      <div class="field"><label>Optional PDF to Insert (leave blank to insert blank pages)</label><input name="insert_file" type="file" accept=".pdf" /></div>
      <div class="form-grid">
        <div class="field"><label>Insert Position (start, end, or after page #)</label><input name="position" type="text" value="end" /></div>
        <div class="field"><label>Blank Pages Count (if no insert PDF)</label><input name="blank_count" type="number" value="1" min="1" /></div>
      </div>`;
  }

  const fileInputName = tool.multiple ? "files" : "file";
  modalBody.innerHTML = `
    <form id="toolForm">
      <div class="field">
        <label>Select ${tool.multiple ? "Files" : "File"} (${tool.accept || "*"})</label>
        <input name="${fileInputName}" type="file" accept="${tool.accept || ""}" ${tool.multiple ? "multiple" : ""} required />
      </div>
      ${extraFields}
      <button type="submit" class="btn">${tool.cta}</button>
    </form>
  `;

  document.getElementById("toolForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    await postAndDownload(tool.endpoint, fd, `${tool.id}_output.pdf`);
  });
}

function renderReadPdfUI() {
  let activeFile = null;
  let totalPages = 0;
  let currentPage = 1;
  const bookmarks = [];

  modalBody.innerHTML = `
    <div class="field">
      <label>Open PDF to Read</label>
      <input id="readerFile" type="file" accept=".pdf" />
    </div>
    <div id="readerArea" class="reader-box hidden">
      <div class="reader-toolbar">
        <div>
          <button id="prevPage" class="btn btn-secondary">Prev</button>
          <span id="pageIndicator" style="margin:0 10px;font-weight:700;">Page 1 / 1</span>
          <button id="nextPage" class="btn btn-secondary">Next</button>
        </div>
        <button id="addBookmark" class="btn">Bookmark Page</button>
      </div>
      <div id="bookmarkList" class="bookmark-list"></div>
      <img id="readerImg" class="reader-img" alt="PDF Page Preview" style="margin-top:12px;" />
    </div>
  `;

  async function loadPage(p) {
    currentPage = Math.max(1, Math.min(totalPages, p));
    document.getElementById("pageIndicator").textContent = `Page ${currentPage} / ${totalPages}`;
    const fd = new FormData();
    fd.append("file", activeFile);
    fd.append("page_number", String(currentPage));
    const resp = await fetch("/api/render-page", { method: "POST", body: fd });
    const blob = await resp.blob();
    document.getElementById("readerImg").src = URL.createObjectURL(blob);
  }

  function renderBookmarks() {
    const list = document.getElementById("bookmarkList");
    list.innerHTML = "";
    bookmarks.forEach((p) => {
      const chip = document.createElement("span");
      chip.className = "bookmark-chip";
      chip.textContent = `Bookmark: Page ${p}`;
      chip.onclick = () => loadPage(p);
      list.appendChild(chip);
    });
  }

  document.getElementById("readerFile").addEventListener("change", async (e) => {
    activeFile = e.target.files[0];
    if (!activeFile) return;
    setStatus("Loading PDF...", "info");
    const fd = new FormData();
    fd.append("file", activeFile);
    const resp = await fetch("/api/read-pdf", { method: "POST", body: fd });
    const info = await resp.json();
    totalPages = info.page_count;
    document.getElementById("readerArea").classList.remove("hidden");
    await loadPage(1);
    setStatus(`Loaded ${activeFile.name} (${totalPages} pages).`, "ok");
  });

  document.getElementById("prevPage").onclick = () => loadPage(currentPage - 1);
  document.getElementById("nextPage").onclick = () => loadPage(currentPage + 1);
  document.getElementById("addBookmark").onclick = () => {
    if (!bookmarks.includes(currentPage)) {
      bookmarks.push(currentPage);
      renderBookmarks();
      setStatus(`Bookmarked page ${currentPage}.`, "ok");
    }
  };
}

function renderSignPdfUI() {
  modalBody.innerHTML = `
    <form id="signForm">
      <div class="field"><label>PDF to Sign</label><input name="file" type="file" accept=".pdf" required /></div>
      <div class="field">
        <label>Draw Signature Below (or type name below)</label>
        <canvas id="sigCanvas" class="sig-pad" width="600" height="150"></canvas>
        <button type="button" id="clearSig" class="btn btn-secondary" style="margin-top:8px;">Clear Pad</button>
      </div>
      <div class="form-grid">
        <div class="field"><label>Typed Signature (optional)</label><input name="signer_name" type="text" placeholder="Jane Doe" /></div>
        <div class="field"><label>Date Stamp</label><input name="date_text" type="text" value="${new Date().toISOString().slice(0, 10)}" /></div>
        <div class="field"><label>Page Number</label><input name="page_number" type="number" value="1" min="1" /></div>
      </div>
      <button type="submit" class="btn">Sign &amp; Download PDF</button>
    </form>
  `;
  const canvas = document.getElementById("sigCanvas");
  const ctx = canvas.getContext("2d");
  ctx.lineWidth = 2.5;
  ctx.strokeStyle = "#1e3a8a";
  ctx.lineCap = "round";
  let drawing = false;
  let hasInk = false;

  const pos = (ev) => {
    const r = canvas.getBoundingClientRect();
    return { x: (ev.clientX - r.left) * (canvas.width / r.width), y: (ev.clientY - r.top) * (canvas.height / r.height) };
  };
  canvas.onpointerdown = (ev) => { drawing = true; hasInk = true; const p = pos(ev); ctx.beginPath(); ctx.moveTo(p.x, p.y); };
  canvas.onpointermove = (ev) => { if (!drawing) return; const p = pos(ev); ctx.lineTo(p.x, p.y); ctx.stroke(); };
  canvas.onpointerup = () => { drawing = false; };
  document.getElementById("clearSig").onclick = () => { ctx.clearRect(0, 0, canvas.width, canvas.height); hasInk = false; };

  document.getElementById("signForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    if (hasInk) fd.append("signature_data_url", canvas.toDataURL("image/png"));
    await postAndDownload("/api/sign-pdf", fd, "signed_t4us.pdf");
  });
}

function renderFillOutUI() {
  let activeFile = null;
  modalBody.innerHTML = `
    <div class="field"><label>Select Fillable PDF</label><input id="fillPdfInput" type="file" accept=".pdf" /></div>
    <form id="fillFieldsForm" class="hidden">
      <div id="dynamicFields"></div>
      <div class="field"><label><input id="flattenFill" type="checkbox" /> Flatten filled form</label></div>
      <button type="submit" class="btn">Fill &amp; Download PDF</button>
    </form>
  `;

  document.getElementById("fillPdfInput").addEventListener("change", async (e) => {
    activeFile = e.target.files[0];
    if (!activeFile) return;
    const fd = new FormData();
    fd.append("file", activeFile);
    const resp = await fetch("/api/form-fields", { method: "POST", body: fd });
    const data = await resp.json();
    const container = document.getElementById("dynamicFields");
    container.innerHTML = "";
    if (!data.fields.length) {
      setStatus("No interactive form fields detected in this PDF.", "err");
      return;
    }
    data.fields.forEach((f) => {
      const div = document.createElement("div");
      div.className = "field";
      if (f.type === "checkbox") {
        div.innerHTML = `<label><input type="checkbox" data-field="${f.name}" /> ${f.name}</label>`;
      } else {
        div.innerHTML = `<label>${f.name}</label><input type="text" data-field="${f.name}" value="${f.value || ""}" />`;
      }
      container.appendChild(div);
    });
    document.getElementById("fillFieldsForm").classList.remove("hidden");
    setStatus(`Detected ${data.fields.length} fillable field(s).`, "ok");
  });

  document.getElementById("fillFieldsForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const values = {};
    document.querySelectorAll("[data-field]").forEach((el) => {
      values[el.dataset.field] = el.type === "checkbox" ? el.checked : el.value;
    });
    const fd = new FormData();
    fd.append("file", activeFile);
    fd.append("values_json", JSON.stringify(values));
    fd.append("flatten", String(document.getElementById("flattenFill").checked));
    await postAndDownload("/api/fill-out-pdf", fd, "filled_t4us.pdf");
  });
}

function renderCreateFillableUI() {
  const fields = [
    { name: "full_name", label: "Full Name", type: "text" },
    { name: "email", label: "Email Address", type: "text" },
    { name: "notes", label: "Notes / Comments", type: "multiline" },
    { name: "agree_terms", label: "I confirm the information above is accurate", type: "checkbox" }
  ];

  modalBody.innerHTML = `
    <div class="form-grid">
      <div class="field"><label>Form Title</label><input id="cfTitle" type="text" value="Transport4us Client Intake Form" /></div>
      <div class="field"><label>Subtitle</label><input id="cfSub" type="text" value="Generated with T4US PDF" /></div>
    </div>
    <div id="cfFieldList"></div>
    <div style="display:flex;gap:10px;margin-top:12px;">
      <button type="button" id="addCfField" class="btn btn-secondary">+ Add Field</button>
      <button type="button" id="buildCfBtn" class="btn">Generate Fillable PDF</button>
    </div>
  `;

  function drawFields() {
    const host = document.getElementById("cfFieldList");
    host.innerHTML = "";
    fields.forEach((f, idx) => {
      const row = document.createElement("div");
      row.className = "form-grid";
      row.innerHTML = `
        <div class="field"><label>Label</label><input value="${f.label}" data-idx="${idx}" data-key="label" /></div>
        <div class="field"><label>Field Name</label><input value="${f.name}" data-idx="${idx}" data-key="name" /></div>
        <div class="field"><label>Type</label>
          <select data-idx="${idx}" data-key="type">
            <option value="text" ${f.type === "text" ? "selected" : ""}>Text</option>
            <option value="multiline" ${f.type === "multiline" ? "selected" : ""}>Multiline Text</option>
            <option value="checkbox" ${f.type === "checkbox" ? "selected" : ""}>Checkbox</option>
          </select>
        </div>
      `;
      row.querySelectorAll("input,select").forEach((el) => {
        el.onchange = () => { fields[el.dataset.idx][el.dataset.key] = el.value; };
      });
      host.appendChild(row);
    });
  }

  drawFields();
  document.getElementById("addCfField").onclick = () => {
    fields.push({ name: `field_${fields.length + 1}`, label: `Field ${fields.length + 1}`, type: "text" });
    drawFields();
  };
  document.getElementById("buildCfBtn").onclick = async () => {
    const fd = new FormData();
    fd.append("title", document.getElementById("cfTitle").value);
    fd.append("subtitle", document.getElementById("cfSub").value);
    fd.append("fields_json", JSON.stringify(fields));
    await postAndDownload("/api/create-fillable-pdf", fd, "fillable_form_t4us.pdf");
  };
}

document.getElementById("modalClose").onclick = () => modal.classList.add("hidden");
document.getElementById("modalBackdrop").onclick = () => modal.classList.add("hidden");
document.getElementById("toolSearch").addEventListener("input", (e) => renderCatalog(e.target.value));

renderCatalog();
