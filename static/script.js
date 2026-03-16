/* ══════════════════════════════════════════════════════════════
   GitHub Repo Analyzer - Client-Side Logic
   ══════════════════════════════════════════════════════════════ */

function fillExample(url) {
    document.getElementById("repo-input").value = url;
    document.getElementById("repo-input").focus();
}

function retryAnalysis() {
    document.getElementById("error-section").style.display = "none";
    document.getElementById("hero-section").style.display = "block";
    document.getElementById("repo-input").focus();
}

function resetView() {
    document.getElementById("results-section").style.display = "none";
    document.getElementById("hero-section").style.display = "block";
    document.getElementById("repo-input").value = "";
    document.getElementById("repo-input").focus();
    window.scrollTo({ top: 0, behavior: "smooth" });
}

// Loading step simulation
function animateLoadingSteps() {
    const steps = ["step-1", "step-2", "step-3"];
    let current = 0;

    function activateStep() {
        steps.forEach((id, idx) => {
            const el = document.getElementById(id);
            el.classList.remove("active", "done");
            if (idx < current) el.classList.add("done");
            if (idx === current) el.classList.add("active");
        });
        current++;
        if (current < steps.length) {
            setTimeout(activateStep, 5000);
        }
    }

    activateStep();
}

// Main analysis function
async function analyzeRepo() {
    const input = document.getElementById("repo-input");
    const url = input.value.trim();

    if (!url) {
        input.focus();
        input.style.outline = "2px solid #f85149";
        setTimeout(() => (input.style.outline = ""), 2000);
        return;
    }

    // Show loading
    document.getElementById("hero-section").style.display = "none";
    document.getElementById("error-section").style.display = "none";
    document.getElementById("results-section").style.display = "none";
    document.getElementById("loading-section").style.display = "block";
    document.getElementById("analyze-btn").disabled = true;

    // Reset steps
    ["step-1", "step-2", "step-3"].forEach((id) => {
        const el = document.getElementById(id);
        el.classList.remove("active", "done");
    });
    animateLoadingSteps();

    try {
        const response = await fetch("/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ url }),
        });

        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || "Analysis failed. Please try again.");
        }

        const data = await response.json();
        renderResults(data);
    } catch (error) {
        showError(error.message);
    } finally {
        document.getElementById("analyze-btn").disabled = false;
    }
}

function showError(message) {
    document.getElementById("loading-section").style.display = "none";
    document.getElementById("error-section").style.display = "block";
    document.getElementById("error-message").textContent = message;
}

function renderResults(data) {
    const { owner, repo, repo_url, analysis } = data;

    // Hide loading, show results
    document.getElementById("loading-section").style.display = "none";
    document.getElementById("results-section").style.display = "block";

    // Repo header
    document.getElementById("owner-link").textContent = owner || "";
    document.getElementById("owner-link").href = `https://github.com/${owner}`;
    document.getElementById("repo-link").textContent = repo || "";
    document.getElementById("repo-link").href = repo_url || "#";

    // AI Analysis (Markdown)
    const analysisEl = document.getElementById("analysis-content");
    if (typeof marked !== "undefined") {
        analysisEl.innerHTML = marked.parse(analysis || "No analysis available.");
    } else {
        analysisEl.innerHTML = `<pre style="white-space: pre-wrap;">${escapeHtml(analysis)}</pre>`;
    }

    // Scroll to results
    window.scrollTo({ top: 0, behavior: "smooth" });
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

// Enter key to analyze
document.addEventListener("DOMContentLoaded", () => {
    const input = document.getElementById("repo-input");
    input.addEventListener("keydown", (e) => {
        if (e.key === "Enter") {
            e.preventDefault();
            analyzeRepo();
        }
    });
});
