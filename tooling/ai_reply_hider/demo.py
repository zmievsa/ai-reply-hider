"""Made-up x.com pages for the tests and the store screenshots.

The markup copies the patterns of X's web app that `extension/src/x-dom.js`
reads (list cells, post articles, avatar and name test ids, profile links,
`@handle` spans, post text with `lang`, quote boxes, status links), as saved
from x.com on 2026-11-21. Every account is made up, and every handle is
longer than X's 15-character limit, so no handle here can belong to a real
account. Never commit pages saved from x.com: they show real people, and the
tests mark some of them as listed AI repliers.
"""

from dataclasses import dataclass
from html import escape
from urllib.parse import quote

VIEWER_HANDLE = "demo_viewer_account"


@dataclass(frozen=True)
class Account:
    handle: str
    name: str
    color: str


@dataclass(frozen=True)
class Post:
    id: str
    author: Account
    text: str
    ago: str = "2h"
    quote: Post | None = None
    replies: int = 0
    likes: int = 0


@dataclass(frozen=True)
class Page:
    url: str
    title: str
    heading: str
    posts: tuple[Post, ...]
    # The post a status page opens, rendered large above the replies.
    focal: Post | None = None


VIEWER = Account(VIEWER_HANDLE, "Demo Viewer", "#536471")
# People.
ADA = Account("ada_ships_products", "Ada Fieldstone", "#7856ff")
MARTA = Account("marta_builds_tools", "Marta Lindgren", "#00ba7c")
KOFI = Account("kofi_debugs_at_night", "Kofi Asante", "#ff7a00")
PRIYA = Account("priya_designs_things", "Priya Raman", "#f91880")
TOMAS = Account("tomas_bakes_bread", "Tomás Ortega", "#1d9bf0")
JUN = Account("jun_plays_chess_daily", "Jun Watanabe", "#ffd400")
# Made-up accounts that reply like AI reply bots; the tests put them on the list.
GROWTH = Account("growth_insights_daily", "Growth Insights", "#2f9e8f")
THOUGHTFUL = Account("thoughtful_take_bot", "Thoughtful Takes", "#8a63d2")
GREAT_POINT = Account("the_great_point_guy", "Great Point", "#c2410c")
SYNERGY = Account("synergy_mindset_now", "Synergy Mindset", "#0e7490")
VALUE_ADD = Account("value_add_replies", "Value Add", "#be185d")

ACCOUNTS = (VIEWER, ADA, MARTA, KOFI, PRIYA, TOMAS, JUN, GROWTH, THOUGHTFUL, GREAT_POINT, SYNERGY, VALUE_ADD)
AI_REPLIERS = (GROWTH, THOUGHTFUL, GREAT_POINT, SYNERGY, VALUE_ADD)


def status_id(number: int) -> str:
    return str(1_900_000_000_000_000_000 + number)


HOME = Page(
    url="https://x.com/home",
    title="Home / X",
    heading="Home",
    posts=(
        Post(
            status_id(1),
            MARTA,
            "Rewrote our deploy script in 40 lines of shell. It used to be 900 lines of YAML.",
            "1h",
            replies=12,
            likes=240,
        ),
        Post(
            status_id(2),
            THOUGHTFUL,
            "This is such an insightful perspective! Consistency truly is the key to "
            "unlocking growth. What's one habit that changed everything for you? 🚀",
            "1h",
            replies=1,
            likes=2,
        ),
        Post(
            status_id(3),
            KOFI,
            "Found the bug. It was a timezone. It is always a timezone.",
            "2h",
            replies=30,
            likes=810,
        ),
        Post(
            status_id(4), MARTA, "Small tools beat big platforms when you're the only user.", "3h", replies=4, likes=95
        ),
        Post(
            status_id(5),
            PRIYA,
            "New icon set is done. Thanks @tomas_bakes_bread for the sourdough-fuelled feedback.",
            "4h",
            quote=Post(
                status_id(6), TOMAS, "Day 41 of baking bread every morning. Today's loaf finally has an ear.", "5h"
            ),
            replies=8,
            likes=150,
        ),
        Post(
            status_id(7),
            THOUGHTFUL,
            "Great thread! Here are 3 key takeaways: 1) Start small 2) Stay consistent "
            "3) Never give up. Which resonates most with you?",
            "4h",
            replies=0,
            likes=1,
        ),
        Post(
            status_id(8),
            MARTA,
            "Shipping on a Friday because the tests are good, not because I'm brave.",
            "6h",
            replies=21,
            likes=430,
        ),
    ),
)

REPLIES_FOCAL = Post(
    status_id(101),
    ADA,
    "Turned replies back on for everyone. Most of the noise was from AI reply accounts, and those are gone now.",
    "2h",
    quote=Post(
        status_id(102), SYNERGY, "Absolutely love this! Community is everything. Let's keep building together 🙌", "3h"
    ),
    replies=58,
    likes=176,
)
REPLIES = Page(
    url=f"https://x.com/{ADA.handle}/status/{REPLIES_FOCAL.id}",
    title="Ada Fieldstone on X",
    heading="Post",
    focal=REPLIES_FOCAL,
    posts=(
        Post(
            status_id(103),
            VALUE_ADD,
            "Love this mindset! Open conversations are the foundation of any thriving community. Keep inspiring us! 💯",
            "2h",
            likes=1,
        ),
        Post(
            status_id(104),
            MARTA,
            "Finally. I stopped replying to you because my reply was always buried under ten of those.",
            "2h",
            replies=2,
            likes=64,
        ),
        Post(
            status_id(105),
            GROWTH,
            "Great point! Engagement quality over quantity is a game changer. What metrics do you track to measure it?",
            "1h",
            likes=1,
        ),
        Post(
            status_id(106),
            KOFI,
            "Does the list catch the ones that reply in other languages too?",
            "1h",
            replies=1,
            likes=12,
        ),
        Post(status_id(107), PRIYA, "Feels like the old days of this site.", "45m", likes=30),
    ),
)

QUOTE_FOCAL = Post(
    status_id(201),
    ADA,
    "A year ago I wrote this. Still true, but now there's a list for it.",
    "5h",
    quote=Post(
        status_id(202), ADA, "If a reply could be posted under any post on the site, it wasn't written for mine.", "1y"
    ),
    replies=21,
    likes=96,
)
QUOTE = Page(
    url=f"https://x.com/{ADA.handle}/status/{QUOTE_FOCAL.id}",
    title="Ada Fieldstone on X",
    heading="Post",
    focal=QUOTE_FOCAL,
    posts=(
        Post(status_id(203), TOMAS, "The bread accounts are safe, I hope.", "4h", replies=1, likes=18),
        Post(status_id(204), ADA, "@tomas_bakes_bread bread accounts are the backbone of this site", "4h", likes=40),
        Post(
            status_id(205),
            GREAT_POINT,
            "What a powerful reflection! It's amazing how much can change in a year. Here's to the next chapter! 🎉",
            "3h",
            likes=1,
        ),
        Post(
            status_id(206),
            JUN,
            "Unrelated, but this is the first thread I've read to the end this week.",
            "2h",
            likes=7,
        ),
    ),
)

DEMO_FOCAL = Post(
    status_id(301),
    ADA,
    "Shipped a small thing today: you can export a whole workspace as Markdown. Three weekends, mostly spent on "
    "nested tables.",
    "3h",
    replies=84,
    likes=1200,
)
# The page in the store screenshots: a thread full of AI replies.
DEMO = Page(
    url=f"https://x.com/{ADA.handle}/status/{DEMO_FOCAL.id}",
    title="Ada Fieldstone on X",
    heading="Post",
    focal=DEMO_FOCAL,
    posts=(
        Post(
            status_id(302),
            GROWTH,
            "Congrats on the launch! 🚀 Shipping consistently is what separates builders "
            "from dreamers. What's next on the roadmap?",
            "3h",
            likes=2,
        ),
        Post(
            status_id(303),
            MARTA,
            "Nested tables are where Markdown exporters go to die. Respect.",
            "3h",
            replies=3,
            likes=88,
        ),
        Post(
            status_id(304),
            VALUE_ADD,
            "This is a game changer for productivity! Markdown is the future of "
            "knowledge management. Thanks for sharing! 💯",
            "3h",
            likes=1,
        ),
        Post(
            status_id(305),
            THOUGHTFUL,
            "Love this! Small wins compound over time. Three weekends well spent — "
            "what was the biggest lesson you learned?",
            "2h",
            likes=1,
        ),
        Post(
            status_id(306),
            KOFI,
            "Does it keep the table alignment colons? Asking for a very specific reason.",
            "2h",
            replies=1,
            likes=19,
        ),
        Post(
            status_id(307),
            SYNERGY,
            "Incredible work! The dedication really shows. Building in public inspires so many of us 🙌",
            "2h",
            likes=1,
        ),
        Post(status_id(308), PRIYA, "Finally I can get my notes out. Trying it tonight.", "1h", likes=12),
        Post(
            status_id(309),
            GREAT_POINT,
            "Great point about nested tables! Edge cases are where the real product work happens. Keep shipping! 🔥",
            "1h",
            likes=1,
        ),
        Post(status_id(310), JUN, "Three weekends for nested tables sounds about right, honestly.", "40m", likes=6),
    ),
)

PAGES = {"home": HOME, "replies": REPLIES, "quote": QUOTE, "demo": DEMO}


def avatar_uri(account: Account) -> str:
    initials = "".join(word[0] for word in account.name.split()[:2]).upper()
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40">'
        f'<rect width="40" height="40" fill="{account.color}"/>'
        f'<text x="20" y="25.5" font-family="Helvetica,Arial,sans-serif" font-size="15" font-weight="700" '
        f'fill="#fff" text-anchor="middle">{initials}</text></svg>'
    )
    return "data:image/svg+xml," + quote(svg)


def post_text(text: str) -> str:
    """Post text with `@handle` mentions as profile links, the way X renders them."""
    parts = []
    for word in text.split(" "):
        if word.startswith("@") and word[1:].replace("_", "").isalnum():
            parts.append(f'<a dir="ltr" href="/{word[1:]}" role="link">{escape(word)}</a>')
        else:
            parts.append(escape(word))
    return " ".join(parts)


def avatar(account: Account, *, linked: bool) -> str:
    image = f'<img alt="" draggable="true" src="{avatar_uri(account)}">'
    inner = (
        f'<a href="/{account.handle}" aria-hidden="true" role="link" tabindex="-1">{image}</a>'
        if linked
        else f'<div aria-hidden="true" role="presentation" tabindex="-1">{image}</div>'
    )
    return (
        f'<div class="avatar" data-testid="Tweet-User-Avatar"><div data-testid="UserAvatar-Container-{account.handle}">'
        f"<div><div>{inner}</div></div></div></div>"
    )


def time_link(post: Post) -> str:
    return (
        f'<a href="/{post.author.handle}/status/{post.id}" role="link" class="time">'
        f'<time datetime="2026-11-21T18:31:17.000Z">{escape(post.ago)}</time></a>'
    )


def user_name(post: Post, *, with_time: bool) -> str:
    handle = post.author.handle
    time = f'<div dir="ltr" aria-hidden="true"><span>·</span></div><div>{time_link(post)}</div>' if with_time else ""
    return (
        f'<div class="user-name" data-testid="User-Name">'
        f'<div><a href="/{handle}" role="link"><div dir="ltr"><span><span class="name">{escape(post.author.name)}'
        f"</span></span></div></a></div>"
        f'<div class="muted"><div><a href="/{handle}" role="link" tabindex="-1"><div dir="ltr"><span>@{handle}</span>'
        f"</div></a></div>{time}</div></div>"
    )


def quote_box(post: Post) -> str:
    """A quoted post: a clickable box whose author is plain text, not a link."""
    return (
        f'<div class="quote" tabindex="0" role="link"><div class="quote-head">{avatar(post.author, linked=False)}'
        f'<div class="user-name" data-testid="User-Name"><div><div dir="ltr"><span><span class="name">'
        f"{escape(post.author.name)}</span></span></div></div>"
        f'<div class="muted"><div tabindex="-1"><div dir="ltr"><span>@{post.author.handle}</span></div></div>'
        f'<div dir="ltr" aria-hidden="true"><span>·</span></div><div dir="ltr">'
        f'<time datetime="2026-11-21T17:11:37.000Z">{escape(post.ago)}</time></div></div></div></div>'
        f'<div dir="auto" lang="en" data-testid="tweetText" class="text"><span>{post_text(post.text)}</span></div>'
        "</div>"
    )


ICONS = {
    "reply": "M4 5h16v11H9l-5 4z",
    "retweet": "M7 7h10v6M17 17H7v-6M14 10l3 3 3-3M10 14l-3-3-3 3",
    "like": "M12 20s-7-4.5-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.5-7 10-7 10z",
    "home": "M3 11l9-7 9 7v9h-6v-6H9v6H3z",
    "explore": "M10.5 4a6.5 6.5 0 1 1 0 13 6.5 6.5 0 0 1 0-13zM15.5 15.5 21 21",
    "notifications": "M6 17V11a6 6 0 0 1 12 0v6l2 2H4zM10 21h4",
    "messages": "M3 6h18v12H3zM3 6l9 7 9-7",
    "profile": "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21c0-4 4-6 8-6s8 2 8 6",
}


def icon(name: str) -> str:
    return (
        f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[name]}" fill="none" stroke="currentColor" '
        f'stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/></svg>'
    )


def actions(post: Post) -> str:
    def button(test_id: str, label: str, count: int) -> str:
        shown = f"{count / 1000:.1f}K" if count >= 1000 else (str(count) if count else "")
        return (
            f'<button aria-label="{count} {label}" role="button" data-testid="{test_id}" type="button">'
            f"{icon(test_id)}<span>{shown}</span></button>"
        )

    return (
        f'<div class="actions" role="group" aria-label="{post.replies} replies, {post.likes} likes">'
        f"{button('reply', 'Replies. Reply', post.replies)}{button('retweet', 'reposts. Repost', 0)}"
        f"{button('like', 'Likes. Like', post.likes)}</div>"
    )


def article(post: Post, *, focal: bool) -> str:
    quote_html = quote_box(post.quote) if post.quote else ""
    text = f'<div dir="auto" lang="en" data-testid="tweetText" class="text"><span>{post_text(post.text)}</span></div>'
    if focal:
        body = (
            f'<div class="focal-head">{avatar(post.author, linked=True)}{user_name(post, with_time=False)}</div>'
            f'<div class="focal-text">{text}</div>{quote_html}'
            f'<div class="focal-time muted">{time_link(post)}</div>{actions(post)}'
        )
    else:
        body = (
            f'{avatar(post.author, linked=True)}<div class="body">{user_name(post, with_time=True)}'
            f"{text}{quote_html}{actions(post)}</div>"
        )
    kind = "post focal" if focal else "post"
    return f'<article role="article" tabindex="-1" data-testid="tweet" class="{kind}">{body}</article>'


def cell(content: str) -> str:
    return f'<div data-testid="cellInnerDiv" class="cell"><div><div>{content}</div></div></div>'


def composer(prompt: str, button: str) -> str:
    return cell(
        f'<div class="composer" data-testid="inline_reply_offscreen">{avatar(VIEWER, linked=True)}'
        f'<div class="composer-input" role="textbox" aria-label="Post text">{escape(prompt)}</div>'
        f'<button class="composer-button" type="button" disabled>{button}</button></div>'
    )


def navigation() -> str:
    links = [
        ("home", "/home", "Home"),
        ("explore", "/explore", "Explore"),
        ("notifications", "/notifications", "Notifications"),
        ("messages", "/messages", "Messages"),
        ("profile", f"/{VIEWER.handle}", "Profile"),
    ]
    items = "".join(
        f'<a href="{href}" role="link" aria-label="{label}" class="nav-link">{icon(name)}<span>{label}</span></a>'
        for name, href, label in links
    )
    return (
        f'<header role="banner" class="nav"><nav aria-label="Primary" role="navigation">{items}</nav>'
        f'<div class="nav-account">{avatar(VIEWER, linked=True)}<div><div class="name">{VIEWER.name}</div>'
        f'<div class="muted">@{VIEWER.handle}</div></div></div></header>'
    )


def sidebar() -> str:
    topics = [
        ("Technology · Trending", "Markdown"),
        ("Trending", "Sourdough"),
        ("Sports · Trending", "Chess Olympiad"),
        ("Technology · Trending", "Timezones"),
    ]
    rows = "".join(
        f'<div class="trend"><div class="muted small">{escape(kind)}</div><div class="name">{escape(name)}</div></div>'
        for kind, name in topics
    )
    return (
        '<div data-testid="sidebarColumn" class="sidebar"><div class="search" role="search">Search</div>'
        '<section class="box" aria-label="Timeline: Trending now"><h2>What&rsquo;s happening</h2>'
        f"{rows}</section></div>"
    )


STYLE = """
* { box-sizing: border-box; }
html, body { margin: 0; background: #000; color: #e7e9ea; }
body { font: 15px/20px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
a { color: inherit; text-decoration: none; }
svg { width: 18px; height: 18px; flex: none; }
.app { display: flex; justify-content: center; min-height: 100vh; }
.muted { color: #71767b; display: flex; gap: 4px; align-items: center; min-width: 0; }
.small { font-size: 13px; }
.name { font-weight: 700; }
.nav { width: 250px; padding: 12px 12px 12px 0; display: flex; flex-direction: column; justify-content: space-between;
  position: sticky; top: 0; height: 100vh; }
.nav nav { display: flex; flex-direction: column; gap: 4px; }
.nav-link { display: flex; align-items: center; gap: 18px; padding: 12px; font-size: 19px; border-radius: 999px; }
.nav-link svg { width: 26px; height: 26px; }
.nav-account { display: flex; align-items: center; gap: 10px; padding: 12px; font-size: 14px; line-height: 18px; }
.nav-account .muted { display: block; }
.primary { width: 600px; border-left: 1px solid #2f3336; border-right: 1px solid #2f3336; min-height: 100vh; }
.topbar { position: sticky; top: 0; z-index: 2; background: rgba(0,0,0,.75); backdrop-filter: blur(12px);
  padding: 0 16px; height: 53px; display: flex; align-items: center; font-size: 20px; font-weight: 700;
  border-bottom: 1px solid #2f3336; }
.cell { border-bottom: 1px solid #2f3336; }
.post { display: flex; gap: 12px; padding: 12px 16px; }
.post.focal { display: block; }
.avatar img { width: 40px; height: 40px; border-radius: 50%; display: block; }
.body { flex: 1; min-width: 0; }
.user-name { display: flex; gap: 4px; align-items: baseline; min-width: 0; white-space: nowrap; }
.text { white-space: pre-wrap; overflow-wrap: anywhere; }
.text a { color: #1d9bf0; }
.quote { margin-top: 12px; border: 1px solid #2f3336; border-radius: 16px; padding: 12px; }
.quote-head { display: flex; gap: 6px; align-items: center; margin-bottom: 4px; }
.quote-head .avatar img { width: 20px; height: 20px; }
.actions { display: flex; gap: 0; justify-content: space-between; max-width: 425px; margin-top: 10px; }
.actions button { all: unset; display: flex; gap: 6px; align-items: center; color: #71767b; font-size: 13px; }
.focal-head { display: flex; gap: 12px; align-items: center; }
.focal-head .user-name { flex-direction: column; gap: 0; }
.focal-text { font-size: 17px; line-height: 24px; margin-top: 12px; }
.focal-time { margin: 16px 0 0; padding-bottom: 14px; border-bottom: 1px solid #2f3336; }
.post.focal .actions { max-width: none; padding: 4px 8px 0; }
.composer { display: flex; align-items: center; gap: 12px; padding: 12px 16px; }
.composer-input { flex: 1; color: #71767b; font-size: 19px; }
.composer-button { all: unset; background: #787a7a; color: #0f1419; font-weight: 700; padding: 8px 16px;
  border-radius: 999px; }
.sidebar { width: 350px; padding: 8px 0 0 28px; }
.search { background: #202327; color: #71767b; border-radius: 999px; padding: 12px 20px; }
.box { border: 1px solid #2f3336; border-radius: 16px; margin-top: 16px; padding: 4px 0; }
.box h2 { font-size: 20px; margin: 8px 16px 12px; }
.trend { padding: 10px 16px; }
"""


def render(page: Page) -> str:
    """The full HTML of a made-up X page."""
    cells = []
    if page.focal:
        cells.append(cell(article(page.focal, focal=True)))
        cells.append(composer("Post your reply", "Reply"))
    else:
        cells.append(composer("What is happening?!", "Post"))
    cells.extend(cell(article(post, focal=False)) for post in page.posts)
    label = "Conversation" if page.focal else "Your Home Timeline"
    return (
        '<!doctype html>\n<html dir="ltr" lang="en" style="color-scheme: dark;">'
        f'<head><meta charset="utf-8"><title>{escape(page.title)}</title><style>{STYLE}</style></head>'
        f'<body><div id="react-root"><div class="app">{navigation()}<main role="main" class="main-row">'
        f'<div style="display:flex"><div data-testid="primaryColumn" class="primary">'
        f'<div class="topbar">{escape(page.heading)}</div>'
        f'<section role="region"><div aria-label="Timeline: {label}"><div>{"".join(cells)}</div></div></section>'
        f"</div>{sidebar()}</div></main></div></div></body></html>\n"
    )
