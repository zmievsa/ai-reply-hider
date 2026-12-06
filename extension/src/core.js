// Pure logic shared by the background worker, the content script and the popup.
// Nothing here touches extension APIs, so tests can load it into a plain page.
((root) => {
  "use strict";

  const LIST_URL = "https://blockedforaireply.levels.io/api/accounts.json";
  const LIST_SITE_URL = "https://blockedforaireply.levels.io/";
  const REFRESH_MINUTES = 360;

  // Tiers follow the list's own `rule` field: `levelsio` is confirmed, likely or
  // blocked (an older silent block nobody reviewed); accounts that only
  // Clankwall flagged have `levelsio: null`.
  const TIERS = ["confirmed", "likely", "blocked", "clankwall"];

  const DEFAULT_SETTINGS = Object.freeze({
    enabled: true,
    tiers: Object.freeze({ confirmed: true, likely: true, blocked: true, clankwall: true }),
    allowlist: Object.freeze([])
  });

  // X handles are 1-15 characters of letters, digits and underscores. A few
  // legacy accounts are longer, so the parser accepts up to 50.
  const HANDLE_PATTERN = /^[A-Za-z0-9_]{1,50}$/;

  function normalizeHandle(value) {
    if (typeof value !== "string") {
      return null;
    }
    const handle = value.trim().replace(/^@/, "").replace(/^https?:\/\/(www\.)?(x|twitter)\.com\//i, "");
    const bare = handle.split(/[/?#]/)[0];
    return HANDLE_PATTERN.test(bare) ? bare.toLowerCase() : null;
  }

  function tierOf(account) {
    if (account.levelsio === "confirmed" || account.levelsio === "likely" || account.levelsio === "blocked") {
      return account.levelsio;
    }
    if (account.levelsio == null && account.ryanvogel != null) {
      return "clankwall";
    }
    // Unknown future values still came from the list, so they count as the
    // least-reviewed tier instead of being dropped.
    return "blocked";
  }

  // Turns the published JSON into the compact form kept in storage.
  function parseList(payload) {
    if (!payload || typeof payload !== "object" || !Array.isArray(payload.accounts)) {
      throw new Error("The list response has no accounts array.");
    }
    const accounts = {};
    const counts = { confirmed: 0, likely: 0, blocked: 0, clankwall: 0 };
    for (const account of payload.accounts) {
      const handle = normalizeHandle(account?.username);
      if (!handle || accounts[handle]) {
        continue;
      }
      const tier = tierOf(account);
      accounts[handle] = tier;
      counts[tier] += 1;
    }
    return {
      updatedAt: typeof payload.updated_at === "string" ? payload.updated_at : null,
      total: Object.keys(accounts).length,
      counts,
      accounts
    };
  }

  function mergeSettings(stored) {
    const value = stored && typeof stored === "object" ? stored : {};
    const tiers = { ...DEFAULT_SETTINGS.tiers };
    for (const tier of TIERS) {
      if (value.tiers && typeof value.tiers[tier] === "boolean") {
        tiers[tier] = value.tiers[tier];
      }
    }
    const allowlist = Array.isArray(value.allowlist)
      ? [...new Set(value.allowlist.map(normalizeHandle).filter(Boolean))].sort()
      : [];
    return {
      enabled: typeof value.enabled === "boolean" ? value.enabled : DEFAULT_SETTINGS.enabled,
      tiers,
      allowlist
    };
  }

  // Builds the lookup the content script asks for every post author.
  function buildMatcher(list, settings) {
    const accounts = (list?.accounts) || {};
    const allowed = new Set(settings.allowlist);
    return function matches(handle, exempt) {
      if (!settings.enabled || !handle) {
        return null;
      }
      const key = handle.toLowerCase();
      if (allowed.has(key) || (exempt?.has(key))) {
        return null;
      }
      const tier = accounts[key];
      return tier && settings.tiers[tier] ? tier : null;
    };
  }

  // First path segments that are X's own routes, never a profile.
  const RESERVED_ROUTES = new Set([
    "home", "explore", "notifications", "messages", "i", "search", "settings", "compose",
    "jobs", "lists", "communities", "premium", "verified-orgs", "bookmarks", "logout",
    "login", "signup", "tos", "privacy", "hashtag", "intent", "share"
  ]);

  // What the user opened on purpose stays visible. On a profile
  // (`/handle`, `/handle/with_replies`, …) that is the account; on a post
  // page (`/handle/status/123`) only that post, so the same account's other
  // replies further down the thread are still hidden.
  function pageIntent(pathname) {
    const parts = (pathname || "/").split("/").filter(Boolean);
    const first = parts[0];
    const handle = first && !RESERVED_ROUTES.has(first.toLowerCase()) ? normalizeHandle(first) : null;
    if (parts[1] === "status" && /^\d+$/.test(parts[2] || "")) {
      return { exempt: new Set(), focalPostId: parts[2] };
    }
    return { exempt: new Set(handle ? [handle] : []), focalPostId: null };
  }

  root.AIReplyHiderCore = Object.freeze({
    LIST_URL,
    LIST_SITE_URL,
    REFRESH_MINUTES,
    TIERS,
    DEFAULT_SETTINGS,
    normalizeHandle,
    parseList,
    mergeSettings,
    buildMatcher,
    pageIntent
  });
})(globalThis);
