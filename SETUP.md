# Setup materials

Fill these in conversation. Mitchell may say **pass** — leave `status: pending` and circle back.

| # | Material | Status | Where it lands |
| --- | --- | --- | --- |
| 1 | Google targeting pick-list (affinity / in-market / detailed demo / life events you actually use) | filled | `catalogs/google/targeting-catalog.json` |
| 2 | Meta targeting pick-list (interests / behaviors / demographics you actually use) | filled | `catalogs/meta/targeting-catalog.json` |
| 3 | Google Doc template (link or a copy we can inspect) | mapped | `template/section-map.json` |
| 4 | CPC / CVR benchmark sheet (or "research per brief") | filled | `benchmarks/cpc-cvr.json` |
| 5 | Sample client packet (Simply Solar CX + Campaign Brief) | filled | `intake/_sample.json` / `intake/simply-solar.json` |
| 6 | Slack channel for this team (`C0BNAKHB29W`) | filled | `openclaw.json` bindings |
| 7 | Google Docs OAuth + confirmation-gated fill | filled (auth) | `gog` + `scripts/fill_campaign_brief_doc.py` |
| 8 | Keyword Planner (Ads API / MCP) | optional | Planner host CID `3077854578`; login MCC `5671434588`. Ask for the *client* CID only on the initial brief request. Planner/research writes OK; never write live delivery. |

Already seeded from official docs (do not re-ask unless you want a subset):

- Google demographic enums, devices, match types, structured-snippet headers
- Meta age/gender/special-ad-category/placement controls, CTA enum
- Character limits for Google RSA + assets and Meta primary (120–300 chars, complete energetic sentences)/headline/description
- Client facts: `~/.openclaw/workspaces/clients/<client-slug>/CLIENT_MEMORY.md` and `briefs/<flight-slug>/BRIEF_MEMORY.md`. Flight artifacts stay in this workspace under `clients/<client-slug>/briefs/<flight-slug>/`.

## Google Docs OAuth (B-Team live Doc fill)

Reuse GCP project **`ad-ops-maintenance-agents`** (same as ads-janitor). Ads-janitor uses **ADC + Google Ads dev token**; B-Team uses a **Desktop OAuth client + gog** for Docs/Drive. Different auth path, same project is fine.

### 1. Confirm APIs (GCP Console)

In [Google Cloud Console](https://console.cloud.google.com/) → project **`ad-ops-maintenance-agents`** → **APIs & Services → Enabled APIs**:

- Google Docs API — **Enabled**
- Google Drive API — **Enabled**

If either is missing: **Enable APIs and Services** → search → Enable.

### 2. OAuth consent screen

**APIs & Services → OAuth consent screen**

- User type: **Internal** (if `@adaptingsocial.com` is Google Workspace) — no Google verification needed for org users.
- App name: e.g. `OpenClaw B-Team`
- Support email: your email
- Scopes: you can add now or let gog request them on first login. Minimum for brief fill:
  - `.../auth/documents`
  - `.../auth/drive` (full Drive scope — gog `docs` service requests both)

Save.

### 3. Create Desktop OAuth client

**APIs & Services → Credentials → Create credentials → OAuth client ID**

- Application type: **Desktop app**
- Name: `openclaw-b-team-docs`
- **Download JSON** (e.g. `client_secret_….json`)

Store outside git:

```bash
mkdir -p ~/.openclaw/credentials
mv ~/Downloads/client_secret_*.json ~/.openclaw/credentials/b-team-oauth-client.json
chmod 600 ~/.openclaw/credentials/b-team-oauth-client.json
```

### 4. Register client with gog

```bash
gog auth credentials ~/.openclaw/credentials/b-team-oauth-client.json
```

### 5. Authorize your Google account

Use the account that can **edit** Campaign Brief Docs (likely `mitchell@adaptingsocial.com`):

```bash
gog auth add mitchell@adaptingsocial.com --services docs,drive
```

Browser opens → pick that account → Allow. gog stores a refresh token in the macOS keyring.

Optional default account for scripts:

```bash
echo 'GOG_ACCOUNT=mitchell@adaptingsocial.com' >> ~/.openclaw/.env
```

### 6. Verify read access

```bash
chmod +x scripts/verify_gog_docs_auth.sh
./scripts/verify_gog_docs_auth.sh
```

Or manually:

```bash
gog auth list
gog docs cat 1IxPmVt1OoRmy2Q3s4Ma1qlwVMYoRrUWLJ10OD-glswQ   # template
gog docs cat 1aMeiGVkyfcqXmBkw1R-wiwYRGVY1HgqD0Wsnt4hgKkI  # Simply Solar brief
```

If Simply Solar fails with 403/404, the signed-in account needs **edit** access to that Doc in Drive.

### 7. Fill the live Campaign Brief (confirmation required)

The live Doc is **multi-tab tables**. Cell map: `template/doc-fill-map.json`. Fill creates one child tab under **Ad Copy** using `{Platform abbr} | {Campaign type} | {Audience} | {Topic}` (shortest unique; e.g. `TAds | Video | Families`, `GAds | Search | Solar`). Reuse a tab that already exists. The Fixed Ad Copy table is a guideline only — not a live tab. No Math block on Budget Breakdown.

**Unused elements are deleted, not labelled.** The template tabs `MAds - Ad Group` / `GAds - Ad Group` go away once per-unit child tabs exist, `Fixed Ad Copy` is removed (it is a guideline table, not a live tab), any `In-Platform | …` section for a platform that is not on the flight is removed with its table, and anything sitting below the Budget Breakdown table (old Math blocks) is cleared. Deletions run before the writes, and targeting tables are re-resolved afterwards so the shifted indices stay correct. `--keep-unused` leaves everything in place.

**Child copy tabs are styled like the live corrected GAds tables.** Geometry lives in `template/doc-fill-map.json` → `copy_units.table_geometry`. Landing Page is 611.25pt; Search copy columns 195.75 / 415.5; DGen copy 191.25 / 214.5 / 205.5; Search keyword tables 237.75 / 237. MAds stays 611.2 with copy 334.5 / 136.5 / 140.2. Header rows are black with bold white text. Widths are re-applied on each run only where they drift.

Cells that mix a title with a bullet list (sitelinks, structured snippets) are cleared of styling before the write — replacement text otherwise inherits the bold and bullet formatting already in the cell, which is what turned the sitelink titles into bold bullets.

Quota: writes are spaced 1.2s apart (Docs allows ~60/min/user). Short retries first, then a 3-minute pause and retry (unlimited by default). If you stop it, the printed resume command includes the slug, e.g. `python3 scripts/fill_campaign_brief_doc.py simply-solar --confirm --from 85`.

**Structure gate.** Before it touches the Doc, the script re-reads the live Doc and confirms the structure still matches what this build is about to write. Client Docs do not all carry the same tabs or platform tables, and people edit them between runs.

- Targeting tables are matched by their `In-Platform | …` heading and row labels, so a Doc with only shared/Google/Meta gets written correctly instead of by template index.
- Table header rows are compared against `expected_headers` in `template/doc-fill-map.json`.
- Ops with no home in the Doc are marked `SKIP`, including deletions for tabs and sections that are already gone. **Real content with nowhere to go blocks the run.**
- Any mismatch → nothing is written, exit code 3, and each difference is listed. Re-run with `--accept-doc-layout` once you have reviewed them.
- If the Doc cannot be re-read, the write is refused rather than attempted blind. `--no-preflight` writes against the static map without checking.

Dry-run (default — prints the write plan, does not mutate):

```bash
python3 scripts/fill_campaign_brief_doc.py simply-solar
```

Write **only after Mitchell confirms**:

```bash
python3 scripts/fill_campaign_brief_doc.py simply-solar --confirm
```

Never filled:

- Launch Checklist tab
- Ad Previews tab
- The blank template Doc unless `--allow-template`

Doc id defaults to `intake/<slug>.json` → `campaign_brief_url`.

### Shortcut: gog guided setup

If APIs are enabled but you have not created the OAuth client yet:

```bash
gog auth setup mitchell@adaptingsocial.com \
  --gcloud-project=ad-ops-maintenance-agents \
  --services=docs,drive \
  --open-console \
  --login
```

Follow prompts to create/download the Desktop client, then authorize.

### Troubleshooting

| Symptom | Fix |
| --- | --- |
| `ensure keyring dir: operation not permitted` | Run auth commands in Terminal.app (not a restricted sandbox). |
| `access_denied` on consent screen | OAuth app is External + Testing — add your email as a test user, or switch to Internal. |
| `403` on client Doc | Share the Doc with the authorized Google account (Editor). |
| Wrong Google account authorized | `gog auth remove old@email.com` then `gog auth add` again. |
