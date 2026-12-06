"""The content scripts in Firefox and WebKit.

Playwright can't install extensions in those browsers, so the scripts are
injected into the saved pages with a small stand-in for `browser.storage`.
The packaged Chromium build is covered in test_hiding.py.
"""

import json
from collections.abc import Iterator
from pathlib import Path

import pytest
from playwright.sync_api import Browser, Page, Playwright, Route, expect

from tests.conftest import ADA, FIXTURE_URLS, FIXTURES, MARTA, SYNERGY, THOUGHTFUL, VALUE_ADD

pytestmark = pytest.mark.e2e

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ["core.js", "x-dom.js", "content.js"]

STORAGE_STANDIN = """
(initial) => {
  const data = structuredClone(initial);
  const listeners = [];
  globalThis.browser = {
    storage: {
      local: {
        async get(keys) {
          const names = Array.isArray(keys) ? keys : [keys];
          return Object.fromEntries(names.filter(name => name in data).map(name => [name, data[name]]));
        },
        async set(values) {
          const changes = {};
          for (const [name, value] of Object.entries(values)) {
            changes[name] = {oldValue: data[name], newValue: value};
            data[name] = value;
          }
          listeners.forEach(listener => listener(changes, "local"));
        }
      },
      onChanged: { addListener(listener) { listeners.push(listener); } }
    }
  };
}
"""


@pytest.fixture(params=["firefox", "webkit"])
def engine(playwright_runtime: Playwright, request: pytest.FixtureRequest) -> Iterator[Browser]:
    browser = getattr(playwright_runtime, request.param).launch()
    yield browser
    browser.close()


def open_with_scripts(engine: Browser, name: str, handles: list[str]) -> Page:
    page = engine.new_page()
    body = (FIXTURES / f"{name}.html").read_text()

    def fulfill(route: Route) -> None:
        if route.request.resource_type == "document":
            route.fulfill(status=200, content_type="text/html", body=body)
        else:
            route.abort()

    page.route("**/*", fulfill)
    stored = {
        "list": {"total": len(handles), "accounts": dict.fromkeys(handles, "confirmed")},
        "settings": {"enabled": True},
    }
    page.add_init_script(f"({STORAGE_STANDIN})({json.dumps(stored)})")
    page.goto(FIXTURE_URLS[name])
    for script in SCRIPTS:
        page.add_script_tag(path=ROOT / "extension" / "src" / script)
    return page


def authored(page: Page, handle: str):
    return page.locator('[data-testid="cellInnerDiv"]').filter(
        has=page.locator(f'article [data-testid="User-Name"] a[href="/{handle}"]')
    )


def test_timeline_hiding(engine: Browser) -> None:
    page = open_with_scripts(engine, "home", [THOUGHTFUL])
    expect(authored(page, THOUGHTFUL).first).to_be_hidden()
    expect(authored(page, MARTA).first).to_be_visible()
    expect(page.locator("arh-indicator .pill")).to_have_text("Hidden 2")


def test_replies_and_quotes(engine: Browser) -> None:
    page = open_with_scripts(engine, "replies", [VALUE_ADD, SYNERGY])
    expect(authored(page, VALUE_ADD)).to_be_hidden()
    expect(authored(page, ADA).first).to_be_visible()
    expect(page.locator("[data-arh-hidden-quote]")).to_be_hidden()
    expect(page.locator("arh-indicator .pill")).to_have_text("Hidden 2")


def test_always_show_from_the_indicator(engine: Browser) -> None:
    page = open_with_scripts(engine, "home", [THOUGHTFUL])
    page.locator("arh-indicator .pill").click()
    page.locator("arh-indicator").get_by_role("button", name="Always show").click()
    expect(authored(page, THOUGHTFUL).first).to_be_visible()
    expect(page.locator("arh-indicator")).to_have_count(0)
