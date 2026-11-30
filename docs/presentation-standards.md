# Public presentation standards

These are **role-based** design and editorial conventions. Reuse styles **within a card role**, not a single size or spacing rule for every page. The website CSS is the rendering authority; the Jacob Photo Archive skill records the editorial method.

| Role | Applies to | Rendering source | Intentional geometry |
| --- | --- | --- | --- |
| Collection preview | Home and Collections: BFHF, BRG, Politics & Activism, Recreation & Events, Portraits, Landscapes | `assets/css/collection-previews.css` | Same linked card, 16:10 crop, padding, heading weight, CTA, and credit **below** the card on both pages |
| Year index | BFHF organization overview | `assets/css/bfhf-years.css` (`.bfhf-year-*`) | Distinct three-column year cards, large year numerals, compact copy, different image and text spacing |
| Occasion/event index | BFHF years, BRG and thematic introductions | `assets/css/bfhf-years.css` (`.bfhf-event-*` and `.archive-event-*`) | Shared two-column card grammar and action row; intentional padding and image-height differences from previews and year cards |
| Direct photographic collection page | Event: Dellums gala; thematic: Community Sports, Festivals and Parades, Political Gatherings, Portraits, Landscapes | `templates/direct-collection-page.html`, `data/direct-collection-pages.json`, `scripts/build_direct_collection_pages.py`, shared `assets/js/gallery.js` | Historical narrative followed by an inline grid of approved photographs using the shared research viewer; no intermediate card |
| Photographic gallery tiles | Individual galleries | `assets/css/site.css`, `assets/css/curatorial.css`, gallery viewer | Denser image-led browsing, archival metadata in the expanded viewer |

## Collection-preview contract

1. Both Home and Collections use `collection-card-wrap > a.collection-card + p.featured-photo-credit`; **the whole card** links to the introduction. No link is nested in that anchor.
2. The same collection uses the same photographic image, public subject title, destination and archival-record link on both pages; Home may have shorter text, and HTML heading levels appropriately differ.
3. The credit is a separate subdued line **after the closing card link**: `Photograph by Jacob Blanchette · View photo record and citation →`. The link points to that specific published photograph, not automatically to the card's collection. Do not attribute an unattributed image to Jacob by layout convention.
4. Every theme uses normal grid cells. **People & Places** presents **Portraits** and **Landscapes** as two equal preview cards under the same contract. Existing `home-portraiture` and `portraiture` internal CSS/anchor identifiers remain stable despite the visible heading change.
5. Load `assets/css/collection-previews.css` after the page and curatorial styles on both pages, so there is one preview design to maintain.
6. **Preview call to action:** Every linked collection preview on both Home and Collections uses the exact visible label `Explore the collection →`, regardless of the subject title or destination. It appears once inside the linked card as `<span class="textlink">` and navigates with the whole card to the appropriate collection introduction. Do not reuse this label mechanically for deeper year, event, photograph, or document navigation, where the action has a different role.

## Community & Civic Life grouping contract

Community & Civic Life uses two public **parent collection** previews on Home and Collections: **Politics & Activism** and **Recreation & Events**. Their metadata and published subjects are maintained in `data/collection-groups.json`. Only published subjects belong on their index cards.

- Politics & Activism → `politics-activism.html` → Ronald V. Dellums (`dellums-1987.html`) and Political Gatherings (`political-gatherings.html`). The latter is an unidentified gathering interpreted by the collection steward as probably political; its eleven approved public photographs, including JB-000359, appear directly below the description, without an extra card.
- Recreation & Events → `community.html` → **Community Sports** (`community-sports.html`) and **Festivals and Parades** (`festivals-parades.html`). Sports contains five existing ball-field photographs and three youth-team photographs; Festivals and Parades includes the mounted-rider procession, a singer beside an upright bassist, and four outdoor scenes formerly in Environmental. These thematic groups do not imply a single documented event. Permanent photo IDs and internal gallery identifiers remain stable.
- The existing gallery identifiers, original subject pages, archival item IDs, and publication permissions remain unchanged. `data/subjects.json` records `parent_group_id` to keep group membership explicit.
- Keep probable political affiliation distinct from documented event identification: no specific organization, campaign, protest or demonstration is established. JB-000359 is included by steward judgment, not verified original co-location. Other unapproved photographs, including the elephant sequence JB-000411–JB-000413 and mounted riders JB-000415, remain private. Legacy `environmental.html`, `community-baseball.html` and `gatherings-parades.html` pages redirect to their successors; gallery citation redirects preserve older photo links.
- Parent index cards use the same `archive-event` visual grammar for a published subject introduction as occasion cards use for gallery navigation. Preview credit lines stay outside the whole-card anchors; interior cards do not acquire duplicate credit lines.

## Interior-card contract

1. **BFHF year cards** are navigational indexes by year. Keep their own card proportions and spacing; do not force the preview-card image ratio or event-card typography onto them.
2. **Occasion/event cards** on BFHF year pages and BRG introductions use the shared `bfhf-event` / `archive-event` rules in `assets/css/bfhf-years.css`. Within this role, match photograph height, padding, title scale, CTA alignment and mobile breakpoints. The event/occasion title must equal the destination gallery H1.
3. The primary photo and CTA open the corresponding gallery. An occasion-specific document is a separate action in the **same action row**, opening the shared document viewer. A schedule covering several events belongs under the broader year history instead. Do not add documents to photographic counts.
4. Preserve distinct page hierarchies: organization → year or occasion → gallery. A long-running organization with a single published gallery retains a normal index card. **Direct collection page:** An event or thematic subject can present approved photographs directly beneath the context, without an unnecessary intermediate gallery card. A thematic subject must not imply that an undated scene belongs to an independently documented event. The established `gallery.html?collection=...` URLs remain valid for photo records and existing citations.
5. Differences **between roles** are deliberate: the shared system is typography, photographic fidelity, attribution and action semantics, not an identical `padding` or `gap` value on every component.

## Gallery and writing contract

- An occasion-card title matches its destination gallery title. A direct page such as Community Sports can present a focused description and its photographs without an additional subject-level index.
- Lead with the historic occasion and photographed activity. Keep counts, crop workflow and uncertain binder assignments out of public introductory prose.
- Put qualified dates, attribution/rights caveats and documentary provenance in a restrained `gallery_source_note` **after** the photographic grid; full evidence remains in item records.
- Preserve permanent `JB-######` IDs, approved publication scope, photo sources, rights and as-found arrangement.

## Shared vertical spacing contract

Spacing follows semantic roles, not page-by-page pixel choices. Define the
tokens once in `assets/css/curatorial.css` and reference them in page styles.

| Role | Desktop | Mobile (760px and below) | Application |
| --- | --- | --- | --- |
| Major content-section inset (`--space-major-section`) | 72px | 56px | Home's outer bands, Collections' first/last outer edges, Biography's lead/career/conclusion |
| Related-topic divider (`--space-internal-divider`) | 40px total | 32px total | Between homepage themes, Collections themes, biography passages; split equally before and after the divider |
| Stronger biography chapter divider (`--space-chapter-divider`) | 56px total | 44px total | Between distinct groups within the professional narrative |
| Interior collection/event section (`--space-section`) | 81px | 57px at 540px and below | BFHF, BRG, Dellums and other pages, intentionally separate from the three top-level page families |

The page-title/header region uses separate tokens; it is not a standard content
band. Card padding, text leading, and photo staging likewise do not inherit
section spacing.

- **Never double-pad Collections themes.** Their `.content.collection-themes`
  wrapper has zero vertical padding; the first and last theme supply 72px/56px
  exterior insets. Each shared theme boundary instead uses two half-dividers,
  creating 40px/32px total whitespace around the border.
- **Homepage theme separators** use the same two half-dividers; Biography
  internal passages also use the same related-topic divider. The stronger
  biography grouped sections use the chapter divider.
- **No ad-hoc last-child padding exceptions.** A terminal theme ends with the
  same major inset as another top-level section. A deliberate exception must
  have a named token and an explanation here before publication.
- Change the shared tokens rather than adding hardcoded `margin-top` or
  `padding` values to equivalent sections. Keep responsive breakpoints
  centralized; do not duplicate the values in page-specific media queries.

Run `python3 scripts/check_spacing_contract.py` after changing site spacing
or any of these CSS files. This guards the token references, wrapper geometry,
document inclusion, and mobile values. Check actual desktop/mobile rendering
separately: automated structure checks cannot prove visual balance.

## Review before publication

Run `python3 scripts/check_spacing_contract.py` for shared major-section and internal-divider rules. Run `python3 scripts/check_gallery_contract.py` for occasion titles, subject mapping and gallery-source-note placement. Run `python3 scripts/check_preview_contract.py` for Home/Collections preview alignment, credit position, People & Places previews and role-specific interior-card styling. These are structural checks; inspect desktop/mobile rendering, link behavior, image framing, alt text and documentary viewers separately. Do not change the indexing/rights policy during a presentation-only cleanup.

## Reusable direct photographic collection pages

Choose this layout when a documented **event** or a **thematic photographic subject** is best presented as historical prose followed by photographs on one page. Do not apply it indiscriminately to multi-occasion organizational indexes such as BFHF or BRG.

The common `templates/direct-collection-page.html` and optional `templates/components/editorial-document-dialog.html` are rendered using `data/direct-collection-pages.json` and `scripts/build_direct_collection_pages.py`. Edit the manifest and template—not the generated HTML—then run `python3 scripts/build_direct_collection_pages.py` and `python3 scripts/build_direct_collection_pages.py --check`. Maintain supported historical claims and appropriate source links in curator-reviewed paragraphs.

**Page order:** subject title and introduction → historical/event or thematic context → associated published document when relevant → photographic grid → concise source note. Shared spacing comes from `.direct-collection-gallery` and `--space-internal-divider`. The existing `assets/js/gallery.js` viewer reads `#photo-grid[data-inline-collection="<collection_id>"][data-photographs-only="true"]` and the approved public records; do not duplicate images, alter IDs, or intermingle printed ephemera in photograph counts. Canonical `gallery.html?collection=...` URLs remain accessible for record citations and older links.

**Current variants (November 2026):** `dellums-1987.html` presents the May 31, 1987 gala with 41 published photographs in its direct gallery; its printed invitation is separately viewable. `political-gatherings.html` presents eleven approved photographs with a qualified thematic introduction. `community-sports.html` presents five ball-field and three youth-team photographs, and `festivals-parades.html` presents six photographs that may represent more than one occasion. `portraits.html` presents two photographs, and `landscapes.html` presents two photographs beneath their introductions. Each page follows the same prose-then-gallery layout without an intermediate card. The former `community-baseball.html`, `gatherings-parades.html`, and `environmental.html` routes remain redirect-only aliases; preserve existing photo-record URLs and permanent IDs. The separate **ALL WRIGHT** and men's trophy team prints remain unpublished. Counts here describe the November 2026 publication state; use `data/photos.json` for current totals.

Validate the generated pages, gallery contract, preview contract and spacing contract. Inspect responsive layouts, viewer behavior, source notes, keyboard interaction, and archival attribution separately.

## Featured-image expansion versus navigation (November 21, 2026)

- Collection and event cards remain navigational links. Their photographs also have a separate, keyboard-accessible **Enlarge photo** control. Do not nest a button inside a link or change the card's established destination.
- Featured-image enlargement uses `assets/js/featured-image.js` and `assets/css/featured-image.css` on Home, Collections, BFHF year/event pages, BRG, Community, and Politics & Activism. The viewer shows the enlarged reproduction, available catalog title/description/credit, a citation control, and a record link when an exact public manifest image match exists. For unmatched editorial images, avoid asserting photographer or archival identity from proximity alone.
- Printed documents continue using the existing `editorial-photo.js` document viewer; inline gallery photographs continue using `gallery.js`. All three viewer types require mobile, keyboard, screen-reader and image-fidelity QA. This is an enhancement to the interaction standard, not a change to archival evidence, image files, publication rights or photograph classifications.

## People & Places and Landscapes (November 2026)

The top-level theme is **People & Places**, containing **Portraits** and **Landscapes**. New direct page `landscapes.html` shows only approved JB-000418 and JB-000424, both conventional non-generative scan derivatives, with photography attribution supplied by the steward. Both Home and Collections use JB-000424 as the matching 16:10 preview with the photo-level citation credit outside the card. The gallery uses public `collection_id=landscapes`; the private source group retains archival identifier `PLACES-LANDSCAPES` for backward compatibility. Do not infer verified location, exposure date or common physical grouping from the similar buildings; Lake Merritt / Kaiser Center remains a research lead. The portraits page retains its own direct photographic layout and archive IDs.


## Caption standards

Keep title (concise identification), caption (subject and historical relevance), creator credit, and archival record (provenance, evidence, dating, reproduction and citation) distinct and complementary.

| Role | Purpose | Typical length, not a requirement |
| --- | --- | --- |
| Gallery photograph | Identify or describe the photographed subject and relevant context. | 1–2 sentences |
| Biographical illustration | Identify the subject and explain its relevance to Jacob's life. | 2–4 sentences |
| Historical document | Identify the document, its date and source where established, and explain what it demonstrates. | 1–3 sentences |

Apply subject-centered writing, historical relevance, evidence discipline, economy, narrative independence, complementarity and accurate attribution. Use present tense for visible content and past tense for historical events. Use complete sentences for descriptive captions; simple identification phrases are acceptable for portraits. Use Jacob Blanchette as the routine public name, full names for established subjects when appropriate, and preserve verbatim documentary names. Avoid unsupported interpretations. Keep routine processing details in source notes; retain qualifications essential to a historical claim. Distinguish the depicted person, photographer, document creator and institutional source.

Review each caption for **accuracy, relevance, structure, style and integration** with its surrounding page. Verify claims against private evidence and image correspondence against the actual photograph; source-only checks are not visual verification. Do not mechanically rewrite approved captions.

Run `python3 scripts/check_caption_contract.py --json-report caption-report.json` for the public caption contract. Missing captions, invalid record references and conflicting creator identities are structural errors. Title repetition, length, process language, redundant credit, punctuation and possible historical discrepancies are nonblocking advisories; investigate rather than automatically correct them. Length thresholds are review prompts, not limits. The checker cannot establish historical truth, image identity, rights or narrative quality. Editorial-only public IDs are registered in `data/editorial-records.json`; do not invent IDs for unregistered illustrations or duplicate gallery records. The registry is a public derivative, not the private catalog.
