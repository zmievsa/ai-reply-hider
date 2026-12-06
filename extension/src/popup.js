(() => {
  "use strict";

  const api = globalThis.browser ?? globalThis.chrome;
  const Core = globalThis.AIReplyHiderCore;
  const $ = (selector) => document.querySelector(selector);
  const numbers = new Intl.NumberFormat("en");

  $("#list-link").href = Core.LIST_SITE_URL;

  async function load() {
    const stored = await api.storage.local.get(["settings", "list", "listStatus"]);
    render(Core.mergeSettings(stored.settings), stored.list || null, stored.listStatus || null);
  }

  function render(settings, list, status) {
    $("#enabled").checked = settings.enabled;
    document.body.classList.toggle("off", !settings.enabled);

    if (list) {
      const updated = list.updatedAt ? ` · list updated ${relative(list.updatedAt)}` : "";
      $("#list-summary").textContent = `${numbers.format(list.total)} accounts${updated}`;
    } else {
      $("#list-summary").textContent = "Not downloaded yet.";
    }
    const error = status?.error;
    $("#list-error").hidden = !error;
    $("#list-error").textContent = error ? `Last update failed: ${error}` : "";

    for (const input of document.querySelectorAll("[data-tier]")) {
      input.checked = settings.tiers[input.dataset.tier];
    }
    for (const count of document.querySelectorAll("[data-count]")) {
      const value = list?.counts ? list.counts[count.dataset.count] : null;
      count.textContent = value == null ? "" : numbers.format(value);
    }

    $("#allow-empty").hidden = settings.allowlist.length > 0;
    $("#allowlist").replaceChildren(
      ...settings.allowlist.map((handle) => {
        const row = document.createElement("li");
        const name = document.createElement("span");
        name.textContent = `@${handle}`;
        const remove = document.createElement("button");
        remove.type = "button";
        remove.dataset.remove = handle;
        remove.textContent = "Remove";
        remove.setAttribute("aria-label", `Stop always showing @${handle}`);
        row.append(name, remove);
        return row;
      })
    );
  }

  function relative(iso) {
    const minutes = Math.round((Date.now() - Date.parse(iso)) / 60000);
    if (!Number.isFinite(minutes)) {
      return "at an unknown time";
    }
    if (minutes < 1) {
      return "just now";
    }
    if (minutes < 60) {
      return `${minutes} min ago`;
    }
    const hours = Math.round(minutes / 60);
    return hours < 48 ? `${hours} h ago` : `${Math.round(hours / 24)} days ago`;
  }

  async function updateSettings(change) {
    const stored = await api.storage.local.get("settings");
    const settings = Core.mergeSettings(stored.settings);
    change(settings);
    await api.storage.local.set({ settings: Core.mergeSettings(settings) });
  }

  $("#enabled").addEventListener("change", (event) => {
    void updateSettings((settings) => {
      settings.enabled = event.target.checked;
    });
  });

  for (const input of document.querySelectorAll("[data-tier]")) {
    input.addEventListener("change", () => {
      void updateSettings((settings) => {
        settings.tiers[input.dataset.tier] = input.checked;
      });
    });
  }

  $("#allow-form").addEventListener("submit", (event) => {
    event.preventDefault();
    const handle = Core.normalizeHandle($("#allow-input").value);
    if (!handle) {
      $("#allow-input").setCustomValidity("Enter an X handle, like @levelsio.");
      $("#allow-input").reportValidity();
      return;
    }
    $("#allow-input").setCustomValidity("");
    $("#allow-input").value = "";
    void updateSettings((settings) => {
      settings.allowlist.push(handle);
    });
  });
  $("#allow-input").addEventListener("input", () => $("#allow-input").setCustomValidity(""));

  $("#allowlist").addEventListener("click", (event) => {
    const button = event.target.closest("[data-remove]");
    if (button) {
      void updateSettings((settings) => {
        settings.allowlist = settings.allowlist.filter((handle) => handle !== button.dataset.remove);
      });
    }
  });

  $("#refresh").addEventListener("click", async () => {
    const button = $("#refresh");
    button.disabled = true;
    button.textContent = "Updating…";
    try {
      await api.runtime.sendMessage({ type: "refresh-list" });
    } finally {
      button.disabled = false;
      button.textContent = "Update now";
    }
  });

  api.storage.onChanged.addListener((_changes, area) => {
    if (area === "local") {
      void load();
    }
  });

  void load();
})();
