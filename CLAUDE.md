# CLAUDE.md

Guidance for AI assistants (Claude Code and others) working in this repository.

## Project overview

This repo automates adding free events scraped from [BeClass](https://www.beclass.com/) to a
Google Calendar via a scheduled GitHub Actions workflow. It is a small, single-purpose
personal automation project — not an application with a build system, tests, or dependency
manifest.

## Repository structure

- `beclass_to_calendar.py.txt` — the core automation script (Python). It:
  - Scrapes the BeClass "free events" listing page (`BECLASS_URL`).
  - Filters rows whose title contains "免費" (Chinese for "free").
  - Parses each event's date and assumes a 2-hour duration.
  - Authenticates to the Google Calendar API using a service account
    (`credentials.json`) and inserts each event into the calendar identified by the
    `GOOGLE_CALENDAR_ID` environment variable, using the `Asia/Taipei` timezone.
- `README.md` — currently contains the GitHub Actions workflow definition
  ("Update Free Events Calendar") that is intended to run this script daily
  (cron `0 1 * * *`, i.e. 09:00 Taipei time) and on manual dispatch.

## Known issues / things to fix when working here

These two files are misplaced relative to their intended roles — be aware of this when
making changes, and prefer fixing it as part of any related task:

1. **`beclass_to_calendar.py.txt` has a `.txt` extension.** For the GitHub Actions
   workflow's `python beclass_to_calendar.py` step to work, this file needs to be renamed
   to `beclass_to_calendar.py` (no `.txt`).
2. **The workflow YAML lives in `README.md` instead of `.github/workflows/update_calendar.yml`.**
   GitHub Actions only picks up workflows under `.github/workflows/`, so this YAML needs to
   move there (as its own `.yml` file) for the schedule/dispatch trigger to actually run.

If asked to "make the automation work" or similar, the fix is: move the workflow content
from `README.md` into `.github/workflows/update_calendar.yml`, rename
`beclass_to_calendar.py.txt` to `beclass_to_calendar.py`, and write a fresh `README.md`
describing the project (since the workflow YAML will no longer live there).

## Runtime dependencies

The workflow installs these via pip (no `requirements.txt` exists):
- `requests`
- `beautifulsoup4`
- `google-api-python-client`
- `google-auth`

## Secrets / configuration

The workflow expects these GitHub Actions secrets:
- `GOOGLE_CREDENTIALS_JSON` — full contents of a Google service-account JSON key, written
  to `credentials.json` at runtime.
- `GOOGLE_CALENDAR_ID` — target Google Calendar ID, exposed as the `GOOGLE_CALENDAR_ID`
  env var.

Never commit `credentials.json` or real secret values to the repo.

## Conventions

- The script and workflow comments are written in Chinese (Traditional); preserve this
  style for consistency unless asked to translate.
- Dates/times are handled in `Asia/Taipei` — keep this timezone when adding new
  date-related logic.
- This is a minimal script-based project: avoid introducing frameworks, package managers,
  or build tooling unless explicitly requested.

## Testing

There is no test suite. To validate changes to `beclass_to_calendar.py.txt`/`.py`, run it
locally with a valid `credentials.json` and `GOOGLE_CALENDAR_ID` env var set, or review
logic changes manually (network access to BeClass and Google Calendar API is required for
a full run).
