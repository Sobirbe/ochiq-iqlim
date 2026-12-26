# Source-monitor workflow — proposed, for the owner to add

Status: **prepared, not active.** Nothing under `.github/workflows/`
was created or changed for this proposal, because the Muse GitHub
App has no Workflows permission and cannot create or update workflow
files (same reason as `pages.yml`; see `docs/REPO_SETUP.md`). The
complete workflow text is ready in
`docs/workflows/source-monitor.yml.proposed`. It starts running only
after Sobir adds it as `.github/workflows/source-monitor.yml` on
`main`, using the steps below. Until then there is no scheduled
source monitoring — only manual runs of `scripts/check_sources.py`.

## One-tap decision

Suggested wording for presenting this to Sobir:

> **Add weekly source monitoring to EcoAtlas?** It checks source URLs
> and data checksums every Monday, uploads a report, and opens one
> issue if something breaks. It cannot change any data
> (`contents: read`). Adding it needs you to paste one file on
> GitHub (2 minutes, steps ready).
>
> - **Yes — I'll paste it** (follow the steps below, then run it once
>   manually from the Actions tab)
> - **Not now** (leave the proposal in `docs/`; checks stay manual)

## Exact paste instructions (Sobir, ~2 minutes)

1. Open the repository on GitHub:
   <https://github.com/Sobirbe/ochiq-ecoatlas>
2. Click **Add file → Create new file**.
3. In the filename box type exactly:

   ```text
   .github/workflows/source-monitor.yml
   ```

   Typing the slashes creates the folders. The name must end in
   `.yml` and sit in `.github/workflows/` — anywhere else, or with
   the `.proposed` suffix kept, GitHub will not run it.
4. Open `docs/workflows/source-monitor.yml.proposed` (in the repo
   under `docs/workflows/`, or in the local
   `~/workspace/ochiq-ecoatlas/` folder), select **all** of it, copy,
   and paste it into the new-file editor. Paste the whole file,
   including the comment header — the comments are the in-file
   documentation. Change nothing while pasting; in particular do not
   rename `name: Source monitor` unless you also update this doc.
5. Commit directly to `main`, e.g. message:
   `Add weekly source-monitor workflow`.
6. Verify it landed: open the **Actions** tab. **Source monitor**
   should now be listed alongside the Pages deploy workflow. If it
   is not listed, the file is in the wrong place or misnamed — check
   step 3 before anything else.
7. First run, manual: **Actions → Source monitor → Run workflow**,
   leave mode on `online`, click **Run workflow**. A green run with
   a `source-monitor-report-<run id>` artifact at the bottom of the
   run page means it works. Optionally run once more with mode
   `offline` to see the validation-only path.
8. After that, no action is needed week to week. The schedule takes
   over (see below). To pause it later: **Actions → Source monitor →
   … → Disable workflow**. To remove it entirely, delete
   `.github/workflows/source-monitor.yml` on `main`; the proposal in
   `docs/` can stay as the record.

Note: scheduled workflows run only from the default branch (`main`),
GitHub may delay scheduled runs under load, and GitHub disables
scheduled workflows in public repositories after 60 days without
repository activity. Any commit or manual run re-enables the clock.

## What it does

- **When:** every Monday 03:17 UTC (08:17 Tashkent), plus manual
  runs any time via **Actions → Source monitor → Run workflow**
  (`workflow_dispatch`, with an `online`/`offline` mode choice;
  scheduled runs are always `online`). One run at a time
  (`concurrency: source-monitor`, never cancelled mid-run),
  20-minute timeout.
- **Offline validation first:** runs
  `python3 scripts/check_sources.py --offline` — manifest schema,
  manifest↔registry consistency (ids, source, licence, period,
  coverage, URLs), and recomputation of every series-file sha256
  against both `data/source_manifest.json` and `data/manifest.json`.
  This is the revision/anomaly detection for the held copies: a
  checksum mismatch means an unrecorded revision or corruption, and
  is reported as such — never silently "fixed" by regenerating
  manifests.
- **Online availability second** (online mode): HEAD on each of the
  25 unique source URLs (56 of 75 indicators have URLs), falling
  back to a ranged GET of the first byte only when HEAD is refused
  (403/405/501). Response bodies are never stored; status, redirects,
  ETag, Last-Modified and Content-Length are reported. Per-URL
  timeout 15 s.
- **Report artifact:** every run, pass or fail, uploads
  `source-monitor-report-<run id>` containing `summary.md`,
  `offline.txt`/`offline.json`, and (online mode)
  `online.txt`/`online.json`, kept for 90 days. The summary also
  appears on the run page itself.
- **Issue on failure only:** if either check fails, the workflow
  opens one issue titled `[source-monitor] Source check failing`, or
  comments on that issue if it is already open — so repeated weekly
  failures stack as comments on one issue, not as new issues. The
  run itself is then marked failed (red) so the Actions tab agrees
  with the issue.
- **No dependencies installed:** `check_sources.py` is
  standard-library only, so the workflow just uses the runner's
  `python3`. `requirements.txt` (numpy/rasterio/…) is not touched.

Weekly is more often than the "roughly quarterly" online cadence
suggested in `docs/DATA_MAINTENANCE.md` for a human-run check. That
is deliberate and cheap here — 25 HEAD/ranged-GET probes, no data
downloads — and it bounds how long a vanished source URL can go
unnoticed to about a week. If that ever feels noisy (e.g. a flaky
host failing intermittently), the fix is editing the one `cron:`
line, not disabling the checks.

## Permissions

Declared at the top of the workflow and nothing more:

```yaml
permissions:
  contents: read
  issues: write
```

- `contents: read` — check out the repo. The workflow **cannot push,
  commit, or overwrite production data**, even if a step were buggy
  or a future edit tried. There is no Pages or `id-token` permission;
  this workflow cannot deploy anything.
- `issues: write` — open/comment on the one tracking issue, via the
  preinstalled `gh` CLI using the run's own `github.token`. No
  personal access token, no secrets to create or rotate.
- No other repository settings need changing: Actions must be
  enabled (it already is, for the Pages deploy), and issues must be
  enabled for the failure issue to appear. If issues are disabled,
  the checks and artifact still run; only the issue step fails.

## What it never does — last known good and quarantine

- **Never overwrites production data.** The checker writes nothing
  and downloads no data; the only files created are the report files
  in the runner's workspace, uploaded as an artifact and discarded
  with the runner. Nothing is committed back.
- **Last known good preserved.** Whatever the result — source gone,
  checksum anomaly, licence change upstream — the published series
  stay exactly as they are, `update_status: "last known good
  retained"`, with staleness badged by period as today. A red run is
  a prompt for human review, never an auto-merge or auto-refresh
  trigger.
- **Quarantine rule unchanged.** If a failure (or a noticed new
  vintage) leads to a refresh, the candidate is downloaded by a
  person into a quarantine directory outside the staged tree
  (`work/quarantine/<id>/`), validated against the per-indicator
  rules in the source manifest, diffed against the last known good,
  and adopted only after human approval — then both manifests are
  regenerated and `last_checked` may be set to the real check date.
  Full procedure: `docs/DATA_MAINTENANCE.md`, "Conditional download
  and quarantine". The workflow itself never downloads candidates
  into quarantine either; it only reports.

## How failure appears, and how to read it

Three places, in the order Sobir would notice them:

1. **A GitHub issue** — `[source-monitor] Source check failing`,
   opened once and commented on by each later failing run. It
   contains the run link, commit, exit codes, and the full offline
   and online reports (truncated at 20,000 characters each; the
   artifact has the untruncated JSON). GitHub's normal issue
   notifications apply.
2. **A red run** in **Actions → Source monitor**, with the summary
   on the run page and the report artifact downloadable at the
   bottom.
3. **Nothing at all on the live site.** The site keeps serving the
   last known good data; a monitoring failure never takes EcoAtlas
   down or changes a published value.

Exit codes (from `scripts/check_sources.py`) say what kind of
failure it is:

| Code | Meaning | Response |
|---:|---|---|
| 0 | Pass. Warnings allowed and expected: 403/429 (bot/rate limiting, not proof a source is gone), 19 indicators with no source URL, 13 with publisher `unknown`, redirects to a new canonical URL. No issue is opened. | None. Warnings are in the artifact if wanted. |
| 1 | Local validation failure: schema error, manifest↔registry drift, or a series file whose sha256 no longer matches the manifest (unrecorded revision/corruption). | Investigate against `data/manifest.json` and version history. Do **not** just regenerate manifests to make it pass. Restore last known good bytes or record the revision properly. |
| 2 | Online availability failure: a source URL unreachable, 404/410 (gone), or 5xx. | Retain last known good; find the successor location manually, verify same dataset and licence, then update `source_urls` as a reviewed registry change. Retry is next week's run — no loop-retrying, and a 429 anywhere is a hard stop for that provider in that run. |

Close the tracking issue once the cause is reviewed and a later run
passes. The workflow does not auto-close it — closing is the human
"reviewed" signal. The next failure after closure opens a fresh
issue.

## Honest limits

- **No upstream revision baseline yet.** The manifest records no
  ETag / Last-Modified / Content-Length baseline (`last_checked` is
  null for all 75 entries; no source check has been recorded), so the
  online run reports current validators as a *proposed* baseline in
  the artifact. It can prove a URL vanished or stopped answering; it
  cannot yet prove a source's contents changed. Recording a reviewed
  baseline (and a real `last_checked` date) after the first good
  online run is the natural follow-up — a human edit, never done by
  the workflow.
- **19 of 75 indicators have no source URL** and cannot be
  availability-checked at all; 16 are manual-review series. The
  workflow covers what is checkable and says so in every report
  (warnings list them). Recording canonical URLs for the no-URL
  series in the registry remains the highest-value maintenance fix
  (`docs/DATA_MAINTENANCE.md`).
- **Availability ≠ comparability.** A URL answering 200 says nothing
  about whether a new vintage is methodologically comparable or
  licence-clear. That judgement stays human, per the quarantine
  procedure.
- The issue-opening path is exercised only by a real failure. Do not
  break data or a URL on `main` to test it; the first genuine
  failure is the test, and the artifact + red run exist even if the
  issue step itself ever failed.

## Files

- `docs/workflows/source-monitor.yml.proposed` — the complete
  workflow, ready to paste. Inert where it sits: GitHub only runs
  `.github/workflows/*.yml`, and the `.proposed` suffix keeps it
  from being mistaken for an active workflow. (Like all of `docs/`,
  it is staged to the public site by `pages.yml` — it contains no
  secrets, only the monitoring logic, which is fine to publish.)
- `docs/SOURCE_MONITOR_WORKFLOW.md` — this file.
- Companions: `scripts/check_sources.py`,
  `scripts/build_source_manifest.py`, `data/source_manifest.json`,
  `docs/DATA_MAINTENANCE.md`, `.github/workflows/pages.yml` (the
  existing deploy workflow; untouched by this proposal).
