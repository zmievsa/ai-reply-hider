# Context

**List** — the published export of [Blocked for AI Reply](https://blockedforaireply.levels.io/),
`/api/accounts.json`. Each account has a `username`, a numeric `id` and its
review state. The extension keeps a compact copy: lowercase handle → tier.

**Tier** — how sure the list is about an account, from the list's own `rule`
field:
- *confirmed*: Levels publicly replied "Blocked for AI reply" or "nuked".
- *likely*: created 2023 or later and blocked without any interaction.
- *blocked*: an older silent block nobody reviewed (also the fallback for
  unknown future values).
- *clankwall*: not blocked by Levels, only flagged on Clankwall.

**Hide** — set `display: none` on a post's list cell in this browser. Never a
block, mute or report on X.

**Quote hide** — when only the quoted post's author is listed, only the quote
box inside the post is hidden.

**Always show (allowlist)** — handles the user never wants hidden, whatever
the list says.

**Exempt** — what the user opened on purpose: on a profile page, that
account; on a post page, that post (and the author's own quote inside it).
The same account's other replies on a post page are still hidden.

**Hidden N pill** — the indicator at the bottom left; counts distinct posts
hidden since the last navigation and opens the panel to reveal them or
always-show an account.

**Reveal** — show the hidden posts on the current page, dimmed and outlined,
until the next navigation.

**Can't read posts** — the pill's state when posts are on the page but none
has a readable author, which means X changed its markup.
