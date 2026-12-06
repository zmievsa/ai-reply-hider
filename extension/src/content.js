(() => {
  "use strict";

  const api = globalThis.browser ?? globalThis.chrome;
  const Core = globalThis.AIReplyHiderCore;
  const Dom = globalThis.AIReplyHiderDom;
  const ROOT = document.documentElement;
  const HIDDEN_ATTR = "data-arh-hidden";
  const QUOTE_ATTR = "data-arh-hidden-quote";
  const REVEAL_ATTR = "data-arh-reveal";
  const STYLE_ID = "arh-style";
  const INDICATOR_TAG = "arh-indicator";
  // When this many posts are on the page and none has a readable author, X
  // has most likely changed its layout.
  const UNREADABLE_POST_THRESHOLD = 3;

  if (!Core || !Dom || ROOT.hasAttribute("data-arh-ready")) {
    return;
  }
  ROOT.setAttribute("data-arh-ready", "");

  let settings = Core.mergeSettings(null);
  let list = null;
  let matches = Core.buildMatcher(list, settings);
  let revealed = false;
  let panelOpen = false;
  let currentPath = location.pathname;
  let intent = Core.pageIntent(currentPath);
  // Posts hidden since the last navigation, keyed by post id, so scrolling
  // them out of X's virtual list doesn't lower the count.
  let hiddenOnPage = new Map();
  let unreadable = false;
  let scheduled = false;
  let indicator = null;
  // Keys for posts that show no permalink, so each is counted once.
  const anonymousKeys = new WeakMap();

  installStyle();

  api.storage.local.get(["settings", "list"]).then((stored) => {
    settings = Core.mergeSettings(stored.settings);
    list = stored.list || null;
    matches = Core.buildMatcher(list, settings);
    startObserving();
    schedule();
  });

  api.storage.onChanged.addListener((changes, area) => {
    if (area !== "local") {
      return;
    }
    if (changes.settings) {
      settings = Core.mergeSettings(changes.settings.newValue);
    }
    if (changes.list) {
      list = changes.list.newValue || null;
    }
    if (changes.settings || changes.list) {
      matches = Core.buildMatcher(list, settings);
      hiddenOnPage = new Map();
      schedule();
    }
  });

  function installStyle() {
    if (document.getElementById(STYLE_ID)) {
      return;
    }
    const style = document.createElement("style");
    style.id = STYLE_ID;
    style.textContent = `
      html:not([${REVEAL_ATTR}]) [${HIDDEN_ATTR}],
      html:not([${REVEAL_ATTR}]) [${QUOTE_ATTR}] { display: none !important; }
      html[${REVEAL_ATTR}] [${HIDDEN_ATTR}] > *,
      html[${REVEAL_ATTR}] [${QUOTE_ATTR}] {
        opacity: 0.5;
        outline: 2px dashed rgba(244, 33, 46, 0.7);
        outline-offset: -2px;
      }
      html[${REVEAL_ATTR}] [${HIDDEN_ATTR}] > *:hover,
      html[${REVEAL_ATTR}] [${QUOTE_ATTR}]:hover { opacity: 1; }
    `;
    (document.head || ROOT).append(style);
  }

  function startObserving() {
    const observer = new MutationObserver(schedule);
    observer.observe(ROOT, { childList: true, subtree: true });
    // X navigates with history.pushState, which no event reports to content
    // scripts; the path is compared on every pass instead.
    window.addEventListener("popstate", schedule);
    window.addEventListener("resize", schedule, { passive: true });
  }

  function schedule() {
    if (scheduled) {
      return;
    }
    scheduled = true;
    requestAnimationFrame(() => {
      scheduled = false;
      apply();
    });
  }

  function apply() {
    if (location.pathname !== currentPath) {
      currentPath = location.pathname;
      intent = Core.pageIntent(currentPath);
      hiddenOnPage = new Map();
      setRevealed(false);
    }

    const hiddenTargets = new Set();
    const hiddenQuotes = new Set();
    const posts = Dom.findPosts(document);
    let readable = 0;

    for (const post of posts) {
      const reading = Dom.readPost(post);
      if (reading.author) {
        readable += 1;
      }
      // The opened post and anything its own author quotes in it stay;
      // another listed account quoted inside it is still collapsed.
      const focal = Boolean(reading.id) && reading.id === intent.focalPostId;
      const exempt = focal && reading.author ? new Set([...intent.exempt, reading.author]) : intent.exempt;
      if (matches(reading.author, exempt)) {
        hiddenTargets.add(Dom.hideTarget(post));
        remember(reading.id || anonymousKey(post), reading.author);
        continue;
      }
      for (const quote of reading.quotes) {
        if (matches(quote.handle, exempt)) {
          hiddenQuotes.add(quote.box);
          remember(`quote:${quote.id}`, quote.handle);
        }
      }
    }

    syncAttribute(HIDDEN_ATTR, hiddenTargets);
    syncAttribute(QUOTE_ATTR, hiddenQuotes);
    unreadable = settings.enabled && posts.length >= UNREADABLE_POST_THRESHOLD && readable === 0;
    renderIndicator();
  }

  function anonymousKey(post) {
    if (!anonymousKeys.has(post)) {
      anonymousKeys.set(post, `post:${crypto.randomUUID()}`);
    }
    return anonymousKeys.get(post);
  }

  function remember(key, handle) {
    if (!hiddenOnPage.has(key)) {
      hiddenOnPage.set(key, handle);
    }
  }

  // Only touches elements whose state changed, so X's own rendering isn't
  // disturbed on every pass.
  function syncAttribute(name, targets) {
    for (const element of document.querySelectorAll(`[${name}]`)) {
      if (!targets.has(element)) {
        element.removeAttribute(name);
      }
    }
    for (const element of targets) {
      if (!element.hasAttribute(name)) {
        element.setAttribute(name, "");
      }
    }
  }

  function setRevealed(value) {
    revealed = value;
    ROOT.toggleAttribute(REVEAL_ATTR, revealed);
  }

  async function allow(handle) {
    const stored = await api.storage.local.get("settings");
    const next = Core.mergeSettings(stored.settings);
    next.allowlist = [...new Set([...next.allowlist, handle])].sort();
    await api.storage.local.set({ settings: next });
  }

  function renderIndicator() {
    const count = hiddenOnPage.size;
    if (count === 0 && !unreadable) {
      if (indicator) {
        indicator.remove();
        indicator = null;
      }
      return;
    }
    if (!indicator || !indicator.isConnected) {
      indicator = createIndicator();
    }
    const shadow = indicator.shadowRoot;
    const pill = shadow.querySelector(".pill");
    indicator.dataset.count = String(count);
    indicator.dataset.theme = pageIsLight() ? "light" : "dark";
    placeIndicator();
    pill.textContent = unreadable && count === 0 ? "Can't read posts" : `Hidden ${count}`;
    pill.title = unreadable && count === 0
      ? "AI Reply Hider can't find post authors on this page. X may have changed its layout."
      : `${count} posts from listed accounts are hidden on this page.`;
    pill.setAttribute("aria-expanded", String(panelOpen));

    const panel = shadow.querySelector(".panel");
    panel.hidden = !panelOpen;
    if (panelOpen) {
      renderPanel(panel);
    }
  }

  function renderPanel(panel) {
    const byHandle = new Map();
    for (const handle of hiddenOnPage.values()) {
      byHandle.set(handle, (byHandle.get(handle) || 0) + 1);
    }
    const reveal = panel.querySelector(".reveal");
    reveal.textContent = revealed ? "Hide them again" : "Show them on this page";
    const rows = panel.querySelector(".rows");
    rows.replaceChildren(
      ...[...byHandle].sort((a, b) => b[1] - a[1]).map(([handle, count]) => {
        const row = document.createElement("li");
        const name = document.createElement("a");
        name.href = `/${handle}`;
        name.textContent = `@${handle}`;
        const tally = document.createElement("span");
        tally.className = "tally";
        tally.textContent = count > 1 ? `×${count}` : "";
        const keep = document.createElement("button");
        keep.type = "button";
        keep.className = "allow";
        keep.dataset.handle = handle;
        keep.textContent = "Always show";
        row.append(name, tally, keep);
        return row;
      })
    );
  }

  function createIndicator() {
    const host = document.createElement(INDICATOR_TAG);
    const shadow = host.attachShadow({ mode: "open" });
    shadow.innerHTML = `
      <style>
        :host { all: initial; position: fixed; left: var(--arh-left, 16px); bottom: 16px; z-index: 2147483000;
          font: 13px/1.35 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
          --bg: #16181c; --fg: #e7e9ea; --muted: #8b98a5; --line: #2f3336; --accent: #1d9bf0; }
        :host([data-theme="light"]) { --bg: #ffffff; --fg: #0f1419; --muted: #536471; --line: #cfd9de; }
        @media (max-width: 700px) { :host { bottom: 72px; } }
        .pill { all: unset; cursor: pointer; padding: 6px 12px; border-radius: 999px;
          background: var(--bg); color: var(--fg); border: 1px solid var(--line);
          box-shadow: 0 1px 6px rgba(0, 0, 0, 0.25); font-weight: 600; }
        .pill:focus-visible, button:focus-visible, a:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
        .panel { position: absolute; left: 0; bottom: calc(100% + 8px); width: 280px; max-height: 60vh;
          overflow: auto; padding: 12px; border-radius: 12px; background: var(--bg); color: var(--fg);
          border: 1px solid var(--line); box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3); }
        .panel[hidden] { display: none; }
        p { margin: 0 0 10px; color: var(--muted); }
        .reveal { all: unset; cursor: pointer; display: block; width: 100%; box-sizing: border-box;
          text-align: center; padding: 7px; border-radius: 999px; background: var(--fg); color: var(--bg);
          font-weight: 600; margin-bottom: 10px; }
        ul { list-style: none; margin: 0; padding: 0; }
        li { display: flex; align-items: center; gap: 6px; padding: 5px 0; border-top: 1px solid var(--line); }
        li a { color: var(--fg); text-decoration: none; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
        li a:hover { text-decoration: underline; }
        .tally { color: var(--muted); flex: 1; }
        .allow { all: unset; cursor: pointer; color: var(--accent); font-size: 12px; white-space: nowrap; }
      </style>
      <button class="pill" type="button" aria-expanded="false"></button>
      <div class="panel" hidden role="dialog" aria-label="Hidden accounts">
        <p>Posts from accounts on the Blocked for AI Reply list. Nothing is blocked or muted on X.</p>
        <button class="reveal" type="button"></button>
        <ul class="rows"></ul>
      </div>
    `;
    shadow.querySelector(".pill").addEventListener("click", () => {
      panelOpen = !panelOpen;
      renderIndicator();
    });
    shadow.querySelector(".reveal").addEventListener("click", () => {
      setRevealed(!revealed);
      renderIndicator();
    });
    shadow.querySelector(".rows").addEventListener("click", (event) => {
      const button = event.target.closest(".allow");
      if (button) {
        void allow(button.dataset.handle);
      }
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && panelOpen) {
        panelOpen = false;
        renderIndicator();
      }
    });
    (document.body || ROOT).append(host);
    return host;
  }

  // Sit at the bottom-left corner of X's timeline column, clear of the side
  // navigation and its account button; fall back to the window corner.
  function placeIndicator() {
    const column = document.querySelector('[data-testid="primaryColumn"]') || document.querySelector("main");
    const rect = column ? column.getBoundingClientRect() : null;
    const left = rect && rect.width > 0 && rect.left >= 0 ? Math.round(rect.left + 12) : 16;
    if (indicator.style.getPropertyValue("--arh-left") !== `${left}px`) {
      indicator.style.setProperty("--arh-left", `${left}px`);
    }
  }

  function pageIsLight() {
    const color = getComputedStyle(document.body || ROOT).backgroundColor;
    const channels = (color.match(/\d+(\.\d+)?/g) || []).map(Number);
    if (channels.length < 3 || channels[3] === 0) {
      return false;
    }
    const [red, green, blue] = channels;
    return 0.299 * red + 0.587 * green + 0.114 * blue > 128;
  }
})();
