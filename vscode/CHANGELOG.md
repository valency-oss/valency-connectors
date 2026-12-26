# Changelog

All notable changes to the Valency VS Code extension are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `valency-voice` builds a writing guide from academic papers, checks it on held-out work and applies it to drafts.

## [0.2.0] - 2026-10-13

### Changed

- The seven research skills are rewritten for the current Valency MCP tools: researcher profile, collaboration network, fresh collaborators, reading list, similar papers, field landscape and publication trends. They resolve researchers by identity rather than by name string, ask when a name is ambiguous, and handle more edge cases in the data.
- The skills call the canonical author tools of Valency MCP 0.5.0: `get_author_papers` and `get_author_coauthors` (formerly `find_papers_by_researcher` and `find_coauthors`).

## [0.1.8] - 2026-09-02

### Fixed

- The walkthrough reappeared after being closed, up to four times over the first eight seconds after install. The opener retried until it saw a tab labelled "Valency", but the walkthrough tab is labelled "Welcome", so it never stopped early. The walkthrough is now opened exactly once per install: VS Code switches the Welcome editor to it as soon as the walkthrough registers, so no retry is needed.

## [0.1.7] - 2026-09-02

### Fixed

- Reinstalling from the Extensions view showed only the sign-in notification, not the walkthrough. The check for an already-open walkthrough could not tell the "Extension: Valency" details tab apart from the walkthrough tab, so it skipped opening. The opener now judges success by what the open actually changed, and logs each attempt to the Valency output channel.

## [0.1.6] - 2026-09-02

### Fixed

- The walkthrough no longer flashes after it opens. The opener retried the open command with the bare walkthrough id, which made VS Code rebuild the page on every retry; it now opens the sign-in step directly, which VS Code treats as a no-op once the walkthrough is showing, and it skips opening altogether when a Valency walkthrough tab already exists.

## [0.1.5] - 2026-09-02

### Fixed

- Reinstalling after uninstalling did not onboard when the reinstalled version differed from the previously recorded one, because a version change was treated as an automatic update. The extension now uses the `updated` flag VS Code records on every install: fresh installs and reinstalls onboard, while automatic updates and the Update button stay quiet.
- The install registry is now read from the active profile's location as well as the shared extensions folder, so named profiles are detected correctly.

### Added

- A **Valency** output channel that logs each onboarding decision and the install facts behind it.

## [0.1.4] - 2026-09-02

### Fixed

- Reinstalling the same version within one VS Code session did not onboard again: VS Code reuses the existing extension folder in that case instead of re-extracting it, so the folder timestamp used as the install marker never changed. The marker now also uses the install timestamp VS Code records in its extensions registry, which is refreshed on every install.

## [0.1.3] - 2026-09-02

### Changed

- The walkthrough now leads with **Sign in to Valency**, followed by what was installed and running a first skill, so new users connect before anything else.
- Onboarding (walkthrough plus the sign-in notification) now runs again when the extension is reinstalled, not only on the very first install. Updating an already-onboarded install stays quiet.
- The walkthrough is re-opened until VS Code has actually registered it, since opening it too early after startup silently showed the generic Welcome page instead. The sign-in notification no longer waits on the walkthrough.

## [0.1.2] - 2026-09-02

### Added

- A **Valency: Sign in** command that starts the Valency server interactively, which is what triggers the browser sign-in. Chat's automatic server start deliberately suppresses prompts, so this gives users a one-click path to connect. The command shows progress while connecting, then confirms with the number of research tools available (with an **Open Chat** shortcut) or warns with a **Show Output** shortcut if the connection did not complete.
- First-run onboarding: the extension now activates once on install, opens the **Get started with Valency** walkthrough directly (instead of relying on VS Code's install-time heuristics, which skip command-line and repeat installs), and shows a notification with a **Sign in** button.

### Changed

- The walkthrough's second step is now **Sign in to Valency** with a **Sign in** button, replacing the trust-prompt step: MCP servers contributed by extensions are trusted by default, so no trust prompt appears.

## [0.1.1] - 2026-08-31

### Changed

- Removed the cyan gallery banner so the Marketplace listing header uses the default background instead of rendering the cyan icon on a matching cyan field.

## [0.1.0] - 2026-08-31

### Added

- MCP server definition provider registering the hosted Valency Bond endpoint (`https://mcp.valency.io/`), with trust and OAuth sign-in handled entirely by VS Code.
- Seven agent skills vendored from `valency-skills`: `valency-profile`, `valency-landscape`, `valency-similar`, `valency-trends`, `valency-network`, `valency-reading-list`, and `valency-fresh-collaborators`.
- A three-step **Get started with Valency** walkthrough covering what was installed, the trust prompt and browser sign-in, and a first skill run.
