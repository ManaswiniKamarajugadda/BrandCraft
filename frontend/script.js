/**
 * BrandCraft – Frontend JavaScript
 * Handles all API calls to the FastAPI backend and UI updates.
 * Uses the Fetch API for HTTP requests.
 */

// ── Configuration ─────────────────────────────────────────────
const API_BASE = "http://localhost:8000"; // FastAPI backend URL

// Global state: persisted brief + chat history
let savedBrief = {};
let chatHistory = []; // Array of {role, content} objects


// ═══════════════════════════════════════════════════════════════
// SECTION 1 – BRIEF / IDEA FORM
// ═══════════════════════════════════════════════════════════════

/**
 * Save the user's brand brief to global state for use in other sections.
 */
function saveBrief() {
  savedBrief = {
    businessIdea: document.getElementById("businessIdea").value.trim(),
    industry: document.getElementById("industry").value.trim(),
    targetAudience: document.getElementById("targetAudience").value.trim(),
    keywords: document.getElementById("keywords").value.trim(),
  };

  if (!savedBrief.businessIdea) {
    showToast("⚠️ Please fill in at least the Business Idea field.");
    return;
  }

  // Auto-fill brand name fields in other sections
  document.getElementById("contentAudience").value = savedBrief.targetAudience;

  const status = document.getElementById("saveStatus");
  status.textContent = "✓ Brief saved!";
  status.classList.add("visible");

  showToast("✓ Brief saved! Moving to Brand Identity...");

  // Auto-redirect to next page after a short delay
  setTimeout(() => {
    status.classList.remove("visible");
    showPage('brand-names');
  }, 1000);
}


// ═══════════════════════════════════════════════════════════════
// SECTION 2 – BRAND NAME GENERATOR
// ═══════════════════════════════════════════════════════════════

async function generateBrandNames() {
  // Use saved brief or fall back to current field values
  const businessIdea = savedBrief.businessIdea || document.getElementById("businessIdea").value.trim();
  const industry = savedBrief.industry || document.getElementById("industry").value.trim();
  const targetAudience = savedBrief.targetAudience || document.getElementById("targetAudience").value.trim();
  const keywords = savedBrief.keywords || document.getElementById("keywords").value.trim();

  if (!businessIdea || !industry || !targetAudience) {
    showToast("⚠️ Please fill in Business Idea, Industry, and Target Audience first.");
    return;
  }

  showLoader("namesLoader");
  hideElement("namesResult");

  try {
    const response = await fetch(`${API_BASE}/generate-brand-name`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ business_idea: businessIdea, industry, target_audience: targetAudience, keywords })
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || "API Error");
    }

    const data = await response.json();
    renderBrandNames(data);

  } catch (error) {
    showToast(`❌ Error: ${error.message}`);
    console.error("Brand name generation error:", error);
  } finally {
    hideLoader("namesLoader");
  }
}

/**
 * Render brand name cards and description.
 */
function renderBrandNames(data) {
  const grid = document.getElementById("namesGrid");
  grid.innerHTML = "";

  const names = data.brand_names || [];
  const taglines = data.taglines || [];

  names.forEach((name, i) => {
    const card = document.createElement("div");
    card.className = "name-card";
    card.style.animationDelay = `${i * 0.06}s`;
    card.innerHTML = `
      <h4>${escapeHtml(name)}</h4>
      <p>${escapeHtml(taglines[i] || "")}</p>
    `;
    // Clicking a name card auto-fills logo and content sections
    card.addEventListener("click", () => {
      document.querySelectorAll(".name-card").forEach(c => c.classList.remove("selected"));
      card.classList.add("selected");
      document.getElementById("kitBrandName").value = name;
      document.getElementById("contentBrandName").value = name;
      document.getElementById("contentTagline").value = taglines[i] || "";
      showToast(`✓ "${name}" selected for Brand Kit & Content sections.`);
    });
    grid.appendChild(card);
  });

  const descBox = document.getElementById("brandDescBox");
  descBox.textContent = data.brand_description || "";

  showElement("namesResult");
}


// ═══════════════════════════════════════════════════════════════
// SECTION 3 – BRAND KIT GENERATOR
// ═══════════════════════════════════════════════════════════════

async function generateBrandKit() {
  const brandName = document.getElementById("kitBrandName").value.trim();
  const tone = document.getElementById("kitTone").value;
  const businessIdea = savedBrief.businessIdea || "";
  const industry = savedBrief.industry || "";

  if (!brandName) {
    showToast("⚠️ Please enter a Brand Name first.");
    return;
  }

  showLoader("kitLoader");
  hideElement("kitResult");

  try {
    const response = await fetch(`${API_BASE}/generate-brand-kit`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ brand_name: brandName, tone, business_idea: businessIdea, industry })
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || "API Error");
    }

    const data = await response.json();

    // 1. Render Strategy Components
    document.getElementById("kitMission").textContent = data.mission_vision || "";

    // Personality Traits
    const traitsList = document.getElementById("kitTraits");
    traitsList.innerHTML = "";
    (data.brand_personality || []).forEach(trait => {
      const span = document.createElement("span");
      span.className = "trait-tag";
      span.textContent = trait;
      traitsList.appendChild(span);
    });

    // Core Values
    const valuesList = document.getElementById("kitValues");
    valuesList.innerHTML = "";
    (data.core_values || []).forEach(v => {
      const li = document.createElement("li");
      li.textContent = v;
      valuesList.appendChild(li);
    });

    // Tone
    document.getElementById("kitToneDo").textContent = data.tone_guidelines?.do || "";
    document.getElementById("kitToneDont").textContent = data.tone_guidelines?.dont || "";

    // 2. Render Visual Guide
    const colorGrid = document.getElementById("kitColors");
    colorGrid.innerHTML = "";
    (data.visual_kit?.colors || []).forEach(c => {
      const item = document.createElement("div");
      item.className = "swatch-item";
      item.innerHTML = `
        <div class="swatch-circle" style="background: ${c.hex}"></div>
        <div class="swatch-info">
          <b>${c.name}</b>
          <span>${c.hex} • ${c.use_case}</span>
        </div>
      `;
      colorGrid.appendChild(item);
    });

    document.getElementById("kitTypoHeader").textContent = data.visual_kit?.typography_header || "";
    document.getElementById("kitTypoBody").textContent = data.visual_kit?.typography_body || "";

    showElement("kitResult");

  } catch (error) {
    showToast(`❌ Kit Error: ${error.message}`);
    console.error("Brand kit generation error:", error);
  } finally {
    hideLoader("kitLoader");
  }
}

// showSocialTab removed - no longer relevant with identity pivot


// ═══════════════════════════════════════════════════════════════
// SECTION 4 – CONTENT GENERATOR
// ═══════════════════════════════════════════════════════════════

async function generateContent() {
  const brandName = document.getElementById("contentBrandName").value.trim();
  const tagline = document.getElementById("contentTagline").value.trim();
  const productService = document.getElementById("productService").value.trim();
  const targetAudience = document.getElementById("contentAudience").value.trim();
  const tone = document.getElementById("contentTone").value;
  const industry = savedBrief.industry || "";

  if (!brandName || !productService || !targetAudience) {
    showToast("⚠️ Please fill Brand Name, Product/Service, and Target Audience.");
    return;
  }

  showLoader("contentLoader");
  hideElement("contentResult");

  try {
    const response = await fetch(`${API_BASE}/generate-content`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        brand_name: brandName, tagline, product_service: productService,
        target_audience: targetAudience, tone, industry
      })
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || "API Error");
    }

    const data = await response.json();

    document.getElementById("brandStoryText").textContent = data.brand_story || "";
    document.getElementById("sloganText").textContent = data.marketing_slogan || "";
    document.getElementById("instaText").textContent = data.instagram_caption || "";
    document.getElementById("productText").textContent = data.product_description || "";
    document.getElementById("adText").textContent = data.ad_copy || "";

    // Show the first tab by default
    showTab("storyTab", document.querySelector(".tab-btn"));
    showElement("contentResult");

  } catch (error) {
    showToast(`❌ Content Error: ${error.message}`);
    console.error("Content generation error:", error);
  } finally {
    hideLoader("contentLoader");
  }
}

/**
 * Switch between content tabs.
 */
function showTab(tabId, clickedBtn) {
  document.querySelectorAll(".tab-content").forEach(t => t.classList.add("hidden"));
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));

  document.getElementById(tabId).classList.remove("hidden");
  if (clickedBtn) clickedBtn.classList.add("active");
}


// ═══════════════════════════════════════════════════════════════
// SECTION 5 – SENTIMENT ANALYSIS
// ═══════════════════════════════════════════════════════════════

async function analyzeSentiment() {
  const text = document.getElementById("reviewText").value.trim();

  if (!text) {
    showToast("⚠️ Please enter a customer review to analyze.");
    return;
  }

  showLoader("sentimentLoader");
  hideElement("sentimentResult");

  try {
    const response = await fetch(`${API_BASE}/analyze-sentiment`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text })
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || "API Error");
    }

    const data = await response.json();
    renderSentiment(data);

  } catch (error) {
    showToast(`❌ Sentiment Error: ${error.message}`);
    console.error("Sentiment analysis error:", error);
  } finally {
    hideLoader("sentimentLoader");
  }
}

/**
 * Render the sentiment result with animated confidence bar.
 */
function renderSentiment(data) {
  const label = data.result?.label || "Unknown";
  const score = data.result?.score || 0;
  const pct = data.result?.confidence_percent || "0%";
  const summary = data.summary || "";

  const emojiMap = { Positive: "😊", Negative: "😞", Neutral: "😐" };
  const emoji = emojiMap[label] || "🤔";

  document.getElementById("sentimentEmoji").textContent = emoji;
  document.getElementById("sentimentLabel").textContent = label;
  document.getElementById("sentimentLabel").className = `sentiment-label ${label.toLowerCase()}`;
  document.getElementById("confidencePct").textContent = pct;
  document.getElementById("sentimentSummary").textContent = summary;

  // Animate confidence bar fill
  const fill = document.getElementById("confidenceFill");
  fill.style.width = "0%";
  showElement("sentimentResult");

  requestAnimationFrame(() => {
    setTimeout(() => {
      fill.style.width = `${Math.round(score * 100)}%`;
      // Color the bar by sentiment
      fill.style.background = label === "Positive" ? "#4ade80" :
        label === "Negative" ? "#f87171" : "#f0a500";
    }, 100);
  });
}


// ═══════════════════════════════════════════════════════════════
// SECTION 6 – BRANDING ASSISTANT CHAT
// ═══════════════════════════════════════════════════════════════

/**
 * Send a message to the branding assistant chatbot.
 */
async function sendChatMessage() {
  const input = document.getElementById("chatInput");
  const message = input.value.trim();
  if (!message) return;

  // Clear input and disable send button
  input.value = "";
  autoResizeTextarea(input);

  const sendBtn = document.getElementById("chatSendBtn");
  sendBtn.disabled = true;

  // Append user message to chat
  appendChatMessage("user", message);

  // Show typing indicator
  const typingId = appendTypingIndicator();

  try {
    const response = await fetch(`${API_BASE}/branding-assistant`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message,
        conversation_history: chatHistory
      })
    });

    if (!response.ok) {
      const err = await response.json().catch(() => ({ detail: "Network or Server Error" }));
      throw new Error(err.detail || "API Error");
    }

    const data = await response.json();

    // Update local history
    chatHistory = data.conversation_history || chatHistory;

    // Remove typing indicator and show reply
    removeTypingIndicator(typingId);
    appendChatMessage("assistant", data.reply);

    // Hide suggestion chips after first real message
    const suggestions = document.getElementById("chatSuggestions");
    if (suggestions) suggestions.style.display = "none";

  } catch (error) {
    console.error("Chatbot Error:", error);
    removeTypingIndicator(typingId);
    appendChatMessage("assistant", `⚠️ ${error.message}`);
  } finally {
    sendBtn.disabled = false;
    input.focus();
  }
}

/**
 * Append a message bubble to the chat window.
 */
function appendChatMessage(role, content) {
  const chatWindow = document.getElementById("chatWindow");

  const msgDiv = document.createElement("div");
  msgDiv.className = `chat-message ${role === "user" ? "user-msg" : "assistant-msg"}`;

  const avatarChar = role === "user" ? "U" : "A";
  const formattedContent = content.replace(/\n/g, "<br/>");

  msgDiv.innerHTML = `
    <div class="msg-avatar">${avatarChar}</div>
    <div class="msg-bubble"><p>${formattedContent}</p></div>
  `;

  chatWindow.appendChild(msgDiv);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

/**
 * Show animated typing indicator while waiting for the assistant.
 */
function appendTypingIndicator() {
  const chatWindow = document.getElementById("chatWindow");
  const id = "typing-" + Date.now();

  const typingDiv = document.createElement("div");
  typingDiv.className = "chat-message assistant-msg typing-indicator";
  typingDiv.id = id;
  typingDiv.innerHTML = `
    <div class="msg-avatar">A</div>
    <div class="msg-bubble">
      <div class="typing-dot"></div>
      <div class="typing-dot"></div>
      <div class="typing-dot"></div>
    </div>
  `;

  chatWindow.appendChild(typingDiv);
  chatWindow.scrollTop = chatWindow.scrollHeight;
  return id;
}

function removeTypingIndicator(id) {
  const el = document.getElementById(id);
  if (el) el.remove();
}

/**
 * Handle suggestion chip clicks — prefill the chat input and send.
 */
function sendSuggestion(chipEl) {
  const text = chipEl.textContent.trim();
  document.getElementById("chatInput").value = text;
  sendChatMessage();
}

/**
 * Send chat message on Enter key (Shift+Enter for newline).
 */
function handleChatKey(event) {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    sendChatMessage();
  }
  autoResizeTextarea(event.target);
}

/** Auto-resize the chat textarea as user types. */
function autoResizeTextarea(textarea) {
  textarea.style.height = "auto";
  textarea.style.height = Math.min(textarea.scrollHeight, 120) + "px";
}

// Removed duplicate listeners outside DOMContentLoaded


// ═══════════════════════════════════════════════════════════════
// NAVIGATION & PAGE MANAGEMENT
// ═══════════════════════════════════════════════════════════════

/**
 * Switch between the main "pages" (sections) of the app.
 */
function showPage(pageId) {
  const sections = document.querySelectorAll('.section, .hero');
  const navLinks = document.querySelectorAll('.nav-link');

  // Hide all sections with a slight delay if they are already visible to ensure transition
  sections.forEach(s => {
    s.classList.remove('active');
  });

  // Show the target section
  const target = document.getElementById(pageId) || document.querySelector(`.hero`);
  if (target) {
    target.classList.add('active');
  }

  // Update nav link active state
  navLinks.forEach(link => {
    link.classList.remove('active');
    if (link.getAttribute('href') === `#${pageId}`) {
      link.classList.add('active');
    }
  });

  // Scroll to top of the new "page"
  window.scrollTo({ top: 0, behavior: 'instant' });
}


// ═══════════════════════════════════════════════════════════════
// UTILITY FUNCTIONS
// ═══════════════════════════════════════════════════════════════

function showLoader(id) { document.getElementById(id).style.display = "flex"; }
function hideLoader(id) { document.getElementById(id).style.display = "none"; }
function showElement(id) { document.getElementById(id).style.display = "block"; }
function hideElement(id) { document.getElementById(id).style.display = "none"; }

/**
 * Prevent XSS by escaping HTML special characters.
 */
function escapeHtml(str) {
  const div = document.createElement("div");
  div.appendChild(document.createTextNode(str || ""));
  return div.innerHTML;
}

/**
 * Show a brief toast notification at the bottom-right of the screen.
 */
function showToast(message, duration = 3500) {
  const toast = document.getElementById("toast");
  toast.textContent = message;
  toast.classList.add("show");
  setTimeout(() => toast.classList.remove("show"), duration);
}


// ── On page load ───────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  // Initial page state
  showPage('hero');

  // Stagger hero animations
  const heroContent = document.querySelector(".hero-content");
  if (heroContent) {
    heroContent.style.opacity = "0";
    heroContent.style.transform = "translateY(20px)";
    heroContent.style.transition = "opacity 0.8s ease, transform 0.8s ease";
    setTimeout(() => {
      heroContent.style.opacity = "1";
      heroContent.style.transform = "translateY(0)";
    }, 200);
  }

  // Intercept nav link clicks and CTA buttons to use showPage logic
  document.querySelectorAll('.nav-link, .cta-btn').forEach(link => {
    link.addEventListener('click', (e) => {
      const href = link.getAttribute('href');
      if (href && href.startsWith('#')) {
        e.preventDefault();
        const id = href.substring(1).split('?')[0];
        showPage(id);
      }
    });
  });

  console.log("🚀 BrandCraft navigation system ready.");
});