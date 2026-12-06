# Submission status

| Store | Status |
|---|---|
| Chrome Web Store | Not submitted (2026-12-06, run AI1-cws2). Blocked before the listing steps. Stas said he uploaded the zip, but window 120125 ("Chrome Web Store Developer Dashboard", the only tab) still shows the "Add new item" dialog with an empty "Drop a ZIP or CRX file here" area, so no item ID was found. A native "Open" file panel (window 120359) with a "Go to folder" sheet, path `/Volumes/Perplexity Installer`, is attached to that window. Chrome was activated, but focus stayed on an unidentified Chrome window (120366), so the dashboard could not be verified as the target. Nothing was typed or clicked. To continue: close the stale file panel and the Add new item dialog by hand, confirm the AI Reply Hider item exists in the dashboard list, then fill the listing from `LISTING.md`. Package `ai-reply-hider-chrome-0.1.1.zip` is built and checksum-verified. |
| Firefox Add-ons | Submitted 2026-12-06, awaiting review (add-on slug `ai-reply-hider-for-x`, listed on the Developer Hub as "Awaiting Review"). Homepage, support website, privacy policy, reviewer notes, categories, MIT license and four captioned screenshots are set. Source code not requested (answered No). Developer Hub: `https://addons.mozilla.org/en-US/developers/addon/ai-reply-hider-for-x/`. |

Decided (2026-12-04/06): publish under Stas's own name, repository public under
the MIT license, privacy policy served from this repository, support through
GitHub issues.

Renamed 2026-12-06 from "AI Reply Hider for X" to "AI Reply Hider" (version
0.1.1) to use X Corp.'s name as little as possible: the listing names x.com only
to say where it works, next to the non-affiliation and trademark lines. The
Firefox submission still carries 0.1.0 under the old name, so on the
[Developer Hub](https://addons.mozilla.org/en-US/developers/addon/ai-reply-hider-for-x/):
upload `ai-reply-hider-firefox-0.1.1.zip` as a new version, change the listing
name to "AI Reply Hider" and the add-on URL slug to `ai-reply-hider`, paste the
updated description from LISTING.md. The add-on ID `ai-reply-hider@zmievsa.github.io` stays.

## Steps for Stas

Everything below needs Stas's own accounts; nothing was signed in to or created
for him.

1. Send the heads-up in [HEADS_UP_PIETER_LEVELS.md](HEADS_UP_PIETER_LEVELS.md).
2. On the Mac, in this repository: `just store-release`. It runs `just check`
   and writes `dist/store-release/` with `ai-reply-hider-chrome-0.1.1.zip`,
   `ai-reply-hider-firefox-0.1.1.zip`, `ai-reply-hider-firefox-source-0.1.1.zip`
   and `SHA256SUMS`.

### Chrome Web Store

3. Open the [developer dashboard](https://chrome.google.com/webstore/devconsole)
   with the Google account to publish from. The first time, it asks you to
   accept the developer agreement and pay a one-time registration fee.
4. **Add new item** → upload `ai-reply-hider-chrome-0.1.1.zip`.
5. **Store listing**: paste the description, category and language from
   [LISTING.md](LISTING.md). Upload the four screenshots and the small promo
   tile from `store/assets/` in the listed order. Set the homepage and
   support URLs from LISTING.md.
6. **Privacy**: paste the single purpose and each permission justification,
   answer "No, I am not using remote code", tick only **Website content**,
   tick the three certifications, and paste the privacy policy URL.
7. **Distribution**: free, public (or unlisted for a first round), all regions.
8. **Submit for review**.

### Firefox Add-ons

9. Open the [Developer Hub](https://addons.mozilla.org/developers/) with your
   Mozilla account → **Submit a New Add-on** → **On this site** → upload
   `ai-reply-hider-firefox-0.1.1.zip`.
10. Asked whether the code is minified or bundled: answer No. If a reviewer
    asks for source anyway, upload `ai-reply-hider-firefox-source-0.1.1.zip`.
11. Listing: name, summary and description from LISTING.md; categories
    Social & Communication and Privacy & Security; homepage and support
    website from LISTING.md; license **MIT License**; paste the privacy
    policy; upload the screenshots with their captions.
12. Paste [REVIEWER_NOTES.md](REVIEWER_NOTES.md) into **Notes to reviewers**
    and submit.

### After approval

13. Add both store links to the README and update the table above.

## Sources

- Chrome listing requirements (at least one 1280×800 screenshot, up to 5; the
  440×280 small promo tile is optional): https://developer.chrome.com/docs/webstore/cws-dashboard-listing,
  https://developer.chrome.com/docs/webstore/images
- Chrome registration (developer agreement and one-time fee):
  https://developer.chrome.com/docs/webstore/register
- Chrome privacy tab fields: https://developer.chrome.com/docs/webstore/cws-dashboard-privacy
- AMO submission and source code rules:
  https://extensionworkshop.com/documentation/publish/submitting-an-add-on/,
  https://extensionworkshop.com/documentation/publish/source-code-submission/
