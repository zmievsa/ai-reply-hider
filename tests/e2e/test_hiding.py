"""The packaged extension against pages saved from x.com."""

import re
import time

import pytest
from playwright.sync_api import Page, expect

from tests.conftest import (
    ADA,
    FIXTURES,
    GREAT_POINT,
    GROWTH,
    LIST_URL,
    MARTA,
    SYNERGY,
    THOUGHTFUL,
    VALUE_ADD,
    ExtensionSession,
    account,
)

pytestmark = pytest.mark.e2e

HIDDEN = "[data-arh-hidden]"


def authored_cells(page: Page, handle: str):
    """Timeline cells whose post `handle` wrote. A quoted author's name carries no link."""
    return page.locator('[data-testid="cellInnerDiv"]').filter(
        has=page.locator(f'article [data-testid="User-Name"] a[href="/{handle}"]')
    )


def wait_for_storage(extension: ExtensionSession, predicate, timeout_s: float = 5) -> None:
    deadline = time.monotonic() + timeout_s
    while not predicate(extension.storage("settings") or {}):
        assert time.monotonic() < deadline, extension.storage("settings")
        time.sleep(0.05)


def pill(page: Page):
    return page.locator("arh-indicator .pill")


def test_listed_authors_disappear_from_the_home_timeline(extension: ExtensionSession) -> None:
    page = extension.open_fixture("home")
    listed = authored_cells(page, THOUGHTFUL)
    expect(listed).to_have_count(2)
    for index in range(2):
        expect(listed.nth(index)).to_be_hidden()
    expect(authored_cells(page, MARTA).first).to_be_visible()
    expect(pill(page)).to_have_text("Hidden 2")


@pytest.mark.list_accounts([account(VALUE_ADD, "likely"), account(GROWTH), account(SYNERGY)])
def test_listed_repliers_disappear_and_a_listed_quote_collapses(extension: ExtensionSession) -> None:
    page = extension.open_fixture("replies")
    expect(authored_cells(page, VALUE_ADD)).to_be_hidden()
    expect(authored_cells(page, GROWTH)).to_be_hidden()
    expect(authored_cells(page, MARTA)).to_be_visible()

    # The focal post quotes a listed account: only the quote goes.
    focal = authored_cells(page, ADA).first
    expect(focal).to_be_visible()
    quote = focal.locator("[data-arh-hidden-quote]")
    expect(quote).to_have_count(1)
    expect(quote).to_be_hidden()
    expect(quote).to_contain_text(f"@{SYNERGY}")
    expect(pill(page)).to_have_text("Hidden 3")


@pytest.mark.list_accounts([account(ADA), account(GREAT_POINT)])
def test_the_opened_post_stays_but_its_authors_other_replies_go(extension: ExtensionSession) -> None:
    page = extension.open_fixture("quote")
    author = authored_cells(page, ADA)
    expect(author).to_have_count(2)
    # The post the user opened, with the author's own quote inside it.
    expect(author.first).to_be_visible()
    expect(page.locator("[data-arh-hidden-quote]")).to_have_count(0)
    # The same account's reply further down the thread.
    expect(author.nth(1)).to_be_hidden()
    expect(authored_cells(page, GREAT_POINT)).to_be_hidden()
    expect(pill(page)).to_have_text("Hidden 2")


@pytest.mark.list_accounts([account(ADA)])
def test_a_listed_accounts_profile_shows_its_posts(extension: ExtensionSession) -> None:
    page = extension.context.new_page()
    extension.serve_fixture(page, "quote")
    page.goto(f"https://x.com/{ADA}")
    expect(authored_cells(page, ADA).first).to_be_visible()
    expect(authored_cells(page, ADA).nth(1)).to_be_visible()
    expect(page.locator("arh-indicator")).to_have_count(0)


def test_the_pill_sits_inside_the_timeline_column(extension: ExtensionSession) -> None:
    page = extension.open_fixture("home")
    page.set_viewport_size({"width": 1280, "height": 800})
    expect(pill(page)).to_be_visible()
    column = page.locator('[data-testid="primaryColumn"]').bounding_box()
    box = pill(page).bounding_box()
    assert column
    assert box
    assert column["x"] <= box["x"] <= column["x"] + 40


def test_reveal_and_always_show_from_the_indicator(extension: ExtensionSession) -> None:
    page = extension.open_fixture("home")
    listed = authored_cells(page, THOUGHTFUL)
    expect(listed.first).to_be_hidden()

    pill(page).click()
    panel = page.locator("arh-indicator .panel")
    expect(panel).to_be_visible()
    expect(panel.locator("li")).to_have_count(1)
    expect(panel.locator("li")).to_contain_text(f"@{THOUGHTFUL}")
    expect(panel.locator("li")).to_contain_text("×2")

    panel.get_by_role("button", name="Show them on this page").click()
    expect(listed.first).to_be_visible()
    expect(page.locator("html")).to_have_attribute("data-arh-reveal", "")
    panel.get_by_role("button", name="Hide them again").click()
    expect(listed.first).to_be_hidden()

    panel.get_by_role("button", name="Always show").click()
    expect(listed.first).to_be_visible()
    expect(page.locator(HIDDEN)).to_have_count(0)
    expect(page.locator("arh-indicator")).to_have_count(0)
    assert extension.storage("settings")["allowlist"] == [THOUGHTFUL]


def test_posts_that_arrive_while_scrolling_are_hidden_too(extension: ExtensionSession) -> None:
    page = extension.open_fixture("home")
    expect(pill(page)).to_have_text("Hidden 2")
    # X's virtual list swaps cells in as the user scrolls; mimic that with a
    # fresh copy of a listed author's cell under a new post id.
    page.evaluate(
        """() => {
             const original = document.querySelector(
               '[data-testid="cellInnerDiv"]:has(a[href="/thoughtful_take_bot"])');
             const copy = original.cloneNode(true);
             copy.removeAttribute("data-arh-hidden");
             for (const link of copy.querySelectorAll('a[href*="/status/"]')) {
               link.setAttribute("href", link.getAttribute("href").replace(/status\\/\\d+/, "status/1"));
             }
             copy.id = "arrived";
             original.parentElement.append(copy);
           }"""
    )
    expect(page.locator("#arrived")).to_be_hidden()
    expect(pill(page)).to_have_text("Hidden 3")


def test_navigation_inside_x_resets_the_count(extension: ExtensionSession) -> None:
    page = extension.open_fixture("home")
    expect(pill(page)).to_have_text("Hidden 2")
    page.evaluate(
        """() => {
             history.pushState({}, "", "/explore");
             for (const cell of document.querySelectorAll('[data-testid="cellInnerDiv"]')) cell.remove();
           }"""
    )
    expect(page.locator("arh-indicator")).to_have_count(0)


@pytest.mark.parametrize(
    ("renamed", "description"),
    [
        (r'data-testid="UserAvatar-Container-[^"]*"', "avatar ids renamed"),
        (r'data-testid="(UserAvatar-Container-[^"]*|User-Name)"', "avatar and name ids renamed"),
        (r'data-testid="(UserAvatar-Container-[^"]*|User-Name|tweet|cellInnerDiv)"', "every id renamed"),
    ],
)
def test_hiding_survives_x_renaming_its_test_ids(extension: ExtensionSession, renamed: str, description: str) -> None:
    html = re.sub(renamed, 'data-testid="renamed"', (FIXTURES / "home.html").read_text())
    page = extension.open_fixture("home", html)
    expect(pill(page), description).to_have_text("Hidden 2")
    # Without cells the post itself is hidden.
    expect(page.locator(f'{HIDDEN}:has(a[href="/thoughtful_take_bot"]), article{HIDDEN}').first).to_be_hidden()
    expect(page.locator("article").filter(has=page.locator(f'a[href="/{MARTA}"]')).first).to_be_visible()


def test_an_unreadable_layout_is_reported_instead_of_failing_silently(extension: ExtensionSession) -> None:
    html = (FIXTURES / "home.html").read_text()
    html = re.sub(r'data-testid="(UserAvatar-Container-[^"]*|User-Name)"', "", html)
    html = re.sub(r"(>)@([A-Za-z0-9_]+)(<)", r"\1\2\3", html)
    html = re.sub(r'href="/([A-Za-z0-9_]+)"', r'href="/u/\1"', html)
    page = extension.open_fixture("home", html)
    expect(pill(page)).to_have_text("Can't read posts")


def test_switching_off_or_dropping_a_tier_shows_posts_again(extension: ExtensionSession) -> None:
    page = extension.open_fixture("home")
    listed = authored_cells(page, THOUGHTFUL).first
    expect(listed).to_be_hidden()

    extension.set_storage({"settings": {"enabled": False}})
    expect(listed).to_be_visible()
    extension.set_storage({"settings": {"enabled": True, "tiers": {"confirmed": False}}})
    expect(listed).to_be_visible()
    extension.set_storage({"settings": {"enabled": True}})
    expect(listed).to_be_hidden()


def test_the_extension_contacts_only_the_list_server(extension: ExtensionSession) -> None:
    for name in ("home", "replies", "quote"):
        page = extension.open_fixture(name)
        expect(page.locator("article").first).to_be_attached()
        page.wait_for_timeout(300)
        page.close()
    assert extension.list_requests
    assert set(extension.list_requests) == {LIST_URL}
    assert extension.foreign_requests == []


def test_a_failed_update_keeps_the_last_good_list(extension: ExtensionSession) -> None:
    extension.context.unroute(LIST_URL)
    extension.context.route(LIST_URL, lambda route: route.fulfill(status=503, body="down"))
    result = extension.refresh_list()
    assert result["ok"] is False
    assert result["listStatus"]["error"] == "The list server answered 503."
    assert extension.storage("list")["total"] == 2
    page = extension.open_fixture("home")
    expect(authored_cells(page, THOUGHTFUL).first).to_be_hidden()


def test_the_popup_shows_the_list_and_edits_settings(extension: ExtensionSession) -> None:
    popup = extension.context.new_page()
    popup.goto(f"chrome-extension://{extension.extension_id}/src/popup.html")
    expect(popup.locator("#list-summary")).to_contain_text("2 accounts")
    expect(popup.locator('[data-count="confirmed"]')).to_have_text("1")
    expect(popup.locator('[data-count="likely"]')).to_have_text("1")

    popup.locator('[data-tier="likely"]').uncheck()
    wait_for_storage(extension, lambda settings: settings.get("tiers", {}).get("likely") is False)

    popup.locator("#allow-input").fill("https://x.com/SomeFriend")
    popup.get_by_role("button", name="Add").click()
    expect(popup.locator("#allowlist li")).to_have_count(1)
    expect(popup.locator("#allowlist li")).to_contain_text("@somefriend")
    popup.get_by_role("button", name="Stop always showing @somefriend").click()
    expect(popup.locator("#allowlist li")).to_have_count(0)

    popup.locator("#allow-input").fill("not a handle!")
    popup.get_by_role("button", name="Add").click()
    expect(popup.locator("#allowlist li")).to_have_count(0)

    settings = extension.storage("settings")
    assert settings["tiers"]["likely"] is False
    assert settings["allowlist"] == []
