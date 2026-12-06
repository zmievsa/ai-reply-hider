// Fetches the published list, keeps the last good copy in storage, and
// refreshes it every few hours. This is the extension's only network request.
if (typeof importScripts === "function") {
  importScripts("core.js");
}

(() => {
  "use strict";

  const api = globalThis.browser ?? globalThis.chrome;
  const Core = globalThis.AIReplyHiderCore;
  const ALARM = "refresh-list";
  let inFlight = null;

  api.runtime.onInstalled.addListener(() => {
    void ensureAlarm();
    void refreshIfStale();
  });
  api.runtime.onStartup.addListener(() => {
    void ensureAlarm();
    void refreshIfStale();
  });
  api.alarms.onAlarm.addListener((alarm) => {
    if (alarm.name === ALARM) {
      void refresh();
    }
  });
  api.runtime.onMessage.addListener((message, _sender, sendResponse) => {
    if (message && message.type === "refresh-list") {
      refresh().then(sendResponse);
      return true;
    }
    return false;
  });

  async function ensureAlarm() {
    const existing = await api.alarms.get(ALARM);
    if (!existing) {
      await api.alarms.create(ALARM, { periodInMinutes: Core.REFRESH_MINUTES });
    }
  }

  async function refreshIfStale() {
    const { listStatus } = await api.storage.local.get("listStatus");
    const fetchedAt = listStatus?.fetchedAt ? Date.parse(listStatus.fetchedAt) : 0;
    if (Date.now() - fetchedAt > Core.REFRESH_MINUTES * 60 * 1000) {
      await refresh();
    }
  }

  function refresh() {
    inFlight ??= fetchList().finally(() => {
      inFlight = null;
    });
    return inFlight;
  }

  async function fetchList() {
    const attemptedAt = new Date().toISOString();
    const { listStatus: previous } = await api.storage.local.get("listStatus");
    try {
      const response = await fetch(Core.LIST_URL, {
        cache: "no-cache",
        credentials: "omit",
        referrerPolicy: "no-referrer"
      });
      if (!response.ok) {
        throw new Error(`The list server answered ${response.status}.`);
      }
      const list = Core.parseList(await response.json());
      if (list.total === 0) {
        throw new Error("The list came back empty, so the previous copy is kept.");
      }
      const listStatus = { fetchedAt: attemptedAt, attemptedAt, error: null };
      await api.storage.local.set({ list, listStatus });
      return { ok: true, listStatus, total: list.total };
    } catch (error) {
      const listStatus = {
        fetchedAt: previous ? previous.fetchedAt : null,
        attemptedAt,
        error: String(error?.message ? error.message : error)
      };
      await api.storage.local.set({ listStatus });
      return { ok: false, listStatus };
    }
  }
})();
