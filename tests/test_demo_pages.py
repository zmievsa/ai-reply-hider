"""The committed fixtures are the made-up pages, and nothing in them is a real account."""

import re

import pytest

from ai_reply_hider import demo
from ai_reply_hider.cli import FIXTURE_PAGES
from tests.conftest import FIXTURES

# X's own pages that a profile-looking link can point to.
X_PAGES = {"home", "explore", "notifications", "messages"}


@pytest.mark.parametrize("name", FIXTURE_PAGES)
def test_the_committed_fixture_is_the_generated_page(name: str) -> None:
    assert (FIXTURES / f"{name}.html").read_text() == demo.render(demo.PAGES[name]), "Run `just fixtures`."


@pytest.mark.parametrize("name", demo.PAGES)
def test_every_handle_on_a_page_is_made_up(name: str) -> None:
    html = demo.render(demo.PAGES[name])
    handles = {match.lower() for match in re.findall(r'href="/([A-Za-z0-9_]+)"', html)} - X_PAGES
    handles |= {match.lower() for match in re.findall(r"@([A-Za-z0-9_]+)", html)}
    handles |= {match.lower() for match in re.findall(r"UserAvatar-Container-([A-Za-z0-9_]+)", html)}
    made_up = {account.handle for account in demo.ACCOUNTS}
    assert handles <= made_up
    # X handles are at most 15 characters, so these can't be anyone's.
    assert all(len(handle) > 15 for handle in made_up)


def test_pages_load_nothing_from_the_network() -> None:
    for page in demo.PAGES.values():
        assert not re.search(r'(src|href)="(https?:)?//', demo.render(page))
