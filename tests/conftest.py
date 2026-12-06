import json
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import Browser, BrowserContext, Page, Playwright, Route, Worker, sync_playwright

from ai_reply_hider import demo
from ai_reply_hider.cli import build_extension

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"
LIST_URL = "https://blockedforaireply.levels.io/api/accounts.json"

# Made-up handles; see demo.py.
ADA = demo.ADA.handle
MARTA = demo.MARTA.handle
THOUGHTFUL = demo.THOUGHTFUL.handle
VALUE_ADD = demo.VALUE_ADD.handle
GROWTH = demo.GROWTH.handle
SYNERGY = demo.SYNERGY.handle
GREAT_POINT = demo.GREAT_POINT.handle

# Where each made-up page pretends to live (see tooling/ai_reply_hider/demo.py).
FIXTURE_URLS = {name: demo.PAGES[name].url for name in ("home", "replies", "quote")}


def account(username: str, levelsio: str | None = "confirmed", ryanvogel: str | None = None) -> dict[str, object]:
    return {
        "id": str(abs(hash(username)) % 10**12),
        "username": username,
        "sources": ["levelsio"],
        "levelsio": levelsio,
        "ryanvogel": ryanvogel,
        "reason": "ai_reply",
    }


def list_payload(accounts: list[dict[str, object]]) -> dict[str, object]:
    return {
        "updated_at": "2026-11-21T19:16:18Z",
        "generated_at": "2026-11-21",
        "total": len(accounts),
        "accounts": accounts,
    }


@pytest.fixture(scope="session")
def playwright_runtime() -> Iterator[Playwright]:
    with sync_playwright() as playwright:
        yield playwright


@pytest.fixture(scope="session")
def plain_browser(playwright_runtime: Playwright) -> Iterator[Browser]:
    browser = playwright_runtime.chromium.launch()
    yield browser
    browser.close()


@pytest.fixture
def page(plain_browser: Browser) -> Iterator[Page]:
    context = plain_browser.new_context()
    page = context.new_page()
    yield page
    context.close()


@pytest.fixture(scope="session")
def built_extension(tmp_path_factory: pytest.TempPathFactory) -> Path:
    output = tmp_path_factory.mktemp("build") / "chromium"
    build_extension(output, "chromium")
    return output


@dataclass
class ExtensionSession:
    context: BrowserContext
    worker: Worker
    extension_id: str
    list_accounts: list[dict[str, object]]
    list_requests: list[str] = field(default_factory=list)
    foreign_requests: list[str] = field(default_factory=list)

    def serve_fixture(self, page: Page, name: str, html: str | None = None) -> None:
        body = html if html is not None else (FIXTURES / f"{name}.html").read_text()

        def fulfill(route: Route) -> None:
            if route.request.resource_type == "document":
                route.fulfill(status=200, content_type="text/html", body=body)
            else:
                route.abort()

        page.route("https://x.com/**", fulfill)

    def open_fixture(self, name: str, html: str | None = None) -> Page:
        page = self.context.new_page()
        self.serve_fixture(page, name, html)
        page.goto(FIXTURE_URLS[name])
        return page

    def storage(self, key: str) -> Any:
        return self.worker.evaluate("key => chrome.storage.local.get(key).then(value => value[key])", key)

    def set_storage(self, values: dict[str, object]) -> None:
        self.worker.evaluate("values => chrome.storage.local.set(values)", values)

    def refresh_list(self) -> dict[str, Any]:
        # A worker's own messages don't reach its listeners, so ask from an
        # extension page, the way the popup does.
        page = self.context.new_page()
        try:
            page.goto(f"chrome-extension://{self.extension_id}/src/popup.html")
            return page.evaluate("() => chrome.runtime.sendMessage({type: 'refresh-list'})")
        finally:
            page.close()


@pytest.fixture
def extension(
    playwright_runtime: Playwright, built_extension: Path, tmp_path: Path, request: pytest.FixtureRequest
) -> Iterator[ExtensionSession]:
    marker = request.node.get_closest_marker("list_accounts")
    accounts = marker.args[0] if marker else [account(THOUGHTFUL), account(VALUE_ADD, "likely")]
    context = playwright_runtime.chromium.launch_persistent_context(
        str(tmp_path / "profile"),
        channel="chromium",
        headless=True,
        args=[
            f"--disable-extensions-except={built_extension}",
            f"--load-extension={built_extension}",
            # A dead proxy keeps anything the routes below miss off the real
            # network, including the first list fetch on install.
            "--proxy-server=127.0.0.1:9",
        ],
    )
    session_box: dict[str, ExtensionSession] = {}

    def serve_list(route: Route) -> None:
        session_box["session"].list_requests.append(route.request.url)
        route.fulfill(status=200, content_type="application/json", body=json.dumps(list_payload(accounts)))

    def refuse_foreign(route: Route) -> None:
        sent = route.request
        # The fixture pages carry no scripts, so any fetch from a page or the
        # worker comes from the extension.
        if sent.service_worker is not None or sent.resource_type in {"fetch", "xhr", "websocket", "eventsource"}:
            session_box["session"].foreign_requests.append(sent.url)
        route.abort()

    # Everything outside the fixture pages and the list is refused and
    # recorded, so a test can prove the extension talks to nobody else.
    context.route(LIST_URL, serve_list)
    context.route("https://*.twimg.com/**", lambda route: route.abort())
    context.route(
        lambda url: not url.startswith(("https://x.com/", LIST_URL, "chrome-extension://", "data:")),
        refuse_foreign,
    )
    workers = context.service_workers
    worker = workers[0] if workers else context.wait_for_event("serviceworker")
    session = ExtensionSession(context, worker, worker.url.split("/")[2], accounts)
    session_box["session"] = session
    # Let the install-time fetch settle (it fails on the dead proxy or hits
    # the route) before asking for a fresh copy through the route.
    worker.evaluate(
        """() => new Promise(resolve => {
             const check = () => chrome.storage.local.get("listStatus").then(({listStatus}) =>
               listStatus ? resolve() : setTimeout(check, 50));
             check();
           })"""
    )
    result = session.refresh_list()
    assert result["ok"], result
    try:
        yield session
    finally:
        context.close()
