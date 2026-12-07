# CLAUDE.md

## Pre-PR checks for viam-docs

Run these checks from the worktree directory before committing or pushing. Steps 1 through 5 must pass.

### 1. Format with prettier

```bash
npx prettier@3.2.5 --write docs/[section]/**/*.md
```

Prettier auto-formats markdown. Run with `--write` to fix in place, or `--check` to see what would change without modifying files. Pin the version to match CI's `.github/workflows/prettier-lint.yml` (currently `3.2.5`)—a bare `npx prettier` can resolve to a newer local version that formats blank lines before nested lists differently, producing a diff that looks clean locally but fails the required `prettier` check in CI.

### 2. Lint markdown structure

```bash
npx markdownlint-cli --config .markdownlint.yaml docs/[section]/**/*.md
```

Catches structural issues: fenced code blocks without language tags, inconsistent list markers, heading levels, etc. Fix errors manually.

### 3. Check prose style with vale

```bash
vale sync
vale docs/[section]/
```

`vale sync` downloads the latest style rules. `vale` then checks for style violations: em dashes, obscure abbreviations, parenthetical plurals, title case in headings, and other Viam style rules. Fix errors manually.

CI's `vale` job (`.github/workflows/vale-lint.yml`) runs across the whole repo, not just `docs/`. There's no path filter on the workflow trigger, and `.vale.ini`'s `[*.{md}]` section scopes by file extension only, with no directory restriction. It only reports errors in files that changed in the PR (using reviewdog's `filter_mode: file`), but that includes any changed file anywhere, not only under `docs/`. If your PR touches CLAUDE.md, a script, or anything outside `docs/`, run `vale` on those files too; `vale docs/[section]/` alone won't catch it.

Also pin the vale binary version when running locally. CI's `vale-action` pins `version: 3.12.0`; a newer local install (for example, a bare `brew install vale`) can silently disagree with CI on individual rule behavior—this bit us once when `Viam.DashesSpaces` misfired on 3.12.0 for an em dash sitting directly against a closing backtick with no separating character, a pattern 3.16.0 didn't flag. Download the pinned release from `https://github.com/errata-ai/vale/releases/download/v3.12.0/` if in doubt, rather than trusting whatever `vale` resolves to on `PATH`.

### 4. Check capabilities and Diataxis frontmatter

```bash
python3 scripts/frontmatter_rules.py
```

Fails if a published page is missing `capabilities:` or `diataxis:`, or uses a value outside `data/capabilities.yaml` / `data/diataxis.yaml`. This is a required CI check. See "Docs health frontmatter" below.

### 5. Build the full site

```bash
make build-prod
```

This runs a production Hugo build. It catches broken shortcodes, missing pages referenced by links, invalid frontmatter, and template errors. Warnings about old page dates are expected and can be ignored. The build must complete without errors.

### 6. Spot-check in the browser (optional but recommended)

Kill any running Hugo servers, clear the `public/` directory, and start a fresh dev server:

```bash
pkill -f "hugo server"
rm -rf public/
hugo server --port 1313 --disableFastRender
```

Open the changed pages in a browser and verify they render correctly.

### Order matters

Run prettier first because it can change line breaks that affect markdownlint results. Run vale after markdownlint because some markdownlint fixes (like adding language tags to code blocks) can resolve vale false positives. Run `make build-prod` last because it is the slowest and catches the broadest class of errors.

## Docs health frontmatter

The docs health dashboard (`viamrobotics/docs-health`, a private repo) rebuilds daily from this repo's `main`. It reads every page's `capabilities:` and `diataxis:` frontmatter and fails the whole run, leaving the dashboard stale, when a published page is missing either field. `scripts/frontmatter_rules.py` (the required `Check docs/ capability and Diataxis frontmatter` CI job) enforces the same rules on every PR, so a PR that passes it can't break that run.

- **Every new published page needs both fields.** `capabilities:` is a list of tags from `data/capabilities.yaml`. `diataxis:` is exactly one mode from `data/diataxis.yaml`. Section `_index.md` hubs that render content use `diataxis: overview`.
- **Exemptions are defined in one place.** `draft: true` pages skip both fields. Glossary terms (tagged `glossary`) and redirect stubs (`manualLink`, `manualLinkRelref`, `canonical`, `empty_node`) skip `diataxis:` only. Removing a stub key from a page makes it a real page that needs a `diataxis:` mode, which is how this broke once before.
- **docs-health imports `frontmatter_rules.py`** from its checkout of this repo to decide which pages it scores. Don't rename the module or change the signatures of `load_front_matter`, `exclusion_reason`, or `validate` without a matching docs-health change.
- **New capability tags and Diataxis modes are allowed, but need a docs-health PR.** docs-health keeps its own copy of both taxonomies: `capability-teams.yaml` maps every capability to an owning team, and `signals.py`'s `DIATAXIS_MODES` lists the modes. Its build refuses to run when `capability-teams.yaml` and `data/capabilities.yaml` disagree. That check fails in both directions, so neither PR can safely land alone: when you add, rename, or remove an entry in either YAML file, open a PR on `viamrobotics/docs-health` that updates the matching entry, link the two PRs to each other, and say in the docs PR description that they must merge together. Merge them back to back on the same day, not straddling the daily 08:00 UTC run. If you can't access docs-health, say so in the PR description so a maintainer can make the change. Don't add a new tag to avoid choosing among the existing ones; prefer the closest existing tag.

## Generated SDK reference docs

`static/include/**/apis/generated/*.md` (and the paired `*-table.md` summary tables) are generated by `.github/workflows/update_sdk_methods.py` from `.github/workflows/sdk_protos_map.csv`. Do not hand-edit generated files—edit the CSV and/or the proto override file, then regenerate.

- **Not covered by the standard pre-PR checks above.** `prettier-lint.yml` only checks `docs/**/*.md`, and `markdown-lint.yml` explicitly excludes `static/`. Running `prettier --write` on generated files introduces unrelated reformatting noise (quote style, indentation) that CI never enforced. `make build-prod` still applies and is the right check for changes here.
- **Script dependencies aren't in `requirements.txt`.** That file is for the `docs.yml` index-sync jobs. `update_sdk_methods.py` needs `beautifulsoup4` and `markdownify`—see the `pip install` line in `check-methods.yml` for the authoritative list. The TypeScript parser also needs `node` and `npm`: it installs the latest `@viamrobotics/sdk` release from npm into a temp directory and runs TypeDoc on it (set `TYPESCRIPT_TYPEDOC_JSON` to a prebuilt JSON model to skip that). Run it in a scratch venv; don't install into a shared environment.
- **Proto descriptions are hand-maintained, not scraped**, even though method signatures/params/examples come from each SDK's published docs (scraped live from the docs site for Python, Go, and Flutter; read from a TypeDoc JSON model of the latest npm release for TypeScript). One override file per proto, `static/include/<app|components|services|robot>/apis/overrides/protos/<resource>.<ProtoName>.md`, holding a one-sentence description used both verbatim on the detail page and (first-sentence-only) in the summary table. A missing override doesn't fail the build—it just leaves that method's description blank and prints a `WARNING: ... has no proto description override file` from the weekly coverage job (`check-methods.yml`, `continue-on-error: true`). No README covers this system; the rationale is in comments around `update_sdk_methods.py`'s `write_markdown()`.
- **Deprecated protos need a hand-written note.** `viamrobotics/api` marks deprecated RPCs with `option deprecated = true`, but the generator doesn't read protos, and the flag doesn't say what replaces the method. For each deprecated RPC with a row in `sdk_protos_map.csv`, add `static/include/<app|components|services|robot>/apis/overrides/protos/<resource>.<ProtoName>.deprecated.md` naming the replacement. The generator renders it as a "Deprecated" alert above the method's description, and uses its first sentence, after **Deprecated.**, as the summary-table description. Name the replacement from source (the owning server's deprecation comments or error messages), not inference, and don't claim a removal date or plan unless the owning team has said so publicly. To list deprecated RPCs:

  ```bash
  git clone --depth 1 https://github.com/viamrobotics/api /tmp/api
  grep -rn -B2 "^    option deprecated = true;" /tmp/api/proto | grep " rpc "
  ```

  The pattern relies on the api repo's indentation. `grep -rn "deprecated = true" /tmp/api/proto` is the broader fallback, and also lists deprecated messages and fields.
- **Regenerating one resource by hand can silently drop content.** Check the diff size after every manual run. Two known causes:
  - For any app resource (`data`, `dataset`, `billing`, and so on), include `app` in the resource list (for example, `python3 .github/workflows/update_sdk_methods.py python,go,flutter,typescript app,data`). The Go parser only scrapes app-client methods when `app` is requested (`parse_go.py`), so a data-only run drops every Go tab.
  - If an SDK docs site is unreachable, the script logs a `URLError`, writes the files without that SDK's tabs, and still exits 0. Discard the output and rerun.
- **Not every scraped SDK method needs a row.** Deprecated/orphaned services aren't necessarily excluded—`slam` is orphaned from navigation but still fully generated. `navigation` (restored as a deprecated orphan page in #5191) is the current exception: it has zero rows in `sdk_protos_map.csv` and isn't registered in the script's resource map, so its generated page is missing methods (for example, `GetStatus`) that the SDKs do implement—deliberately, to avoid actively maintaining a discontinued service's coverage. If another orphaned service shows up excluded like this, add it to this list rather than assuming a fresh investigation is needed.

## MCP server tool table

`static/include/app/mcpserver/generated/mcp-tools-table.md`, included into `docs/reference/mcp/_index.md` through `{{< readfile >}}`, lists the Viam MCP server's tools by name and category (Read-only, Read-only (external), Read (billable), Live machine (read-only), Write, Write (destructive), Live machine (destructive)), kept accurate against `viamrobotics/app`'s `mcpserver` package as tools are added, removed, or recategorized. Despite the `generated/` path, no generator is in use: edit the table by hand to match `mcpserver` when it changes.

- **Not covered by the standard pre-PR checks above.** `prettier-lint.yml` only checks `docs/**/*.md`, and `markdown-lint.yml` explicitly excludes `static/`. `make build-prod` still applies.
- **Table has two columns on purpose—name and category, no description.** Each tool's own description is written for the model calling it, not for a human skimming a table; it isn't included here.

## Machine config field index

`docs/reference/machine-config-fields.md` lists every top-level machine config key and every field of each config block. Its body is `static/include/reference/generated/machine-config-fields.md`, included with `readfile` and written by `scripts/generate_config_index.py` from two data files:

- **`data/config_fields.json`, the page body, and the JSON Schema are generated. Don't hand-edit them.** `scripts/generate_config_index.py --rdk <rdk clone> --app <viam-app clone>` merges RDK's JSON-tagged config structs with the app's save-time zod schema (exported by `scripts/config_index/app_schema.mjs`), then renders the page body. Neither source is complete alone. The app clone needs `pnpm install --filter ui`. `viam-app` is private, so CI can't run the generator: the daily docs agent (`viamrobotics/docs-agent`, `playbook-config-index.md`) reruns it when either repo's config code changes and opens a PR.
- **`data/config_field_notes.yaml` is hand-written**: a one-line meaning, an optional link, and an optional `status` (`cloud`, `deprecated`, `legacy`) per field, a `shared:` entry for fields many blocks accept, and per-block titles. After editing it, run `python3 scripts/generate_config_index.py --render` (no clones needed). A field without a note renders as "Not yet described." rather than failing. `--check` lists fields with no note, notes that match no field, links to missing pages, and a page body that's out of date.
- **Links are plain URLs, checked by the generator, not Hugo.** A note's link is a `docs/` file path; `--render` and `--check` fail when the file doesn't exist. Anchors aren't checked. Moving a linked page doesn't fail `make build-prod`: the next `--check` catches it.
- **Keep each section short.** Docs search returns passages of at most 1,500 characters, so a field far down a long section is invisible to the in-app assistant. That's why shared fields get their own H3s and block sections only name them.
- **Not covered by prettier or markdownlint**, since the body lives under `static/`. `make build-prod` still applies.
- **The generator also writes `static/schemas/machine-config.schema.json`**, published at `/schemas/machine-config.schema.json`: the app's JSON Schema with RDK-only keys and `access_policy` added, and each note's meaning and link as a `description`. `--render` refreshes the descriptions, so a notes edit updates both files. It describes what the app accepts on save, which is stricter than `viam-server` in places: RDK's own sample configs fail it only by leaving out a local module's `type` and by uppercase log levels. `llms.txt` links it from the section flagged `config_schema_link: true` in `data/llms_pages.yaml`.

## Markdown mirror

Every published page also serves a Markdown version (append `.md` to the URL, minus any trailing slash). Templates: `layouts/_default/single.md`, `list.markdown.md`, and per-shortcode `.md` variants alongside their `.html` counterparts (`tab.md`, `alert.md`, `table.md`, `tablestep.md`, etc.).

- **Path convention**: `ugly = true` on `[outputFormats.MARKDOWN]` gives `page`-kind URLs a flat `.md` file. `section`/`home` can't go ugly in Hugo, so their real file is nested (`index.md`); `layouts/docs/index.redir` adds a Netlify rewrite so the flat form works for those too. `/tags/*` (taxonomy/term) are explicitly excluded—see `config.toml`.
- **`render-inner-md.html`**, used by percent-delimited shortcodes (`tab`, `alert`, `expand`, `manualcard`, `tablestep`) whose `.Inner` Hugo pre-renders to HTML regardless of output format, converts only code blocks (to real fences) and links (to `[text](url)`) to Markdown syntax, strips decorative noise (`aria-hidden` elements, bare `<svg>`), and leaves everything else—headings, lists, bold, divs—as literal HTML. Deliberate: regex can't safely reconstruct arbitrary HTML nesting into Markdown, and raw HTML is valid inside a Markdown document. Shortcodes with no `.md` variant (`gif`, `relatedcard`, `sectionlist`/`sectionlist-custom`/`sectionlist-custom-item`, `workshop-nav`, `youtube`, `video` are the highest-volume remaining) render as raw HTML wherever used.
- **`render-page-markdown.html`** is the shared partial behind `single.md`/`list.markdown.md`'s per-page rendering (both are now a one-line call to it). `llms-full.txt` reuses the same partial for its inlined pages, so there's exactly one implementation of "how a page becomes Markdown."
- **Relative links** in Markdown body content are rewritten to absolute permalinks by `layouts/partials/resolve-markdown-links.html` (wired into `single.md`/`list.markdown.md` only—the shared HTML `render-link.html` hook is untouched). The flat `.md` URL sits one directory level shallower than the nested HTML URL it mirrors, so an unresolved relative link like `../sibling/` lands one level too high.
- **`htmltest`** (`.htmltest.yml`, `.htmltest-local.yml`) sets `CheckLinks: false` because the section/home alternate-Markdown `<link>` tag only resolves through the Netlify redirect above, which the tool can't see.
- **The collision rule**: against an *unqualified* `list.md`/`single.md`, a qualified sibling (`list.<format>.md`) silently shadows it site-wide if and only if `<format>`'s name sorts alphabetically *before* `md`--Hugo's template lookup picks the lexically-first candidate, not the more specific one, and there's no build error either way (confirmed empirically: a throwaway format named `mc` shadowed every section/home mirror against a bare `list.md`; one named `me` didn't). But once the *correctly*-qualified template exists--`list.markdown.md`, whose format segment matches the MARKDOWN output format's own name exactly--it's immune to shadowing by any other qualified format's template, regardless of that format's name or where it sorts: a template qualified with its own format's exact name always outranks one qualified with a different format's name, no lexical tie-break involved (confirmed: neither `acat` nor `ma`, both sorting before `markdown`, shadow `list.markdown.md`). Sort order only matters in the narrower unqualified-vs-qualified case above. `single.md` is left unqualified on purpose, even though it's the same class of template: nothing currently forces it to change, and a naive rename isn't free--`layouts/docs/glossary.html`'s type-specific override, `glossary.md`, is *also* unqualified, and a bare `single.md` → `single.<format>.md` rename would outrank it, silently collapsing `/reference/glossary/`'s Markdown mirror from the full set of terms to a handful of lines. If `single.md` ever needs qualifying, rename `glossary.md` to match in the same change.
- `/tutorials/` and `/tutorials/all/` mirror to near-empty stubs on purpose—real content is Go-template-generated or (for `/all/`) entirely client-side/Typesense-driven in production. `/tutorials/catalog.md` (see "Agent discoverability files" below) is the machine-readable listing instead of building dedicated `.md` templates for these two.
- **Content negotiation** (`netlify/edge-functions/markdown-negotiation.ts`) serves this same mirror at the canonical (non-`.md`) URL when a client's `Accept` header explicitly prefers it—only a literal `text/markdown` token counts (not `text/*` or `*/*`), and an equal-weight tie against `text/html` goes to markdown. `Vary: Accept` is set on every response past the exclusion checks, not just the negotiated branch, or Netlify's URL-keyed edge cache can serve the wrong cached variant to the next request. Falls back to normal HTML if the rewrite target isn't `ok` (a `/tags/*` miss, a frontmatter `outputs` override, any future mirror gap), rather than exposing a 404.

## Agent discoverability files

`/sitetree.json`, `/llms.txt`, `/llms-full.txt` are Hugo Pipes assets (`resources.Get | ExecuteAsTemplate`, same mechanism Docsy uses for its own `offline-search-index.json`) rather than output formats--Pipes assets don't touch Hugo's `list.<format>` template lookup at all, avoiding a naming-collision class entirely, and let `llms-full.txt` keep its real `.txt` name with clean shortcode rendering, no `mediaType`/Netlify-redirect trick needed. `/tutorials/catalog.md` is the one exception, still an output format (`TUTORIALCATALOG`)--its URL is already `.md`, and it directly reuses `list.typesense.json`'s filter, scoped through `docs/tutorials/_index.md`'s own `outputs:` override.

- **`/sitetree.json`** (`assets/sitetree.json`, triggered from `layouts/partials/agent-discoverability-files.html`, included in `head.html`): recurses `(union $s.Pages $s.Sections).ByWeight` filtered on `toc_hide`, mirroring `layouts/partials/sidebar-tree.html`--this repo's own override, not the vendored `themes/docsy/` copy. A node's `path` is present only when it has real content; a pure-signpost section (Hugo's `manualLink`) omits `path` and carries `redirect` instead, so no URL appears twice and a consumer can't accidentally fetch an empty stub. Excludes tutorials (21 of 48 point off-site, no single-parent home) and the sidebar's truncation/`hide_children`/active-path logic (no analog in a static tree). **Known limitation**: the redirect check only covers `manualLink`/`manualLinkRelref`--pages that are stubs through `.Params.canonical` (5 SDK reference landing pages) or `empty_node` (6 sections), plus the site root, still carry `path` as if they were real content. Documented here rather than fixed: resolving every redirect mechanism would mean growing the recursion into a general redirect-chain resolver (like `resolve-chain.html`), which changes what this file *is*--a plain reflection of Hugo's page graph--not a bug in what it currently claims to do.
- **`/llms.txt`** (`assets/llms.txt`, from `data/llms_pages.yaml`--see that file's header for the curation heuristic): the **sole** discovery path for `llms-full.txt`, deliberately not also `<head>`-linked, since a bare link can't carry the context that "-full" doesn't mean "the whole site." Each curated `path` is taken literally: the template links to exactly that page's own title/permalink/description, with no redirect-following or canonical substitution. If a curated path happens to be a thin redirect stub (the "5 SDK reference landing pages" from the Markdown mirror section use `.Params.canonical` for exactly this), `llms.txt` will show that stub as-is--this is a `data/llms_pages.yaml` curation problem to notice and fix at the source (point the entry at the real destination page), not something this template tries to detect or correct.
- **`/llms-full.txt`** (`assets/llms-full.txt`, reuses `render-page-markdown.html` per curated page): not `<head>`-linked either, same reason.

### The shortcode gotcha

A Pipes resource's shortcode resolution (clean `.md` variant versus raw `.html` one) follows whichever output format is *actually rendering* the template that calls `ExecuteAsTemplate`--not the resource's name, not the `ExecuteAsTemplate` target-path string, not the page data passed in. `head.html` only ever renders as HTML, so triggering `llms-full.txt` there leaked raw `<div>`/`<svg>`/entities; nesting the trigger inside `llms.txt`'s own template didn't help either, since that's still reached through the same HTML-rooted chain. Fix: trigger it from `layouts/_default/list.markdown.md`, which genuinely renders as `MARKDOWN`. Any future Pipes asset calling `.RenderShortcodes` needs its trigger in a template that *is* the target format, not one that merely references one.

### Two more Pipes gotchas

- A Pipes resource only publishes if something dereferences a property on it (`.Permalink`, etc.)--just executing the template isn't enough. `llms-full.txt` is deliberately unlinked, so its trigger in `layouts/_default/list.markdown.md` has a no-op-looking `{{- $_ := $llmsFullTXT.RelPermalink -}}` purely to force publishing.
- Pass `site.Home` as `ExecuteAsTemplate`'s context, not ambient `.`, when triggering from something rendered on every page (like `head.html`)--the resource only actually executes once, on whichever page hits it first, so ambient `.` picks a random page as root instead of home.
- A Pipes resource executes once per running process, then caches. Under `hugo server`, editing `data/llms_pages.yaml` (or any data these templates read) while the server is up triggers a rebuild log line but keeps serving the stale content--confirmed by direct test. Only a full server restart picks up the change; don't trust a live `hugo server` session to reflect a data-only edit to these files.

### Maintainability

`agent-discoverability-files.html` and `list.markdown.md`'s trigger both carry loud comments: removing either silently stops the corresponding file or files from generating, no build error. An automatic CI assertion (`test -f public/llms.txt && ...`) would catch this--deliberately not built here, flagged as a fast-follow.

`/tutorials/catalog.md` (`list.tutorialcatalog.md`, scoped through `docs/tutorials/_index.md`'s `outputs:`) depends entirely on that section existing; if `/tutorials/` is ever removed, this stops generating silently and `llms.txt`'s link to it 404s--remove that link in the same change.

None of this lives under `docs/`, so `prettier-lint.yml`/`markdown-lint.yml` don't apply. `make build-prod` plus a full-site regression sweep (grep every section's/home's Markdown mirror for content that shouldn't be there) is the check--exactly what would have caught this system's one shipped bug, a `list.<format>` collision that replaced every section's real mirror content.

## Glossary content structure

`docs/reference/glossary/` is a Hugo leaf bundle (it has `index.md`, not `_index.md`)—the only one in the content tree. The other `.md` files in that directory (`api.md`, `frame-system.md`, etc.) are page resources of that single bundle, not standalone site pages: they have no permalink of their own and never render their own HTML. `layouts/docs/glossary.html` and `layouts/partials/glossary-terms.html` read them with `.Resources.ByType "page"` and inline each one into the single `/reference/glossary/` page.

Practical implications: individual term files' `description:`/other page-level frontmatter has no rendering consumer—don't backfill it expecting an SEO/meta effect. Any tooling that walks `docs/**/*.md` expecting one page per file (sitemaps, link checkers, the Tier 2 Markdown-mirror script) needs to special-case or skip these files rather than treat them as independent pages. The term's content and `short_description` (used by the `glossary_tooltip` shortcode) are the fields that actually matter.

## Testing Netlify Edge Functions locally

`netlify dev` has two non-obvious local-only gaps:

- **Edge functions silently don't fire when run from inside a git worktree** (for example, `.claude/worktrees/<name>/`)—the CLI's bundler resolves to the outer checkout instead, with no error. Confirmed by inspecting the generated `.netlify/edge-functions-serve/dev.js`: its `import()` calls pointed at the outer checkout's file paths regardless of which worktree was actually running `netlify dev`. Test edge functions from the main checkout, not a worktree.
- **The Markdown mirror's section/home `_redirects` rewrites** (from `layouts/docs/index.redir`) 404 locally but work in production—plain 301 redirects are unaffected, only these 200-status rewrites. If a local `.md` URL 404s unexpectedly, check production before assuming a real bug.

Use plain `netlify dev` (no `--dir`, no `[dev].framework` override)—either forces a static-server mode that skips edge functions entirely, with no warning. Choose "Hugo" if it prompts for a dev command.
