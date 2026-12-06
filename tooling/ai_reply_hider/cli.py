"""Build, package and fixture tooling for the AI Reply Hider extension."""

import base64
import hashlib
import json
import shutil
import tempfile
import zipfile
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Annotated, Literal

import typer

from ai_reply_hider import demo

if TYPE_CHECKING:
    from playwright.sync_api import Page as PlaywrightPage

ROOT = Path(__file__).resolve().parents[2]
EXTENSION = ROOT / "extension"
ICON_SIZES = (16, 32, 48, 96, 128)
FIXED_ZIP_TIME = (2026, 1, 1, 0, 0, 0)
LIST_URL = "https://blockedforaireply.levels.io/api/accounts.json"
FIXTURE_PAGES = ("home", "replies", "quote")

app = typer.Typer(no_args_is_help=True)

Browser = Literal["chromium", "firefox"]


def browser_manifest(browser: Browser) -> dict[str, object]:
    manifest = json.loads((EXTENSION / "manifest.json").read_text())
    if browser == "firefox":
        # Firefox runs MV3 backgrounds as event pages, not service workers.
        manifest["background"] = {"scripts": ["src/core.js", "src/background.js"]}
    else:
        manifest.pop("browser_specific_settings", None)
    return manifest


@app.command("build-extension")
def build_extension(
    output: Annotated[Path, typer.Option(help="Directory to write the unpacked extension to.")],
    browser: Annotated[Browser, typer.Option(help="Target browser family.")] = "chromium",
) -> None:
    """Write an unpacked extension for one browser family."""
    if output.exists():
        shutil.rmtree(output)
    shutil.copytree(EXTENSION / "src", output / "src")
    (output / "assets").mkdir(parents=True)
    for size in ICON_SIZES:
        shutil.copy2(EXTENSION / "assets" / f"icon{size}.png", output / "assets")
    manifest = browser_manifest(browser)
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    typer.echo(f"Built {browser} extension at {output.resolve()}")


def write_deterministic_zip(target: Path, files: list[tuple[Path, str]]) -> None:
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for source, name in sorted(files, key=lambda item: item[1]):
            info = zipfile.ZipInfo(name, date_time=FIXED_ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, source.read_bytes())


def directory_files(source: Path) -> list[tuple[Path, str]]:
    return [(path, path.relative_to(source).as_posix()) for path in source.rglob("*") if path.is_file()]


def review_source_files() -> list[tuple[Path, str]]:
    included = [
        EXTENSION,
        ROOT / "tooling",
        ROOT / "README.md",
        ROOT / "pyproject.toml",
        ROOT / "uv.lock",
        ROOT / "justfile",
        ROOT / "store" / "REVIEWER_NOTES.md",
    ]
    files: list[tuple[Path, str]] = []
    for path in included:
        if path.is_dir():
            files.extend(
                (child, child.relative_to(ROOT).as_posix())
                for child in path.rglob("*")
                if child.is_file() and "__pycache__" not in child.parts
            )
        elif path.exists():
            files.append((path, path.relative_to(ROOT).as_posix()))
    return files


@app.command("build-store-release")
def build_store_release(
    output: Annotated[Path, typer.Option()] = ROOT / "dist" / "store-release",
) -> None:
    """Build the Chrome and Firefox upload packages, the Firefox source bundle and checksums."""
    version = json.loads((EXTENSION / "manifest.json").read_text())["version"]
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)
    builds = output / "build"
    archives = []
    for browser, label in (("chromium", "chrome"), ("firefox", "firefox")):
        build_extension(builds / browser, browser)
        archive = output / f"ai-reply-hider-{label}-{version}.zip"
        write_deterministic_zip(archive, directory_files(builds / browser))
        archives.append(archive)
    source = output / f"ai-reply-hider-firefox-source-{version}.zip"
    write_deterministic_zip(source, review_source_files())
    archives.append(source)
    sums = "".join(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n" for path in archives)
    (output / "SHA256SUMS").write_text(sums)
    shutil.rmtree(builds)
    typer.echo(f"Store release {version} at {output.resolve()}")


@app.command("render-icons")
def render_icons() -> None:
    """Render extension/assets/icon.svg to the PNG sizes the manifests use."""
    from playwright.sync_api import sync_playwright  # noqa: PLC0415 - dev-only dependency

    svg = (EXTENSION / "assets" / "icon.svg").read_text()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for size in ICON_SIZES:
            page = browser.new_page(viewport={"width": size, "height": size})
            page.set_content(
                f"<style>html,body{{margin:0;background:transparent}}svg{{width:{size}px;height:{size}px;display:block}}</style>{svg}"
            )
            page.screenshot(path=EXTENSION / "assets" / f"icon{size}.png", omit_background=True)
            page.close()
        browser.close()
    typer.echo("Rendered icons")


@app.command("demo-pages")
def demo_pages(
    output: Annotated[Path, typer.Option(help="Directory for the test fixtures.")] = ROOT / "tests" / "fixtures",
) -> None:
    """Write the made-up x.com pages the tests load (see `demo.py`)."""
    output.mkdir(parents=True, exist_ok=True)
    for name in FIXTURE_PAGES:
        (output / f"{name}.html").write_text(demo.render(demo.PAGES[name]))
    typer.echo(f"Wrote {', '.join(FIXTURE_PAGES)} to {output}")


def demo_list(updated_at: str) -> dict[str, object]:
    """A list server response that names only the made-up AI reply accounts."""
    accounts = [
        {
            "id": str(index),
            "username": account.handle,
            "sources": ["levelsio"],
            "levelsio": "confirmed",
            "ryanvogel": None,
            "reason": "ai_reply",
        }
        for index, account in enumerate(demo.AI_REPLIERS, start=1)
    ]
    return {"updated_at": updated_at, "generated_at": updated_at[:10], "total": len(accounts), "accounts": accounts}


@app.command("store-assets")
def store_assets(
    output: Annotated[Path, typer.Option(help="Directory for the screenshots and the promo tile.")] = ROOT
    / "store"
    / "assets",
) -> None:
    """Render the store screenshots (1280x800) and the promo tile (440x280) from the made-up demo thread."""
    from playwright.sync_api import Route, expect, sync_playwright  # noqa: PLC0415 - dev-only dependency

    output.mkdir(parents=True, exist_ok=True)
    demo_html = demo.render(demo.DEMO)
    updated_at = (datetime.now(UTC) - timedelta(minutes=12)).strftime("%Y-%m-%dT%H:%M:%SZ")
    list_body = json.dumps(demo_list(updated_at))

    def serve_page(route: Route) -> None:
        if route.request.resource_type == "document":
            route.fulfill(status=200, content_type="text/html", body=demo_html)
        else:
            route.abort()

    with tempfile.TemporaryDirectory() as temp, sync_playwright() as playwright:
        build_extension(Path(temp) / "extension", "chromium")
        context = playwright.chromium.launch_persistent_context(
            str(Path(temp) / "profile"),
            channel="chromium",
            headless=True,
            viewport={"width": 1280, "height": 800},
            device_scale_factor=1,
            color_scheme="dark",
            args=[
                f"--disable-extensions-except={Path(temp) / 'extension'}",
                f"--load-extension={Path(temp) / 'extension'}",
                # Nothing the routes miss reaches the network.
                "--proxy-server=127.0.0.1:9",
            ],
        )
        context.route(
            LIST_URL, lambda route: route.fulfill(status=200, content_type="application/json", body=list_body)
        )
        context.route("https://x.com/**", serve_page)
        worker = context.service_workers[0] if context.service_workers else context.wait_for_event("serviceworker")
        extension_id = worker.url.split("/")[2]
        popup = context.new_page()
        popup.goto(f"chrome-extension://{extension_id}/src/popup.html")
        result = popup.evaluate("() => chrome.runtime.sendMessage({type: 'refresh-list'})")
        if not result["ok"]:
            raise typer.BadParameter(f"The demo list did not load: {result}")
        popup.close()

        backdrop = capture_thread(context.new_page(), output)

        popup = context.new_page()
        popup.set_viewport_size({"width": 340, "height": 800})
        popup.goto(f"chrome-extension://{extension_id}/src/popup.html")
        expect(popup.locator("#list-summary")).to_contain_text(f"{len(demo.AI_REPLIERS)} accounts")
        popup_png = popup.locator("body").screenshot()
        popup.close()

        canvas = context.new_page()
        canvas.set_content(popup_canvas(backdrop, popup_png))
        canvas.wait_for_load_state()
        canvas.screenshot(path=output / "screenshot-4-popup.png")
        canvas.close()
        # A fresh page: shrinking the 1280x800 canvas left stale tiles in the 440x280 capture.
        tile = context.new_page()
        tile.set_viewport_size({"width": 440, "height": 280})
        tile.set_content(promo_tile())
        tile.wait_for_load_state()
        tile.screenshot(path=output / "promo-tile-440x280.png")
        context.close()
    typer.echo(f"Store assets at {output}")


def capture_thread(page: PlaywrightPage, output: Path) -> bytes:
    """Screenshots 1-3 of the demo thread; returns the thread with the panel closed, for the popup's backdrop."""
    from playwright.sync_api import expect  # noqa: PLC0415 - dev-only dependency

    hidden = len([post for post in demo.DEMO.posts if post.author in demo.AI_REPLIERS])
    page.goto(demo.DEMO.url)
    pill = page.locator("arh-indicator .pill")
    expect(pill).to_have_text(f"Hidden {hidden}")
    page.screenshot(path=output / "screenshot-1-thread.png")
    pill.click()
    expect(page.locator("arh-indicator .panel")).to_be_visible()
    page.screenshot(path=output / "screenshot-2-panel.png")
    page.locator("arh-indicator .reveal").click()
    expect(page.locator("html")).to_have_attribute("data-arh-reveal", "")
    # Close the panel so it doesn't cover the revealed posts.
    pill.click()
    expect(page.locator("arh-indicator .panel")).to_be_hidden()
    page.screenshot(path=output / "screenshot-3-revealed.png")
    pill.click()
    page.locator("arh-indicator .reveal").click()
    pill.click()
    expect(page.locator("html")).not_to_have_attribute("data-arh-reveal", "")
    return page.screenshot()


def data_uri(png: bytes) -> str:
    return "data:image/png;base64," + base64.b64encode(png).decode()


def popup_canvas(backdrop: bytes, popup: bytes) -> str:
    """The demo thread, dimmed, with the toolbar popup open over its top-right corner."""
    return f"""<!doctype html><style>
      html, body {{ margin: 0; width: 1280px; height: 800px; overflow: hidden; background: #000; }}
      .back {{ position: absolute; inset: 0; width: 1280px; height: 800px; filter: brightness(.45); }}
      .popup {{ position: absolute; top: 24px; right: 40px; border-radius: 12px; border: 1px solid #3e4144;
        box-shadow: 0 12px 40px rgba(0,0,0,.6); }}
    </style><img class="back" src="{data_uri(backdrop)}"><img class="popup" src="{data_uri(popup)}">"""


def promo_tile() -> str:
    icon = (EXTENSION / "assets" / "icon.svg").read_text()
    return f"""<!doctype html><style>
      html, body {{ margin: 0; width: 440px; height: 280px; overflow: hidden; }}
      body {{ background: radial-gradient(circle at 20% 15%, #1f2a36 0, #0f1419 60%); color: #e7e9ea;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        display: flex; flex-direction: column; justify-content: center; padding: 0 36px; box-sizing: border-box; }}
      svg {{ width: 72px; height: 72px; margin-bottom: 18px; }}
      h1 {{ margin: 0; font-size: 34px; line-height: 38px; letter-spacing: -.5px; }}
      p {{ margin: 10px 0 0; font-size: 17px; line-height: 22px; color: #8b98a5; }}
    </style>{icon}<h1>AI Reply Hider</h1><p>Read reply threads on X without the AI replies.</p>"""


if __name__ == "__main__":
    app()
