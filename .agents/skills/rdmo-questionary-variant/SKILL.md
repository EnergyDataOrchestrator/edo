---
name: rdmo-questionary-variant
description: Generate a complete RDMO questionary variant (attributes/options/sections/catalog XML, doi_mapping.yaml, docs, variant registration, tests) from a publication-platform metadata schema. Use when adding a new publication platform or metadata schema under schema/source_models/pigeon/variants/ — e.g. "create a questionary for platform X", "map schema Y to an RDMO catalog", or when a drop-in DOI maps poorly because the catalog lacks questions.
---

# Generate an RDMO questionary variant from a platform metadata schema

Goal: turn a publication platform's metadata schema (the fields the platform
requires/accepts for a deposit, e.g. the Zenodo deposit-metadata field table)
into a fully wired, tested RDMO questionary variant — the same way the
**Zenodo Deposit Catalog** was built. Worked example for every step:
`schema/source_models/pigeon/variants/zenodo/`.

## Repository conventions (must follow)

- Variant folder: `schema/source_models/pigeon/variants/<key>/` with the
  standardised layout
  `schema/` (grounding schema), `xml/` (artifacts in hard dependency order:
  `attributes.xml` → `options.xml` → `sections.xml` → `catalog.xml`),
  `doi_mapping.yaml`, `rdmo_mapping.md`.
  The variant key must match the folder name (`rdmo_steward.variants` resolves
  `variant_dir = base/<key>`). Keys are lowercase, hyphenated for user-facing
  variants (`dublin-core`), plain for others (`zenodo`).
- All URIs live under `https://kit.edu/terms`. Internal codename "pigeon"
  stays in URIs/keys (`pigeon_<variant>…`) for instance stability, but
  **never** in user-facing labels/descriptions
  (`test_labels_do_not_use_the_internal_codename` guards this).
- Naming conventions inside `xml/`:
  - attribute URIs: `https://kit.edu/terms/domain/project/dataset/publication/<variant>/<field>`
    (nested fields: one deeper path segment per subfield; a repeatable record
    gets a container attribute, e.g. `…/zenodo/creator` with
    `creator/name`, `creator/affiliation`, `creator/orcid`).
  - section URI: `…/questions/sections/pigeon_<variant>_<record>`; page URIs:
    `…/questions/pages/pigeon_<variant>_page_<name>`; question URIs:
    `…/questions/pigeon_<variant>_<field>`; questionset URIs:
    `…/questions/pigeon_<variant>_<record>_set`.
  - optionset URI: `…/options/<variant>_<vocabulary>`; option URIs:
    `…/options/option/<variant>_<vocabulary>_<Value>` with
    `key`/`path` = `<variant>_<vocabulary>_<Value>` (yes, the variant prefix
    appears twice in zenodo keys — keep that pattern: e.g.
    `zenodo_zenodo_contributor_types_ContactPerson`).
- `<variant>` label (e.g. "Zenodo Deposit Catalog") and description are shown
  in the TUI; descriptions state what the catalog asks.

## Workflow

1. **Ground the schema.** Fetch the platform's documented field list (API
   docs, XSD, JSON schema). Curate it into `<variant>/schema/`:
   `README.md` (provenance: source URL, fetch date, what was included) and a
   field-table markdown (name, required/optional, type, allowed values).
   Keep the raw source (XSD/JSON) next to it. Verify field counts against the
   real source — repo docs have been wrong before (Zenodo's conference section
   has 7 fields, not 8 as a repo doc claimed).
2. **Copy the baseline, then extend.** `attributes.xml` and `options.xml`
   each carry **shared primitive subtrees** (publication, instrument,
   distribution, column, data formats, platforms) that must be replicated in
   every variant — copy an existing variant's `xml/` dir (zenodo is the
   richest) and replace the variant-specific subtree. Never edit one variant's
   shared primitives without the others.
3. **Model the domain (`xml/attributes.xml`).** One `<attribute>` per schema
   field, in parent-chain order (parent element first, children after).
   RDMO derives attribute URIs from `uri_prefix` + parent chain + key — the
   variant root's `<parent>` MUST be the existing
   `…/domain/project/dataset/publication` attribute so derived URIs match the
   references in `sections.xml`. Each element: `<uri_prefix>`,
   `<uri_path>` (full path), `<key>`, `<parent dc:uri="…"/>`.
4. **Options (`xml/options.xml`).** For every controlled vocabulary the
   schema defines, one `<optionset>` + one `<option>` per value (order from
   the source vocabulary). Follow the zenodo `<option>` element order:
   `uri_prefix, uri_path, key, path, order, title[@lang], help[@lang],
   text[@lang], additional_input`.
5. **Build the askable form (`xml/sections.xml`).**
   - Sections: reuse `pigeon_publication_settings` and `pigeon_instruments`,
     then the variant's own record section (all sections listed in
     `section_uris` drive the delete scope).
   - Pages: group questions sensibly (deposit type / description / creators /
     access & license / per-record-type pages / context / notes). The section
     element lists pages with `order` attributes; **also list the page
     definitions in that same document order** (the preview renders in
     document order, not by `order`).
   - Questions: required fields `is_optional=False` with "(required)" in the
     text and the requirement explained in the page `<help>`; optional fields
     `is_optional=True`. **Repeatable fields are collections**:
     - a repeatable flat value (keywords, references, subjects…) →
       `<question>` with `is_collection=True` (one entry per value — this is
       what makes DOI drop-in fill N values via `collection_index`;
       `orm_ops.py` only honors `collection_index` when the question is a
       collection),
     - a repeatable record (creators, contributors, dates, locations…) →
       `<questionset>` with `is_collection=True` and member questions
       `is_collection=True` (see `pigeon_zenodo_creator_set`).
   - Question element order (keep exactly):
     `uri_prefix, uri_path, attribute, is_collection, is_optional,
     text[@lang], verbose_name[@lang], verbose_name_plural[@lang],
     widget_type, value_type, maximum, minimum, step, unit, optionsets,
     conditions` — empty elements stay as empty tags (`<maximum/>`).
     Widget pairs in use: `select`+`option` (vocabulary), `text`+`text`,
     `text`+`textarea` (long text), `date`+`date`, `yesno`+`boolean`
     (unverified against the RDMO version in the zenodo work — note it).
   - Questionset element order: `uri_prefix, uri_path, key, attribute,
     is_collection, title[@lang], verbose_name[@lang],
     verbose_name_plural[@lang], conditions, questions`.
6. **Wire the catalog (`xml/catalog.xml`).** `<catalog>` with title (en + de)
   and `<sections>` listing the three sections in order. Catalog URI
   `…/questions/catalog/pigeon_<variant>`.
7. **DOI drop-in (`doi_mapping.yaml`).** The drop-in engine
   (`rdmo_steward.doi_plan.build_value_plan`) uses a **fixed intent set**:
   `creator, abstract, keyword, publication_year, publisher, language,
   resource_type, rights, landing_page, funder_name, funder_id,
   dataset_description, dataset_pid, license, dataset_repository`. Every
   intent gets either `attribute:` (path relative to
   `prefix: https://kit.edu/terms/domain/`, grounded in this variant's
   attributes.xml) or a `note:` explaining why it stays open — **no
   fabricated answers**. Add a header scope note: the catalog may *ask* every
   schema field, but only these intents fill automatically; unmapped intents
   surface in the feasibility report. Typical notes: publisher is often set
   by the platform itself; controlled-vocabulary mismatches (DataCite
   resourceTypeGeneral/rights vs platform vocab) stay open; name-format
   mismatches (engine joins "Given Family", platforms may expect "Family,
   Given") get a check-after-drop-in note.
8. **Document (`rdmo_mapping.md`).** Table of section → page → question →
   attribute (+ optionsets), plus deviations from the schema and known
   caveats.
9. **Register the variant.** In
   `components/socket-rdmo/rdmo-steward/src/rdmo_steward/variants.py`: add a
   `QuestionaryVariant(key=…, label=…, description=…, section_uris=(the two
   shared sections + the variant's record section), catalog_uris=(…))` and
   add it to `VARIANTS`/`all_variants()`. Update:
   - `schema/source_models/pigeon/variants/README.md` (variants table + the
     "Shared layers" paragraph),
   - `components/socket-rdmo/CHANGELOG.md` (Unreleased/Added),
   - `schema/source_models/pigeon/variants/<variant>/schema/README.md`
     cross-references.
10. **Test.** Extend in `components/socket-rdmo/rdmo-steward/tests/`:
    - `test_variants.py`: expected key sets / order / label parametrisation,
    - `test_preview.py`: a page-list test for the new record section (titles
      in **document order**) — first run the preview to see actual titles:
      `preview.preview_variant(variants.<X>.xml_dir, variants.<X>.catalog_uris)`.
    - `test_doi_mapping.py`: a spot test for one attribute path.
    Run `python3 -m pytest tests/ -q` from `components/socket-rdmo/rdmo-steward`.

## Validation before declaring done

- XML well-formedness: `ET.parse` each of the four files.
- Reference resolution: every `<question>`'s `<attribute dc:uri>` and every
  `<optionset dc:uri>` in `sections.xml` must exist in `attributes.xml` /
  `options.xml` (script it with ElementTree; empty result = pass).
- `doi_mapping.yaml` parses and covers all 15 intents.
- Full rdmo-steward pytest suite green.
- Optional: live check with `rdmo-steward add <variant>` against the dev RDMO
  (or `--dry-run`).

## Pitfalls / lessons learned (from the zenodo build)

- **Attribute URIs are derived from the parent chain** — a wrong root parent
  makes every `sections.xml` reference dangle. Fix the root first.
- **`collection_index` is only honored on `is_collection=True` questions** —
  a single-text keywords question silently collapses multiple keywords into
  one value during DOI drop-in. Make repeatable values collections up front.
- **Preview/test page order is document order**, not the `order` attribute —
  keep the section's page list and the page definitions in the same sequence
  or the preview test lies.
- **Check field counts and controlled vocabularies against the real source**,
  not secondary docs. E.g. Zenodo `dates[].type` is genuinely only
  Collected/Valid/Withdrawn in the legacy docs table while the live form
  offers more — document the choice in the schema README caveats.
- **Do not invent fields the platform does not have** (Zenodo deposit
  metadata has no publisher/repository field — those intents get notes, not
  questions).
- **Widget pairs beyond `select/text/date` are unverified** — flag them in
  the schema README and the CHANGELOG entry.
- **Unmapped engine intents are fine and expected** — they surface as
  "unmapped" in the feasibility report; document each in `doi_mapping.yaml`.

## Don'ts

- Don't touch the shared primitive subtrees in only one variant.
- Don't fabricate option values or answers for DOI drop-in; use `note:`.
- Don't use "pigeon" in labels/descriptions; keep it only in URIs/keys/folder
  names.
- Don't register the variant without the README + CHANGELOG updates — the
  variant tables are the discovery surface for datastewards.
