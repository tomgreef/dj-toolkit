# Changelog

Changes people would notice, newest first. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and versions follow [Semantic Versioning](https://semver.org/). Each release's section becomes its release notes.

## [Unreleased]

## [0.2.0] - 2026-12-31

### Added

- On first launch, choose which pages to show in the sidebar. Existing installs keep their saved choices.
- Use **Choose pages…** under Appearance to hide sidebar pages or bring them back.

### Changed

- The software from other people inside the app is updated to newer versions, including the part that writes MP3
  files. Nothing in how you use the app changes.

### Fixed

- On the Requests page, a screen reader now names the ideas list instead of calling it a scroll area, and a ring
  shows where Tab has got to while the list has focus. Tab also walks down the page as it reads: the list, then each
  Vote, then **See every idea on GitHub**.

## [0.1.6] - 2026-12-04

### Changed

- Spotify sync carries on matching by itself while the app is open. When Spotify asks the app to wait, it waits that
  long plus a few seconds, shows a countdown, and matches again, so a big library no longer needs a click every time.
  It only previews: **Sync playlists** is still yours to press. Cancel stops the waiting.
- Spotify sync now searches one new track every 5 seconds, the way a person would, so a long run doesn't run into
  Spotify's limit. A library of 1000 new tracks takes about 85 minutes; tracks matched before are free.
- The software from other people inside the app is updated to newer versions.

## [0.1.5] - 2026-11-29

### Changed

- The software from other people inside the app is updated to newer versions, including the parts that analyse the
  tempo of a track. Nothing in how you use the app changes.

## [0.1.4] - 2026-11-15

### Changed

- The software from other people inside the app is updated to newer versions, including the part that writes MP3
  files. Nothing in how you use the app changes.

### Fixed

- On the Tutorials page, a screen reader now says "Posts area" for the posts under a tutorial, and a ring shows when
  Tab has reached them, in Booth and Daylight. Thanks to @lijin68.

## [0.1.3] - 2026-11-01

### Added

- The downloads now say what is inside them. `THIRD-PARTY-LICENSES.txt` lists the software from other people in the
  app, each part's licence and where its source is, and carries the full licence texts. It is next to `DJ Toolkit.exe`
  on Windows, and on a Mac inside the app (right-click it, *Show Package Contents*, *Contents*, *Resources*).

## [0.1.2] - 2026-10-31

### Added

- You can change the Spotify callback port (Spotify sync, More, Callback port) if something else uses 8888.
- You can now check a download. GitHub keeps a signed record of where each file was built, and the release has a
  `SHA256SUMS.txt` to check it arrived whole. How:
  [Check a download](https://github.com/tomgreef/dj-toolkit/blob/main/docs/releasing.md#check-a-download).
- Each release now has a list of the libraries inside the app, one for Windows and one for Mac (a software bill of
  materials), so a company or a security scanner can see what the download is made of. It says what it leaves out in
  [Check a download](https://github.com/tomgreef/dj-toolkit/blob/main/docs/releasing.md#check-a-download).

### Fixed

- The Spotify page works with the keyboard and a screen reader. Tab reaches every control, including the preview
  table: the arrow keys move between playlists, and a ring shows where you are, in Booth and Daylight. A screen reader
  now names every field.
- The **More** menu on the Spotify page is readable in the Daylight theme: its background and text follow the theme, and
  the entry that is switched off looks switched off.

## [0.1.1] - 2026-10-29

### Changed

- The repository is now `tomgreef/dj-toolkit`, to match the name of the app, and the website moved to
  `tomgreef.github.io/dj-toolkit/`. Old repository links redirect; the old website address doesn't.

### Fixed

- The Requests page loads the most-voted ideas again. Version 0.1.0 looked them up under the repository's old name and
  can't find them, so update to this version.
- On macOS, Open the unmatched report (Spotify sync, More) now opens the report. It only worked on Windows.

## [0.1.0] - 2026-10-28

### Added

- Open-source setup: MIT licence, contributor guide, code of conduct, security policy, issue and pull request
  templates, and CI on Windows and macOS.
- Rules for working together: from issue to merged pull request, roles from contributor to maintainer
  (`GOVERNANCE.md`), Dependabot updates, and GitHub's security checks on every pull request.
- A harness for AI-assisted work: `AGENTS.md`, one command that checks everything (`tools/check.py`), real-window
  screenshots in both themes (`tools/screenshots.py`), and guardrail tests that turn the project's written rules
  into checks.
- A landing page in `website/` (Astro), published with GitHub Pages.
- **Requests**, a new page: the most-voted ideas from GitHub, with ways to vote, suggest a feature and report a bug
  (pre-filled). The website lists the same ideas.
- **macOS support**, and downloads for Windows and macOS built by GitHub Actions, each checked with `--self-test`.
- Shortcut hints follow the system (Ctrl on Windows, Cmd on macOS).

### Changed

- The code is formatted with ruff, and dependencies are pinned to the versions the tests pass with.
- The music folder field's example no longer shows a personal folder name.

## Before the open-source release

Acapella prep (lock four beats, set the start, playhead, loop, click, scratch, export with a count-in and the BPM
tagged), Spotify sync (a port of the owner's TypeScript tool, with a guided setup), tutorials with an anonymous local
Q&A, and the Booth and Daylight looks with an accent picker. The reasoning is in
[docs/ux/DECISIONS.md](docs/ux/DECISIONS.md).
