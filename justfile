default:
    @just --list

# Unpacked builds to load in a browser (chrome://extensions → Load unpacked; about:debugging in Firefox).
build:
    uv run ai-reply-hider build-extension --browser chromium --output dist/chromium
    uv run ai-reply-hider build-extension --browser firefox --output dist/firefox

# Builds the extension and reloads it in the owner's own Chrome, where dist/chromium is loaded unpacked.
reload: build
    ~/.agents/scripts/reload-chrome-extensions "AI Reply Hider"

# Pre-push gate: formatting, lint and type checks; no tests.
check-fast:
    uv run ruff format --check .
    uv run ruff check .
    uv run ty check tooling tests
    npx -y @biomejs/biome@2.2.4 lint extension/src

check: check-fast
    uv run pytest -n auto

test:
    uv run pytest -n auto

format:
    uv run ruff format .
    uv run ruff check --fix .

icons:
    uv run ai-reply-hider render-icons

# Regenerates the made-up x.com pages in tests/fixtures from tooling/ai_reply_hider/demo.py.
fixtures:
    uv run ai-reply-hider demo-pages

# Store screenshots and promo tile in store/assets, rendered from the made-up demo thread.
store-assets:
    uv run ai-reply-hider store-assets

# Chrome Web Store and Firefox upload packages, the Firefox source bundle and checksums.
store-release: check-fast build
    uv run ai-reply-hider build-store-release
    npx -y web-ext@8.10.0 lint --source-dir dist/firefox --self-hosted=false --warnings-as-errors

firefox-lint: build
    npx -y web-ext@8.10.0 lint --source-dir dist/firefox --warnings-as-errors
