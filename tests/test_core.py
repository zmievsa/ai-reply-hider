from pathlib import Path

import pytest
from playwright.sync_api import Page

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def core(page: Page) -> Page:
    page.set_content("<title>core</title>")
    page.add_script_tag(path=ROOT / "extension" / "src" / "core.js")
    return page


def test_handles_are_normalized_from_every_form_people_paste(core: Page) -> None:
    result = core.evaluate(
        """() => ["@SomeHandle", " somehandle ", "https://x.com/SomeHandle", "https://twitter.com/somehandle/status/1",
                  "x.com/somehandle", "not a handle", "", null].map(AIReplyHiderCore.normalizeHandle)"""
    )
    assert result == ["somehandle", "somehandle", "somehandle", "somehandle", None, None, None, None]


def test_list_parsing_assigns_each_account_its_review_tier(core: Page) -> None:
    parsed = core.evaluate(
        """() => AIReplyHiderCore.parseList({
             updated_at: "2026-11-21T19:16:18Z",
             accounts: [
               {username: "Confirmed_One", levelsio: "confirmed", ryanvogel: null},
               {username: "likely1", levelsio: "likely", ryanvogel: "flagged"},
               {username: "old1", levelsio: "blocked", ryanvogel: null},
               {username: "clank1", levelsio: null, ryanvogel: "flagged"},
               {username: "future1", levelsio: "something-new", ryanvogel: null},
               {username: "confirmed_one", levelsio: "likely"},
               {username: "bad handle!", levelsio: "confirmed"},
               null
             ]
           })"""
    )
    assert parsed == {
        "updatedAt": "2026-11-21T19:16:18Z",
        "total": 5,
        "counts": {"confirmed": 1, "likely": 1, "blocked": 2, "clankwall": 1},
        "accounts": {
            "confirmed_one": "confirmed",
            "likely1": "likely",
            "old1": "blocked",
            "clank1": "clankwall",
            "future1": "blocked",
        },
    }


@pytest.mark.parametrize("payload", ["null", "{}", "{accounts: 'nope'}", "[]"])
def test_a_malformed_list_is_rejected(core: Page, payload: str) -> None:
    error = core.evaluate(
        f"() => {{ try {{ AIReplyHiderCore.parseList({payload}); return null; }} catch (e) {{ return e.message; }} }}"
    )
    assert error == "The list response has no accounts array."


def test_stored_settings_are_repaired_and_defaults_fill_gaps(core: Page) -> None:
    result = core.evaluate(
        """() => [
             AIReplyHiderCore.mergeSettings(undefined),
             AIReplyHiderCore.mergeSettings({enabled: "yes", tiers: {likely: false, bogus: true},
                                             allowlist: ["@Bob", "bob", "alice", "bad handle!"]})
           ]"""
    )
    everything = {"confirmed": True, "likely": True, "blocked": True, "clankwall": True}
    assert result == [
        {"enabled": True, "tiers": everything, "allowlist": []},
        {"enabled": True, "tiers": {**everything, "likely": False}, "allowlist": ["alice", "bob"]},
    ]


def test_matcher_honours_switch_tiers_allowlist_and_page_exemptions(core: Page) -> None:
    result = core.evaluate(
        """() => {
             const list = {accounts: {bot: "confirmed", maybe: "likely", friend: "confirmed"}};
             const settings = AIReplyHiderCore.mergeSettings({tiers: {likely: false}, allowlist: ["friend"]});
             const matches = AIReplyHiderCore.buildMatcher(list, settings);
             const off = AIReplyHiderCore.buildMatcher(list, AIReplyHiderCore.mergeSettings({enabled: false}));
             return [matches("BOT"), matches("maybe"), matches("friend"), matches("human"), matches(null),
                     matches("bot", new Set(["bot"])), off("bot")];
           }"""
    )
    assert result == ["confirmed", None, None, None, None, None, None]


@pytest.mark.parametrize(
    ("path", "exempt", "focal"),
    [
        ("/home", [], None),
        ("/", [], None),
        ("/i/status/1", [], "1"),
        ("/search", [], None),
        ("/SomeBot", ["somebot"], None),
        ("/somebot/with_replies", ["somebot"], None),
        ("/somebot/status/123", [], "123"),
        ("/somebot/status/123/photo/1", [], "123"),
    ],
)
def test_what_the_user_opened_on_purpose_stays_visible(
    core: Page, path: str, exempt: list[str], focal: str | None
) -> None:
    intent = core.evaluate(
        "path => { const i = AIReplyHiderCore.pageIntent(path); return [[...i.exempt], i.focalPostId]; }", path
    )
    assert intent == [exempt, focal]
