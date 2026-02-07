const API_URL = "http://localhost:8000";

// ─── DOM Elements ────────────────────────────────────────────────
const chatArea = document.getElementById("chatArea");
const queryInput = document.getElementById("queryInput");
const sendBtn = document.getElementById("sendBtn");
const welcomeMsg = document.getElementById("welcomeMsg");
const healthDot = document.getElementById("healthDot");
const logsBtn = document.getElementById("logsBtn");
const statsBtn = document.getElementById("statsBtn");

// ─── Event Listeners ─────────────────────────────────────────────
queryInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        sendQuery();
    }
});

queryInput.addEventListener("input", () => {
    queryInput.style.height = "auto";
    queryInput.style.height = Math.min(queryInput.scrollHeight, 120) + "px";
});

logsBtn.addEventListener("click", () => openLogs());
statsBtn.addEventListener("click", () => openStats());

// Health check on load
checkHealth();
setInterval(checkHealth, 30000);

// ─── Core Functions ──────────────────────────────────────────────

async function sendQuery() {
    const query = queryInput.value.trim();
    if (!query) return;

    // Hide welcome message
    if (welcomeMsg) welcomeMsg.style.display = "none";

    // Add user message
    appendUserMessage(query);
    queryInput.value = "";
    queryInput.style.height = "auto";
    sendBtn.disabled = true;

    // Show typing indicator
    const typingEl = appendTypingIndicator();

    try {
        const response = await fetch(`${API_URL}/query`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query }),
        });

        if (!response.ok) {
            const err = await response.json().catch(() => ({}));
            throw new Error(err.detail || `HTTP ${response.status}`);
        }

        const data = await response.json();
        typingEl.remove();
        appendAssistantMessage(data);
    } catch (error) {
        typingEl.remove();
        appendErrorMessage(error.message);
    } finally {
        sendBtn.disabled = false;
        queryInput.focus();
    }
}

function sendExample(btn) {
    queryInput.value = btn.textContent;
    sendQuery();
}

// ─── Message Rendering ───────────────────────────────────────────

function appendUserMessage(text) {
    const div = document.createElement("div");
    div.className = "message message-user";
    div.innerHTML = `<div class="bubble">${escapeHtml(text)}</div>`;
    chatArea.appendChild(div);
    scrollToBottom();
}

function appendAssistantMessage(data) {
    const div = document.createElement("div");
    div.className = "message message-assistant";

    const routeClass = getRouteClass(data.route);
    const routeIcon = getRouteIcon(data.route);
    const routeLabel = getRouteLabel(data.route);

    let html = `
        <div class="route-info">
            <span class="route-badge ${routeClass}">${routeIcon} ${routeLabel}</span>
            <span class="confidence-badge">Confidence: ${(data.confidence * 100).toFixed(0)}%</span>
            ${data.groundedness_check !== null ? `
                <span class="groundedness-badge ${data.groundedness_check ? 'grounded' : 'ungrounded'}">
                    ${data.groundedness_check ? '✓ Grounded' : '✗ Not Grounded'}
                </span>
            ` : ''}
        </div>
        <div class="bubble">${formatAnswer(data.answer)}</div>
    `;

    // Reasoning trace
    html += `
        <details class="reasoning-trace">
            <summary>🔍 Reasoning Trace</summary>
            <div class="trace-content">${escapeHtml(data.routing_reasoning)}</div>
        </details>
    `;

    // Sources (RAG chunks)
    if (data.sources && data.sources.length > 0) {
        html += `<details class="sources-list"><summary>📄 Sources (${data.sources.length} chunks)</summary>`;
        data.sources.forEach((s) => {
            html += `
                <div class="source-item">
                    <span class="source-file">${escapeHtml(s.source)}</span>
                    <span class="source-score">Score: ${(s.relevance_score * 100).toFixed(1)}%</span>
                    <div class="source-text">${escapeHtml(s.content.substring(0, 200))}...</div>
                </div>
            `;
        });
        html += `</details>`;
    }

    // Tool calls
    if (data.tool_calls && data.tool_calls.length > 0) {
        data.tool_calls.forEach((tc) => {
            html += `
                <div class="tool-call-info">
                    <span class="tool-name">🔧 ${escapeHtml(tc.tool_name)}</span>
                    <span>(${escapeHtml(JSON.stringify(tc.arguments))})</span>
                    <span> → ${tc.success ? '✓' : '✗'}</span>
                </div>
            `;
        });
    }

    // Guardrails applied
    if (data.guardrails_applied && data.guardrails_applied.length > 0) {
        html += `<div class="guardrails-info">`;
        data.guardrails_applied.forEach((g) => {
            html += `<span class="guardrail-tag">🛡 ${escapeHtml(g)}</span>`;
        });
        html += `</div>`;
    }

    // Feedback buttons
    html += `
        <div class="feedback-row">
            <button class="feedback-btn" onclick="sendFeedback('${data.request_id}', 'positive', this)" title="Helpful">👍</button>
            <button class="feedback-btn" onclick="sendFeedback('${data.request_id}', 'negative', this)" title="Not helpful">👎</button>
        </div>
    `;

    div.innerHTML = html;
    chatArea.appendChild(div);
    scrollToBottom();
}

function appendTypingIndicator() {
    const div = document.createElement("div");
    div.className = "message message-assistant";
    div.innerHTML = `
        <div class="typing-indicator">
            <span></span><span></span><span></span>
        </div>
    `;
    chatArea.appendChild(div);
    scrollToBottom();
    return div;
}

function appendErrorMessage(error) {
    const div = document.createElement("div");
    div.className = "message message-assistant";
    div.innerHTML = `
        <div class="route-info">
            <span class="route-badge refuse">⚠ Error</span>
        </div>
        <div class="bubble" style="border-color: var(--red);">
            Failed to get a response: ${escapeHtml(error)}
            <br><small style="color: var(--text-muted);">Make sure the backend is running on ${API_URL}</small>
        </div>
    `;
    chatArea.appendChild(div);
    scrollToBottom();
}

// ─── Feedback ────────────────────────────────────────────────────

async function sendFeedback(requestId, feedback, btn) {
    const row = btn.parentElement;
    const buttons = row.querySelectorAll(".feedback-btn");

    try {
        await fetch(`${API_URL}/feedback`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ request_id: requestId, feedback }),
        });

        buttons.forEach((b) => {
            b.disabled = true;
            b.classList.remove("selected-positive", "selected-negative");
        });
        btn.classList.add(feedback === "positive" ? "selected-positive" : "selected-negative");
    } catch (e) {
        console.error("Feedback error:", e);
    }
}

// ─── Logs & Stats Modals ─────────────────────────────────────────

async function openLogs() {
    const modal = document.getElementById("logsModal");
    const content = document.getElementById("logsContent");
    modal.classList.add("active");
    content.innerHTML = '<p class="loading">Loading logs...</p>';

    try {
        const res = await fetch(`${API_URL}/logs?limit=30`);
        const data = await res.json();

        if (!data.logs || data.logs.length === 0) {
            content.innerHTML = '<p class="loading">No logs yet. Send a query first.</p>';
            return;
        }

        content.innerHTML = data.logs
            .reverse()
            .map((log) => `
                <div class="log-entry">
                    <span class="log-time">${new Date(log.timestamp).toLocaleString()}</span>
                    &nbsp;|&nbsp;
                    <span class="log-route" style="color: ${getRouteColor(log.route)}">${log.route}</span>
                    &nbsp;|&nbsp;
                    Confidence: ${(log.confidence * 100).toFixed(0)}%
                    &nbsp;|&nbsp;
                    Chunks: ${log.chunks_retrieved}
                    &nbsp;|&nbsp;
                    Tools: ${log.tools_used?.join(", ") || "none"}
                    ${log.guardrails_applied?.length ? `<br>Guardrails: ${log.guardrails_applied.join(", ")}` : ""}
                </div>
            `)
            .join("");
    } catch (e) {
        content.innerHTML = `<p class="loading">Error loading logs: ${e.message}</p>`;
    }
}

async function openStats() {
    const modal = document.getElementById("statsModal");
    const content = document.getElementById("statsContent");
    modal.classList.add("active");
    content.innerHTML = '<p class="loading">Loading stats...</p>';

    try {
        const res = await fetch(`${API_URL}/feedback/stats`);
        const data = await res.json();

        content.innerHTML = `
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-value">${data.total}</div>
                    <div class="stat-label">Total Feedback</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" style="color: var(--green)">👍 ${data.positive}</div>
                    <div class="stat-label">Positive</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" style="color: var(--red)">👎 ${data.negative}</div>
                    <div class="stat-label">Negative</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${(data.satisfaction_rate * 100).toFixed(0)}%</div>
                    <div class="stat-label">Satisfaction Rate</div>
                </div>
            </div>
            <h3 style="margin-bottom: 10px; font-size: 14px;">How Feedback Improves the System</h3>
            <div class="log-entry" style="font-family: inherit;">
                <p><strong>1. Routing Accuracy:</strong> Negative feedback on routed queries identifies misclassified routes — e.g., a factual question routed to SMALL_TALK.</p>
                <p style="margin-top:6px"><strong>2. RAG Quality:</strong> Thumbs-down on RAG answers flags retrieval gaps or poor chunking, guiding document improvements.</p>
                <p style="margin-top:6px"><strong>3. Tool Reliability:</strong> Feedback on tool responses highlights argument parsing errors or missing data entries.</p>
                <p style="margin-top:6px"><strong>4. Guardrail Tuning:</strong> False refusals (negative feedback on OUT_OF_SCOPE) signal overly aggressive blocking rules.</p>
                <p style="margin-top:6px"><strong>5. Confidence Calibration:</strong> Correlation of feedback with confidence scores helps tune thresholds over time.</p>
            </div>
        `;
    } catch (e) {
        content.innerHTML = `<p class="loading">Error loading stats: ${e.message}</p>`;
    }
}

function closeModal(id) {
    document.getElementById(id).classList.remove("active");
}

// Close modal on overlay click
document.querySelectorAll(".modal-overlay").forEach((overlay) => {
    overlay.addEventListener("click", (e) => {
        if (e.target === overlay) overlay.classList.remove("active");
    });
});

// ─── Health Check ────────────────────────────────────────────────

async function checkHealth() {
    try {
        const res = await fetch(`${API_URL}/health`);
        const data = await res.json();
        healthDot.className = "health-dot online";
        healthDot.title = `Backend online (${data.model})`;
    } catch {
        healthDot.className = "health-dot offline";
        healthDot.title = "Backend offline";
    }
}

// ─── Utilities ───────────────────────────────────────────────────

function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
}

function formatAnswer(text) {
    // Basic markdown-like formatting
    let html = escapeHtml(text);
    html = html.replace(/\n/g, "<br>");
    html = html.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");
    html = html.replace(/`(.*?)`/g, "<code>$1</code>");
    return html;
}

function scrollToBottom() {
    chatArea.scrollTop = chatArea.scrollHeight;
}

function getRouteClass(route) {
    const map = {
        FACT_FROM_DOCS: "fact",
        STRUCTURED_DATA: "tool",
        SMALL_TALK: "talk",
        OUT_OF_SCOPE: "refuse",
    };
    return map[route] || "refuse";
}

function getRouteIcon(route) {
    const map = {
        FACT_FROM_DOCS: "📄",
        STRUCTURED_DATA: "🔧",
        SMALL_TALK: "💬",
        OUT_OF_SCOPE: "🚫",
    };
    return map[route] || "❓";
}

function getRouteLabel(route) {
    const map = {
        FACT_FROM_DOCS: "RAG",
        STRUCTURED_DATA: "Tool Call",
        SMALL_TALK: "Small Talk",
        OUT_OF_SCOPE: "Refused",
    };
    return map[route] || route;
}

function getRouteColor(route) {
    const map = {
        FACT_FROM_DOCS: "var(--blue, #3b82f6)",
        STRUCTURED_DATA: "var(--green, #2dd4a8)",
        SMALL_TALK: "var(--orange, #f5a623)",
        OUT_OF_SCOPE: "var(--red, #ef4444)",
        BLOCKED: "var(--red, #ef4444)",
    };
    return map[route] || "#999";
}
