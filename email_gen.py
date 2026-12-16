"""
Email Draft Templates — full-screen auto-rotating carousel, white cards,
white icons, 3-line descriptions, active slide number in bottom navigation.

Run:  python email_templates_ui.py
Open: http://127.0.0.1:8000
"""

import json
import logging
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("email_templates_ui")

# ---------------------------------------------------------------------------
# Templates — each card has 3 distinct description lines related to its purpose
# ---------------------------------------------------------------------------
TEMPLATES = {
    "Job Application": {
        "num": "01",
        "icon": "briefcase",
        "accent": "#e85d04",
        "desc": [
            "Tailored for open roles",
            "Highlights skills & experience",
            "Ready for resume attachment",
        ],
        "subject": "Application for the open position",
        "body": (
            "Dear Hiring Manager,\n\n"
            "I am writing to express my strong interest in the open position at your company. "
            "With several years of experience in my field, I am confident that my skills and "
            "background align well with your team's needs.\n\n"
            "I have attached my resume for your review and would welcome the opportunity to "
            "discuss how I can contribute to your organization.\n\n"
            "Thank you for your time and consideration.\n\n"
            "Sincerely,\n[Your Name]"
        ),
    },
    "Meeting Request": {
        "num": "02",
        "icon": "calendar",
        "accent": "#d62839",
        "desc": [
            "Proposes a clear time slot",
            "Sets agenda & call duration",
            "Asks for calendar confirmation",
        ],
        "subject": "Request to schedule a meeting",
        "body": (
            "Hi [Name],\n\n"
            "I'd like to schedule a meeting to discuss our current priorities and next steps. "
            "Would you be available sometime this week for a 30-minute call?\n\n"
            "Please let me know a time that works for you, and I'll send a calendar invite.\n\n"
            "Best regards,\n[Your Name]"
        ),
    },
    "Follow-up": {
        "num": "03",
        "icon": "loop",
        "accent": "#2563eb",
        "desc": [
            "Checks on previous reply",
            "Keeps tone polite and brief",
            "Reopens stalled conversations",
        ],
        "subject": "Following up on our recent conversation",
        "body": (
            "Hi [Name],\n\n"
            "I wanted to follow up on our recent conversation and check whether you've had a "
            "chance to review the details we discussed.\n\n"
            "I'm happy to answer any questions or provide additional information. Looking "
            "forward to hearing from you.\n\n"
            "Best,\n[Your Name]"
        ),
    },
    "Thank You": {
        "num": "04",
        "icon": "star",
        "accent": "#f2b705",
        "desc": [
            "Expresses genuine gratitude",
            "Reinforces a positive impression",
            "Leaves door open for contact",
        ],
        "subject": "Thank you",
        "body": (
            "Dear [Name],\n\n"
            "Thank you so much for your time and support. I truly appreciate the opportunity "
            "and everything you've done.\n\n"
            "It meant a lot to me, and I look forward to staying in touch.\n\n"
            "Warm regards,\n[Your Name]"
        ),
    },
    "Apology": {
        "num": "05",
        "icon": "heart",
        "accent": "#7c3aed",
        "desc": [
            "Owns mistake directly",
            "Explains corrective action",
            "Rebuilds trust calmly",
        ],
        "subject": "My sincere apology",
        "body": (
            "Dear [Name],\n\n"
            "I sincerely apologize for the inconvenience caused. I understand this may have "
            "affected you, and I take full responsibility.\n\n"
            "I am taking steps to ensure this does not happen again. Please let me know if "
            "there is anything else I can do to make things right.\n\n"
            "Sincerely,\n[Your Name]"
        ),
    },
    "Sales Outreach": {
        "num": "06",
        "icon": "rocket",
        "accent": "#0f9d58",
        "desc": [
            "Leads with value idea",
            "Targets team workflow pain",
            "Invites short discovery call",
        ],
        "subject": "A quick idea for your team",
        "body": (
            "Hi [Name],\n\n"
            "I'm reaching out because I believe your team could benefit from a simpler, faster "
            "way to handle your workflow.\n\n"
            "We help teams like yours save time and reduce manual effort. Would you be open to "
            "a quick 15-minute call this week to explore whether this is a fit?\n\n"
            "Best regards,\n[Your Name]"
        ),
    },
    "Resignation": {
        "num": "07",
        "icon": "flag",
        "accent": "#0891b2",
        "desc": [
            "States last working day",
            "Thanks team for support",
            "Promises smooth handover",
        ],
        "subject": "Resignation notice",
        "body": (
            "Dear [Name],\n\n"
            "Please accept this letter as formal notice of my resignation from my position, "
            "effective [Last Working Day].\n\n"
            "I am grateful for the opportunities I've had here and for the support of my "
            "colleagues. I will do my best to ensure a smooth transition during my remaining time.\n\n"
            "Sincerely,\n[Your Name]"
        ),
    },
    "Invitation": {
        "num": "08",
        "icon": "bell",
        "accent": "#db2777",
        "desc": [
            "Names event & schedule",
            "Requests clear RSVP date",
            "Friendly invite tone",
        ],
        "subject": "You're invited",
        "body": (
            "Hi [Name],\n\n"
            "You're invited to join us for a special event. We'd love to have you there.\n\n"
            "Please RSVP at your earliest convenience so we can plan accordingly. Looking "
            "forward to seeing you!\n\n"
            "Best,\n[Your Name]"
        ),
    },
}

# Icons rendered in white (#ffffff)
ICONS = {
    "briefcase": '<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><path d="M3 13h18"/></svg>',
    "calendar": '<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/></svg>',
    "loop": '<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 2l4 4-4 4"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><path d="M7 22l-4-4 4-4"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/></svg>',
    "star": '<svg viewBox="0 0 24 24" width="26" height="26" fill="#ffffff"><path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1L12 2z"/></svg>',
    "heart": '<svg viewBox="0 0 24 24" width="26" height="26" fill="#ffffff"><path d="M12 21s-7.5-4.6-10-9.3C.5 8.2 2.6 4.5 6.2 4.5c2 0 3.7 1.1 4.8 2.8 1.1-1.7 2.8-2.8 4.8-2.8 3.6 0 5.7 3.7 4.2 7.2C19.5 16.4 12 21 12 21z"/></svg>',
    "rocket": '<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2.1 0-2.9-.8-.7-2.2-.7-3 .1z"/><path d="M12 15l-3-3c2.5-5 6.5-8.5 12-9-0.5 5.5-4 9.5-9 12z"/><path d="M9 12l-4 1 1-4 3-1"/><path d="M12 15l-1 4 4-1 1-3"/></svg>',
    "flag": '<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 22V4"/><path d="M4 4h13l-2 4 2 4H4"/></svg>',
    "bell": '<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/></svg>',
}

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Email Draft Templates</title>
<style>
  :root {
    --bg: #f4f4f2;
    --card: #ffffff;
    --text: #111111;
    --muted: #525252;
    --border: #e2e2df;
    --focus: #0b57d0;
  }
  * { box-sizing: border-box; }
  html, body { height: 100%; margin: 0; overflow: hidden; }
  body {
    font-family: 'Inter', system-ui, -apple-system, sans-serif;
    background: var(--bg);
    color: var(--text);
    display: flex; flex-direction: column;
    height: 100dvh;
  }

  .topbar {
    display: flex; align-items: center; justify-content: space-between;
    padding: .9rem 1.4rem; flex-shrink: 0;
  }
  .topbar h1 {
    font-size: clamp(1.1rem, 2vw, 1.35rem);
    font-weight: 800; letter-spacing: -.02em; margin: 0;
  }
  .topbar .hint { font-size: .85rem; color: var(--muted); }

  .stage {
    position: relative; flex: 1; min-height: 0;
    perspective: 1400px; overflow: hidden;
    display: flex; align-items: center; justify-content: center;
    padding-bottom: 5rem;
  }
  .carousel {
    position: relative;
    width: min(370px, 82vw);
    height: min(490px, 68vh);
    transform-style: preserve-3d;
    transition: transform .7s cubic-bezier(.22,.61,.36,1);
  }

  .card {
    position: absolute; inset: 0;
    appearance: none; border: 0;
    background: var(--card);
    border-radius: 28px;
    padding: 1.6rem;
    cursor: pointer; text-align: left;
    font: inherit; color: var(--text);
    display: flex; flex-direction: column;
    box-shadow: 0 18px 40px rgba(15, 23, 42, .10);
    transition: transform .6s cubic-bezier(.22,.61,.36,1), box-shadow .6s ease;
    backface-visibility: hidden;
  }
  .card:focus-visible { outline: 3px solid var(--focus); outline-offset: 4px; }

  .card-top { display: flex; align-items: center; justify-content: space-between; }
  .card-num {
    font-size: 2.4rem; font-weight: 800; letter-spacing: -.05em; line-height: 1;
  }
  .badge {
    width: 72px; height: 72px; flex-shrink: 0;
    display: flex; align-items: center; justify-content: center;
    clip-path: polygon(
      50% 0%, 58% 10%, 70% 5%, 74% 17%, 87% 16%, 87% 29%, 98% 33%, 94% 45%,
      100% 56%, 91% 64%, 94% 77%, 82% 81%, 80% 94%, 67% 91%, 60% 100%,
      50% 93%, 40% 100%, 33% 91%, 20% 94%, 18% 81%, 6% 77%, 9% 64%,
      0% 56%, 6% 45%, 2% 33%, 13% 29%, 13% 16%, 26% 17%, 30% 5%, 42% 10%
    );
  }
  .badge svg { width: 26px; height: 26px; }

  .card-title {
    font-size: 1.4rem; font-weight: 800; letter-spacing: -.02em;
    line-height: 1.15; margin-top: 1rem;
  }
  .card-accent {
    width: 44px; height: 6px; border-radius: 999px; margin-top: .7rem;
  }

  /* 3-line description list */
  .card-desc {
    margin: 1rem 0 0; padding: 0; list-style: none;
    display: flex; flex-direction: column; gap: .45rem;
  }
  .card-desc li {
    font-size: .88rem; line-height: 1.35; color: var(--muted);
    padding-left: 1.1rem; position: relative;
  }
  .card-desc li::before {
    content: ""; position: absolute; left: 0; top: .48em;
    width: 6px; height: 6px; border-radius: 50%;
    background: currentColor; opacity: .5;
  }

  /* ---- Bottom navigation with active number ---- */
  .controls {
    position: absolute; bottom: 1.1rem; left: 50%; transform: translateX(-50%);
    display: flex; gap: .65rem; align-items: center;
    background: rgba(255,255,255,.92);
    border: 1px solid var(--border);
    padding: .4rem .65rem; border-radius: 999px;
    backdrop-filter: blur(8px);
    box-shadow: 0 8px 24px rgba(15,23,42,.08);
  }
  .nav-btn {
    width: 38px; height: 38px; border-radius: 50%;
    border: 1px solid var(--border); background: #fff;
    cursor: pointer; font-size: 1.1rem; font-weight: 700;
    display: flex; align-items: center; justify-content: center;
    transition: background .15s ease;
  }
  .nav-btn:hover { background: #f1f1ef; }
  .nav-btn:focus-visible { outline: 3px solid var(--focus); outline-offset: 2px; }

  .dots { display: flex; gap: .35rem; align-items: center; padding: 0 .25rem; }
  .dot {
    width: 8px; height: 8px; border-radius: 50%;
    background: #c9c9c5; border: 0; padding: 0; cursor: pointer;
    transition: all .2s ease;
  }
  .dot.active { background: #111; width: 22px; border-radius: 999px; }
  .dot:focus-visible { outline: 3px solid var(--focus); outline-offset: 2px; }

  .counter {
    font-size: .88rem; font-weight: 800;
    font-variant-numeric: tabular-nums;
    padding: 0 .55rem; color: var(--text);
    white-space: nowrap;
  }
  .counter .total { color: var(--muted); font-weight: 600; }

  /* ---- Draft drawer ---- */
  .drawer {
    position: fixed; inset: 0; z-index: 20;
    display: flex; align-items: flex-end; justify-content: center;
    pointer-events: none;
  }
  .drawer.open { pointer-events: auto; }
  .drawer-backdrop {
    position: absolute; inset: 0; background: rgba(15,23,42,.35);
    opacity: 0; transition: opacity .25s ease;
  }
  .drawer.open .drawer-backdrop { opacity: 1; }
  .drawer-panel {
    position: relative; width: min(760px, 96vw);
    background: #fff; border-radius: 24px 24px 0 0;
    padding: 1.3rem 1.4rem 1.5rem;
    transform: translateY(100%);
    transition: transform .32s cubic-bezier(.22,.61,.36,1);
    max-height: 82dvh; overflow-y: auto;
    box-shadow: 0 -12px 40px rgba(15,23,42,.18);
  }
  .drawer.open .drawer-panel { transform: translateY(0); }
  .drawer-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: .7rem; }
  .drawer-title { font-weight: 800; font-size: 1.05rem; margin: 0; }
  .close-btn {
    width: 38px; height: 38px; border-radius: 50%; border: 1px solid var(--border);
    background: #fff; cursor: pointer; font-size: 1.1rem; font-weight: 700;
  }
  .close-btn:focus-visible { outline: 3px solid var(--focus); outline-offset: 2px; }
  .subject { font-weight: 800; margin-bottom: .6rem; }
  textarea {
    width: 100%; min-height: 220px; resize: vertical;
    padding: 1rem; border-radius: 14px;
    border: 1px solid #d9d9d6; background: #fafaf8; color: #111;
    font-family: ui-monospace, Menlo, monospace; font-size: .9rem; line-height: 1.55;
  }
  textarea:focus-visible { outline: 3px solid var(--focus); outline-offset: 2px; }
  .actions { display: flex; gap: .8rem; align-items: center; margin-top: .9rem; flex-wrap: wrap; }
  .copy {
    padding: .8rem 1.4rem; border-radius: 999px; border: 0;
    background: #111; color: #fff; font-weight: 700; font-size: .95rem; cursor: pointer;
  }
  .copy:focus-visible { outline: 3px solid var(--focus); outline-offset: 3px; }
  #status { font-size: .9rem; font-weight: 600; color: #166534; }

  .sr-only {
    position: absolute; width: 1px; height: 1px; overflow: hidden;
    clip: rect(0 0 0 0); white-space: nowrap;
  }
  @media (prefers-reduced-motion: reduce) {
    .carousel, .card, .drawer-panel, .drawer-backdrop, .dot { transition: none !important; }
  }
</style>
</head>
<body>
  <div class="topbar">
    <h1>Email Draft Templates</h1>
    <span class="hint">Auto-rotating · click a card to copy</span>
  </div>

  <div class="stage" id="stage">
    <div class="carousel" id="carousel" role="group" aria-label="Email templates carousel"></div>

    <div class="controls">
      <button type="button" class="nav-btn" id="prevBtn" aria-label="Previous template">‹</button>
      <div class="dots" id="dots" role="tablist" aria-label="Template dots"></div>
      <div class="counter" id="counter" aria-live="polite">
        <span id="currentNum">01</span> <span class="total">/ 08</span>
      </div>
      <button type="button" class="nav-btn" id="nextBtn" aria-label="Next template">›</button>
    </div>
  </div>

  <div class="drawer" id="drawer" aria-hidden="true">
    <div class="drawer-backdrop" id="backdrop"></div>
    <div class="drawer-panel" role="dialog" aria-modal="true" aria-labelledby="drawerTitle">
      <div class="drawer-head">
        <h2 class="drawer-title" id="drawerTitle">Draft</h2>
        <button class="close-btn" id="closeBtn" type="button" aria-label="Close draft">×</button>
      </div>
      <div class="subject" id="subjectLine"></div>
      <label for="draft" class="sr-only">Email draft text</label>
      <textarea id="draft" readonly aria-describedby="status"></textarea>
      <div class="actions">
        <button class="copy" id="copyBtn" type="button">Copy Draft</button>
        <span id="status" role="status" aria-live="polite"></span>
      </div>
    </div>
  </div>

<script>
const TEMPLATES = __TEMPLATES_JSON__;
const ICONS = __ICONS_JSON__;
const NAMES = Object.keys(TEMPLATES);

const carouselEl = document.getElementById('carousel');
const dotsEl = document.getElementById('dots');
const counterEl = document.getElementById('counter');
const currentNumEl = document.getElementById('currentNum');
const drawer = document.getElementById('drawer');
const backdrop = document.getElementById('backdrop');
const closeBtn = document.getElementById('closeBtn');
const subjectEl = document.getElementById('subjectLine');
const draftEl = document.getElementById('draft');
const copyBtn = document.getElementById('copyBtn');
const statusEl = document.getElementById('status');

let index = 0;
let timer = null;
let radius = 380;

function renderCards() {
  carouselEl.innerHTML = '';
  dotsEl.innerHTML = '';
  NAMES.forEach((name, i) => {
    const tpl = TEMPLATES[name];

    const card = document.createElement('button');
    card.type = 'button';
    card.className = 'card';
    card.setAttribute('aria-label', 'Open ' + name + ' draft');
    card.innerHTML = `
      <span class="card-top">
        <span class="card-num" style="color:${tpl.accent}">${tpl.num}</span>
        <span class="badge" style="background:${tpl.accent}" aria-hidden="true">${ICONS[tpl.icon] || ''}</span>
      </span>
      <span>
        <span class="card-title">${name}</span>
        <span class="card-accent" style="background:${tpl.accent}"></span>
      </span>
      <ul class="card-desc">
        ${tpl.desc.map(d => `<li>${d}</li>`).join('')}
      </ul>
    `;
    card.addEventListener('click', () => {
      if (i === index) openDraft(name);
      else goTo(i, true);
    });
    carouselEl.appendChild(card);

    const dot = document.createElement('button');
    dot.type = 'button';
    dot.className = 'dot';
    dot.setAttribute('aria-label', 'Go to ' + name);
    dot.addEventListener('click', () => goTo(i, true));
    dotsEl.appendChild(dot);
  });

  document.querySelector('#counter .total').textContent =
    '/ ' + String(NAMES.length).padStart(2, '0');
}

function updateRadius() {
  const w = carouselEl.offsetWidth || 320;
  radius = Math.max(260, w * 1.15);
}

function layout() {
  const cards = [...carouselEl.querySelectorAll('.card')];
  const n = cards.length;
  const step = 360 / n;

  cards.forEach((card, i) => {
    const angle = ((i - index) * step + 360) % 360;
    const rad = angle * Math.PI / 180;
    const x = Math.sin(rad) * radius;
    const z = Math.cos(rad) * radius - radius;
    const rotY = -rad * 180 / Math.PI;
    const depth = Math.cos(rad);

    card.style.transform =
      `translate3d(${x}px, 0, ${z}px) rotateY(${rotY}deg) scale(${0.85 + 0.15 * depth})`;
    card.style.opacity = depth > -0.2 ? 1 : 0;
    card.style.zIndex = Math.round(depth * 100);
    card.style.pointerEvents = depth > 0 ? 'auto' : 'none';
  });

  [...dotsEl.children].forEach((d, i) => d.classList.toggle('active', i === index));
  currentNumEl.textContent = TEMPLATES[NAMES[index]].num;
}

function goTo(i, user) {
  index = (i + NAMES.length) % NAMES.length;
  layout();
  if (user) restartAuto();
}

function next() { index = (index + 1) % NAMES.length; layout(); }
function prev() { index = (index - 1 + NAMES.length) % NAMES.length; layout(); }

function startAuto() {
  stopAuto();
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduced) return;
  timer = setInterval(next, 3200);
}
function stopAuto() { if (timer) clearInterval(timer); timer = null; }
function restartAuto() { startAuto(); }

function openDraft(name) {
  const tpl = TEMPLATES[name];
  subjectEl.textContent = tpl.subject;
  draftEl.value = `Subject: ${tpl.subject}\\n\\n${tpl.body}`;
  statusEl.textContent = '';
  drawer.classList.add('open');
  drawer.setAttribute('aria-hidden', 'false');
  stopAuto();
  setTimeout(() => copyBtn.focus(), 50);
}

function closeDraft() {
  drawer.classList.remove('open');
  drawer.setAttribute('aria-hidden', 'true');
  startAuto();
}

copyBtn.addEventListener('click', async () => {
  if (!draftEl.value) return;
  try {
    await navigator.clipboard.writeText(draftEl.value);
    statusEl.textContent = 'Copied to clipboard.';
    setTimeout(() => { statusEl.textContent = ''; }, 2000);
  } catch (err) {
    statusEl.textContent = 'Copy failed. Select text and press Ctrl+C.';
  }
});

closeBtn.addEventListener('click', closeDraft);
backdrop.addEventListener('click', closeDraft);
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && drawer.classList.contains('open')) closeDraft();
  else if (e.key === 'ArrowRight' && !drawer.classList.contains('open')) { next(); restartAuto(); }
  else if (e.key === 'ArrowLeft' && !drawer.classList.contains('open')) { prev(); restartAuto(); }
});

document.getElementById('nextBtn').addEventListener('click', () => { next(); restartAuto(); });
document.getElementById('prevBtn').addEventListener('click', () => { prev(); restartAuto(); });

window.addEventListener('resize', () => { updateRadius(); layout(); });

renderCards();
updateRadius();
layout();
startAuto();
</script>
</body>
</html>
"""


def render_page() -> bytes:
    templates_json = json.dumps(TEMPLATES).replace("</", "<\\/")
    icons_json = json.dumps(ICONS).replace("</", "<\\/")
    html = (
        HTML_PAGE
        .replace("__TEMPLATES_JSON__", templates_json)
        .replace("__ICONS_JSON__", icons_json)
    )
    return html.encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    server_version = "EmailTemplatesUI/1.0"

    def log_message(self, fmt, *args):
        logger.debug("%s - %s", self.address_string(), fmt % args)

    def do_GET(self):
        if urlparse(self.path).path in ("/", "/index.html"):
            body = render_page()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()


def main() -> None:
    host, port = "0.0.0.0", 8000
    server = ThreadingHTTPServer((host, port), Handler)
    logger.info("Serving on http://127.0.0.1:%d", port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()