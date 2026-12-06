// Everything that knows how X's page is built lives here, so a layout change
// on X means editing one file. Each reading has a fallback that relies on
// less specific markup, so one renamed test id doesn't break hiding.
((root) => {
  "use strict";

  const { normalizeHandle } = root.AIReplyHiderCore;

  const POST_SELECTOR = 'article[data-testid="tweet"], article[role="article"], article';
  const CELL_SELECTOR = '[data-testid="cellInnerDiv"]';
  const AVATAR_PREFIX = "UserAvatar-Container-";
  const AUTHOR_SELECTOR = `[data-testid^="${AVATAR_PREFIX}"], [data-testid="User-Name"]`;
  // A quoted post is a clickable box inside the post.
  const QUOTE_SELECTOR = 'div[role="link"]';
  // Top-level links in a post that are X's own pages, not the author.
  const RESERVED = new Set(["home", "explore", "notifications", "messages", "i", "search", "settings", "hashtag"]);
  const STATUS_PATH = /^\/([A-Za-z0-9_]{1,50})\/status\/(\d+)/;

  function findPosts(scope) {
    const found = scope.querySelectorAll(POST_SELECTOR);
    // The broad `article` fallback can match nested articles; keep only the
    // outermost ones.
    return [...found].filter((post) => !post.parentElement || !post.parentElement.closest("article"));
  }

  function handleFromSignal(node) {
    const testId = node.getAttribute("data-testid") || "";
    if (testId.startsWith(AVATAR_PREFIX)) {
      const handle = normalizeHandle(testId.slice(AVATAR_PREFIX.length));
      if (handle && handle !== "unknown") {
        return handle;
      }
    }
    for (const link of node.querySelectorAll("a[href]")) {
      const match = /^\/([A-Za-z0-9_]{1,50})$/.exec(link.getAttribute("href"));
      if (match) {
        return match[1].toLowerCase();
      }
    }
    return handleFromText(node);
  }

  // Post text carries a `lang` attribute; so does <html>, so only ancestors
  // inside `scope` count.
  function inPostText(node, scope) {
    const text = node.closest("[lang]");
    return Boolean(text && scope.contains(text) && text !== scope);
  }

  function handleFromText(node) {
    for (const span of node.querySelectorAll("span")) {
      const text = span.textContent.trim();
      if (/^@[A-Za-z0-9_]{1,50}$/.test(text) && !inPostText(span, node)) {
        return text.slice(1).toLowerCase();
      }
    }
    return null;
  }

  // Returns the post's author and any quoted posts with their authors.
  function readPost(post) {
    const quoteBoxes = [...post.querySelectorAll(QUOTE_SELECTOR)].filter(
      (box) => box.closest("article") === post
    );
    const quotes = new Map();
    let author = null;

    for (const signal of post.querySelectorAll(AUTHOR_SELECTOR)) {
      if (signal.closest("article") !== post) {
        continue;
      }
      const handle = handleFromSignal(signal);
      if (!handle) {
        continue;
      }
      const box = quoteBoxes.find((candidate) => candidate.contains(signal));
      if (box) {
        if (!quotes.has(box)) {
          quotes.set(box, handle);
        }
      } else if (!author) {
        author = handle;
      }
    }

    if (!author) {
      author = fallbackAuthor(post, quoteBoxes);
    }

    return {
      author,
      id: postId(post, author),
      quotes: [...quotes].map(([box, handle]) => ({ box, handle, id: quoteId(box, handle) }))
    };
  }

  // When X renames both test ids: the first profile link, then the first
  // "@handle", outside the post text and outside any quote.
  function fallbackAuthor(post, quoteBoxes) {
    const outside = (node) => !quoteBoxes.some((box) => box.contains(node)) && !inPostText(node, post);
    for (const link of post.querySelectorAll("a[href]")) {
      const match = /^\/([A-Za-z0-9_]{1,50})$/.exec(link.getAttribute("href"));
      if (match && outside(link) && !RESERVED.has(match[1].toLowerCase())) {
        return match[1].toLowerCase();
      }
    }
    for (const span of post.querySelectorAll("span")) {
      const text = span.textContent.trim();
      if (/^@[A-Za-z0-9_]{1,50}$/.test(text) && outside(span)) {
        return text.slice(1).toLowerCase();
      }
    }
    return null;
  }

  function postId(post, author) {
    const time = post.querySelector("a[href] time");
    const candidates = time ? [time.closest("a")] : [];
    candidates.push(...post.querySelectorAll('a[href*="/status/"]'));
    for (const link of candidates) {
      const match = STATUS_PATH.exec(link.getAttribute("href") || "");
      if (match && (!author || match[1].toLowerCase() === author)) {
        return match[2];
      }
    }
    return null;
  }

  function quoteId(box, handle) {
    for (const link of box.querySelectorAll('a[href*="/status/"]')) {
      const match = STATUS_PATH.exec(link.getAttribute("href") || "");
      if (match) {
        return match[2];
      }
    }
    // X renders the quote without its own link; the text is a stable enough key.
    return `${handle}:${box.textContent.slice(0, 80)}`;
  }

  // The element whose hiding removes the post from the list. X positions
  // every list cell absolutely and remeasures it, so hiding the cell closes
  // the gap; without a cell the post itself is hidden.
  function hideTarget(post) {
    return post.closest(CELL_SELECTOR) || post;
  }

  root.AIReplyHiderDom = Object.freeze({ findPosts, readPost, hideTarget });
})(globalThis);
