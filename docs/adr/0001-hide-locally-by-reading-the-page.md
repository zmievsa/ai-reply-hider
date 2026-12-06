# 1. Hide locally by reading the page, never through X's API

Date: 2026-11-21

## Context

Levels publishes accounts he blocked for AI replies and invited people to use
the list in browser extensions
([post](https://x.com/levelsio/status/2123920308126060726)). Mass-blocking
through X's API or by automating clicks risks the user's account under X's
automation rules and needs API access; hiding in the page does not.

X's Terms ban accessing the Services other than "through our currently
available, published interfaces" and "crawling or scraping the Services in any
form" ([x.com/en/tos](https://x.com/en/tos)). An extension that reads the page
the user is already viewing in X's own web app, extracts nothing, stores
nothing about X content and makes no extra requests to X fits the narrow
reading of those clauses. Long-running extensions do the same (Control Panel
for Twitter; Shinigami Eyes also fetches a remote list), and we found no
enforcement against hide-only extensions. The full research with sources is in
the 2026-11-21 terms review in the project thread.

## Decision

- A content script reads author handles from the rendered DOM and sets
  `display: none`. No X API calls, no requests to X, no clicks or other actions.
- The only network request is the list JSON, fetched by the background worker
  with `credentials: "omit"` and no referrer.
- Match by handle (lowercased). Numeric ids aren't reliably in the DOM.
- Hide the `cellInnerDiv` list cell so X's virtual list closes the gap; fall
  back to the post element when cells can't be found.
- All X-specific selectors live in `src/x-dom.js` with fallbacks
  (avatar test id → User-Name link → first profile link → "@handle" text).

## Consequences

- An account that renames itself escapes the list until the list updates.
- Promoted posts by a listed account are hidden too.
- When X changes markup enough to defeat every fallback, the pill says
  "Can't read posts" and the fixtures in `tests/fixtures` need refreshing.
