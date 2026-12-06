# Store listing

Copy to paste into the Chrome Web Store and Firefox Add-ons forms. The steps
are in `SUBMISSION_STATUS.md`.

## Shared copy

**Name:** AI Reply Hider for X

**Short description / summary (≤132 characters):**

> Hides posts and replies from accounts on the Blocked for AI Reply list. Nothing is blocked or muted; it only changes your view.

**Detailed description:**

> AI Reply Hider quietly removes posts and replies written by accounts on Pieter Levels' public Blocked for AI Reply list (blockedforaireply.levels.io), so reply threads read like conversations again.
>
> What it does:
>
> - hides listed accounts in your timeline and in reply threads;
> - collapses a quoted post when its author is on the list;
> - shows a small "Hidden N" counter; click it to see what was hidden, show it on the page, or mark an account "Always show";
> - lets you choose which parts of the list to use: confirmed by Levels, likely, older unreviewed blocks, or accounts flagged only on Clankwall;
> - keeps a listed account visible on its own profile, because you went there on purpose.
>
> What it doesn't do:
>
> - it doesn't block, mute, report or unfollow anyone, and takes no action on your account;
> - it doesn't use X's API or make any request to X;
> - it doesn't collect, store or send anything about you or what you read.
>
> The only network request is downloading the public list from blockedforaireply.levels.io every six hours. The list is curated by its publisher; flags are judgment calls, not proof, so the popup lets you narrow it and the "Always show" list overrides it.
>
> AI Reply Hider is not affiliated with, endorsed by or sponsored by X Corp. or by the list's publisher. X is a trademark of X Corp.

## Chrome Web Store

- Category: Social & Communication
- Language: English
- Homepage URL: https://github.com/zmievsa/ai-reply-hider
- Support URL: https://github.com/zmievsa/ai-reply-hider/issues
- Privacy policy URL: https://github.com/zmievsa/ai-reply-hider/blob/main/store/PRIVACY.md
- Mature content: No
- In-app purchases: No
- Visibility: Public (or Unlisted for a first round)
- Regions: All
- Remote code: **No, I am not using remote code.** All JavaScript is in the
  package. The extension downloads a JSON list of account handles (data only,
  no logic) from `https://blockedforaireply.levels.io/api/accounts.json`.

### Single purpose

> Hide posts and replies on x.com written by accounts on the public Blocked for AI Reply list, locally in the user's browser.

### Permission justifications

- `storage`: keeps the downloaded list, the user's settings (on/off, tiers)
  and the always-show list in the browser.
- `alarms`: refreshes the list every 6 hours while the browser runs.
- Host permission `https://blockedforaireply.levels.io/*`: downloads the
  public list of accounts to hide. No other data is sent there.
- Content scripts on `x.com` and `twitter.com`: read post author handles on
  the page the user is viewing and hide matching posts. Nothing is sent
  anywhere.

### Data usage disclosure

Tick **Website content**: the page's DOM is read locally to find post authors
and hide matching posts. Nothing is collected or transmitted.

Leave every other category unticked. Certify all three Limited Use
statements: no selling or transfer, no use unrelated to the single purpose,
no creditworthiness or lending use.

## Firefox Add-ons (AMO)

- Distribution: On this site
- Platform: Firefox desktop and Firefox for Android (manifest declares
  `gecko_android`)
- Minimum version: Firefox 140 / Android 142
- Categories: Social & Communication; Privacy & Security
- Requires payment: No
- Homepage: https://github.com/zmievsa/ai-reply-hider
- Support website: https://github.com/zmievsa/ai-reply-hider/issues (leave
  the support email empty)
- License: MIT License
- Privacy policy: paste `store/PRIVACY.md` (from "AI Reply Hider for X does not
  collect" to the end)
- Data collection: manifest declares `data_collection_permissions.required:
  ["none"]`
- Source code: not required (no minification or bundling), but
  `ai-reply-hider-firefox-source-<version>.zip` is ready if the reviewer asks.
- Notes for reviewers: `store/REVIEWER_NOTES.md`

## Assets

All images are rendered by `just store-assets` from a made-up demo thread
(`tooling/ai_reply_hider/demo.py`). Every account in them is invented and its
handle is longer than X allows, so no real person is shown as an AI replier.
Never replace them with screenshots of real x.com threads.

- Store icon (128×128): `extension/assets/icon128.png`
- Small promo tile (440×280): `store/assets/promo-tile-440x280.png`
- Screenshots (1280×800), in this order, with captions for AMO:
  1. `store/assets/screenshot-1-thread.png`: "A reply thread with the AI
     replies hidden. The pill counts what was hidden."
  2. `store/assets/screenshot-2-panel.png`: "Click the pill to see which
     accounts were hidden, show them, or always show an account."
  3. `store/assets/screenshot-3-revealed.png`: "Shown on request: hidden
     posts come back dimmed and outlined."
  4. `store/assets/screenshot-4-popup.png`: "The toolbar popup: switch it off,
     pick parts of the list, edit the always-show list."
