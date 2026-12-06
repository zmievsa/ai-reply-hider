# Notes for store reviewers

No account, license or setup is needed.

1. Install the extension. It downloads the public list of accounts from
   `https://blockedforaireply.levels.io/api/accounts.json` (JSON data only; no
   code is ever loaded remotely).
2. Open the toolbar popup: it shows the number of accounts in the list and
   the time it was last updated.
3. Sign in to x.com and open a reply thread where listed accounts replied,
   e.g. https://x.com/levelsio (Pieter Levels publishes the list and his posts
   attract these replies), or take any handle from the list and open a
   thread it replied in.
4. Posts by listed accounts are hidden, and a "Hidden N" pill appears at the
   bottom left. Click it, then "Show them on this page", to see the hidden
   posts dimmed with a dashed outline. "Always show" next to a handle adds it
   to the allowlist (visible and removable in the popup).

The extension reads only author handles from the x.com page, sets
`display: none` on matching posts, and makes no request other than the list
download. It never calls X's API or performs actions on X.

Without an X account, the screenshots show the same flow on a made-up demo
thread; `uv run ai-reply-hider store-assets` renders them by loading this
package in Chromium.

Source: plain JavaScript, not minified or bundled. The ZIP contents are the
files under `extension/` with a per-browser `manifest.json`; the build script
is `tooling/ai_reply_hider/cli.py` (`uv run ai-reply-hider build-store-release`).
The full source is public: https://github.com/zmievsa/ai-reply-hider
