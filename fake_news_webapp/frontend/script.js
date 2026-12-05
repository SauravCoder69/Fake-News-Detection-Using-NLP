const $ = (id) => document.getElementById(id);
const api = (path, options = {}) => fetch(path, { headers: {"Content-Type":"application/json"}, ...options });

function showView(name) {
  document.querySelectorAll(".view").forEach(v => v.classList.toggle("active", v.id === name));
  document.querySelectorAll(".nav-item").forEach(n => n.classList.toggle("active", n.dataset.view === name));
  $("pageTitle").textContent = name === "analyzer" ? "News Analyzer" : name === "history" ? "Analysis History" : "Dashboard";
  document.querySelector(".sidebar").classList.remove("open");
  if (name === "history") loadHistory();
}
document.querySelectorAll("[data-view]").forEach(b => b.addEventListener("click", () => showView(b.dataset.view)));
document.querySelectorAll("[data-go]").forEach(b => b.addEventListener("click", () => showView(b.dataset.go)));
$("quickAnalyze").addEventListener("click", () => showView("analyzer"));
$("menuButton").addEventListener("click", () => document.querySelector(".sidebar").classList.toggle("open"));

function toast(message) {
  $("toast").textContent = message;
  $("toast").classList.add("show");
  setTimeout(() => $("toast").classList.remove("show"), 2600);
}

$("textInput").addEventListener("input", e => $("textCount").textContent = `${e.target.value.length} / 100000`);
$("clearButton").addEventListener("click", () => {
  ["headlineInput","textInput","urlInput"].forEach(id => $(id).value = "");
  $("textCount").textContent = "0 / 100000";
  $("formError").textContent = "";
});

async function loadHistory() {
  try {
    const response = await api("/api/history");
    if (!response.ok) throw new Error("Could not load history");
    const records = await response.json();
    $("totalCount").textContent = records.length;
    $("realCount").textContent = records.filter(r => r.prediction === "REAL").length;
    $("fakeCount").textContent = records.filter(r => r.prediction === "FAKE").length;

    $("recentList").innerHTML = records.length ? records.slice(0,5).map(r => `
      <div class="recent-row"><span class="result-badge ${r.prediction}">${r.prediction}</span>
      <div><p>${escapeHtml(r.headline || r.article_text.slice(0,70))}</p><small>${formatDate(r.created_at)}</small></div>
      <button onclick="viewRecord(${r.id})">›</button></div>`).join("") : '<div class="empty-history">No analyses yet</div>';

    $("historyList").innerHTML = records.length ? records.map(r => `
      <div class="history-row"><span class="result-badge ${r.prediction}">${r.prediction}</span>
      <div><p>${escapeHtml(r.headline || r.article_text.slice(0,90))}</p><small>${r.confidence == null ? "Confidence unavailable" : `${Math.round(r.confidence*100)}% confidence`}</small></div>
      <small class="status">${escapeHtml(r.verification_status)}</small><small class="date">${formatDate(r.created_at)}</small>
      <button class="delete-button" onclick="deleteRecord(${r.id})" title="Delete">×</button></div>`).join("") : '<div class="empty-history">No analysis history found.</div>';
  } catch (error) { toast(error.message); }
}

$("refreshHistory").addEventListener("click", loadHistory);

async function viewRecord(id) {
  try {
    const response = await api(`/api/history/${id}`);
    if (!response.ok) throw new Error("Could not load record");
    renderResult(await response.json());
    showView("analyzer");
  } catch (error) { toast(error.message); }
}

async function deleteRecord(id) {
  if (!confirm("Delete this analysis?")) return;
  try {
    const response = await api(`/api/history/${id}`, {method:"DELETE"});
    if (!response.ok) throw new Error("Could not delete record");
    toast("Analysis deleted");
    loadHistory();
  } catch (error) { toast(error.message); }
}

$("analyzeButton").addEventListener("click", async () => {
  const headline = $("headlineInput").value.trim();
  const text = $("textInput").value.trim();
  const url = $("urlInput").value.trim();
  $("formError").textContent = "";
  if (!headline && !text && !url) { $("formError").textContent = "Enter a headline, article text, or public URL."; return; }
  if (text && text.length < 10) { $("formError").textContent = "Article text must contain at least 10 characters."; return; }
  if (url) { try { const parsed = new URL(url); if (!["http:","https:"].includes(parsed.protocol)) throw new Error(); } catch { $("formError").textContent = "Enter a valid HTTP or HTTPS URL."; return; } }

  $("emptyResult").classList.add("hidden");
  $("resultContent").classList.add("hidden");
  $("loadingResult").classList.remove("hidden");
  $("analyzeButton").disabled = true;
  try {
    const response = await api("/api/analyze", {method:"POST", body:JSON.stringify({headline, text, url})});
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Analysis failed");
    renderResult(data);
    loadHistory();
  } catch (error) { $("formError").textContent = error.message; $("loadingResult").classList.add("hidden"); $("emptyResult").classList.remove("hidden"); }
  finally { $("analyzeButton").disabled = false; }
});

function renderResult(data) {
  $("loadingResult").classList.add("hidden");
  $("emptyResult").classList.add("hidden");
  $("resultContent").classList.remove("hidden");
  $("predictionLabel").textContent = data.prediction;
  $("predictionLabel").style.color = data.prediction === "REAL" ? "var(--green)" : "var(--red)";
  $("confidenceValue").textContent = data.confidence == null ? "—" : `${Math.round(data.confidence*100)}%`;
  $("modelNote").textContent = data.confidence == null ? "ML prediction available; confidence is not supported by this model." : "Prediction produced by the existing Linear SVM pipeline.";
  $("aiAssessment").textContent = data.ai_assessment || "Unverified";
  $("groqExplanation").textContent = data.groq_explanation || "No AI explanation was generated.";
  $("suspiciousList").innerHTML = listItems(data.suspicious_claims, "No suspicious claims were identified.");
  $("misleadingList").innerHTML = listItems(data.misleading_language, "No misleading language was identified.");
  $("missingList").innerHTML = listItems(data.missing_evidence, "No missing-evidence notes were generated.");
  $("verificationStatus").textContent = data.verification_status;
  $("sourceList").innerHTML = data.verification_sources && data.verification_sources.length
    ? data.verification_sources.map(s => `
      <article class="source-card">
        ${s.claim_text ? `<p><b>Claim:</b> ${escapeHtml(s.claim_text)}</p>` : ""}
        ${s.claimant ? `<p><b>Claimant:</b> ${escapeHtml(s.claimant)}</p>` : ""}
        <p><b>Publisher:</b> ${escapeHtml(s.publisher || s.name || "Fact-check source")}</p>
        ${s.rating ? `<p><b>Rating:</b> ${escapeHtml(s.rating)}</p>` : ""}
        ${s.review_date ? `<p><b>Review date:</b> ${escapeHtml(s.review_date)}</p>` : ""}
        ${(s.source_url || s.url) ? `<a href="${escapeAttr(s.source_url || s.url)}" target="_blank" rel="noopener">Open source review</a>` : ""}
      </article>`).join("")
    : "<small>No external source matches are available.</small>";
}
function listItems(items, fallback) { return items && items.length ? items.map(x => `<li>${escapeHtml(x)}</li>`).join("") : `<li>${fallback}</li>`; }
function escapeHtml(v) { const d=document.createElement("div"); d.textContent=String(v); return d.innerHTML; }
function escapeAttr(v) { return escapeHtml(v).replace(/"/g,"&quot;"); }
function formatDate(v) { return v ? new Date(v).toLocaleString() : "Unknown time"; }

loadHistory();
