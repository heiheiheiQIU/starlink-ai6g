# National Final Dual-Layout Poster Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build one evidence-consistent poster system for 《星地智调》, delivered as an official A1 landscape PNG and an A1 portrait display PNG, with editable SVG masters.

**Architecture:** A shared content and visual token layer drives two independent SVG compositions. Both reuse signed project facts and existing official diagrams; landscape follows a left-to-right problem–mechanism–evidence path, while portrait follows a top-to-bottom scene–closed-loop–platform–evidence path.

**Tech Stack:** SVG 1.1, embedded/linked repository PNG/SVG assets, browser or CairoSVG raster export, PowerShell verification.

**Spec:** `docs/superpowers/plans/2026-11-27-national-final-defense-optimization.md` (optional poster rule) and user-approved dual-layout decision on 2026-11-29.

## Global Constraints

- Official landscape output: A1 841 × 594 mm, PNG, 150–300 dpi.
- Portrait derivative: A1 594 × 841 mm, PNG, same facts and wording.
- No school, teacher, personal identity, account, secret, absolute path or internal development wording.
- Use only signed public claims: 180 inputs, 540/540 runs, EDF 46.54%, Value 51.15%, Learned 0% and failed admission.
- Do not claim real satellite, real 6G, on-orbit performance or AI gain.
- White-paper background must cite IMT-2030(6G) Promotion Group, 2021, pp. 22–23.
- The Learned negative result appears as an admission-gate boundary, not as the poster headline.

## Review Focus

- Thumbnail readability: title, one-line value proposition and 540/540 evidence remain legible at 25% scale.
- Full-size readability: no text smaller than the chosen A1 body minimum and no cropped panels.
- External asset safety: exported PNGs must be visually complete even when opened outside the repository.
- Claim consistency: all numbers and boundaries match `晋级之路/Final_Product/06_实验数据与证据/国赛事实登记表.md`.
- Layout parity: landscape and portrait contain the same core claims without conflicting versions.

---

### Task 1: Poster content contract and asset map

**Files:**
- Create: `docs/poster/星地智调_国赛海报内容与视觉规范_2026-11-29.md`

**Interfaces:**
- Consumes: signed claim registry, official diagrams and current frontend screenshot.
- Produces: exact copy, hierarchy, color tokens and asset paths used by both SVG masters.

- [x] Record the official and derivative dimensions, information hierarchy and forbidden claims.
- [x] Bind every data statement to its repository source.
- [x] Define the shared color, type, spacing and card system.

### Task 2: A1 landscape official poster

**Files:**
- Create: `docs/poster/generated/星地智调_国赛海报_A1横版_2026-11-29.svg`
- Create: `docs/poster/generated/星地智调_国赛海报_A1横版_200dpi_2026-11-29.png`

**Interfaces:**
- Consumes: Task 1 copy and assets.
- Produces: 841 × 594 mm editable master and 6622 × 4677 px upload PNG.

- [x] Compose title/scene, white-paper evidence, central closed loop, platform evidence, formal metrics and landing route.
- [x] Export at 200 dpi.
- [x] Verify dimensions, required text and anonymity.

### Task 3: A1 portrait display poster

**Files:**
- Create: `docs/poster/generated/星地智调_国赛海报_A1竖版_2026-11-29.svg`
- Create: `docs/poster/generated/星地智调_国赛海报_A1竖版_200dpi_2026-11-29.png`

**Interfaces:**
- Consumes: Task 1 copy and the same evidence assets as Task 2.
- Produces: 594 × 841 mm editable master and 4677 × 6622 px display PNG.

- [x] Reflow the same content into a vertical reading path; do not simply rotate or uniformly scale the landscape version.
- [x] Export at 200 dpi.
- [x] Verify dimensions, required text and anonymity.

### Task 4: Visual and release verification

**Files:**
- Create: `docs/poster/generated/README.md`

**Interfaces:**
- Consumes: both SVG and PNG versions.
- Produces: usage guidance, checksums and a short acceptance record.

- [x] Render and inspect both posters at full size and thumbnail size.
- [x] Run claim, anonymity, file-dimension and broken-reference checks.
- [x] Record which file is for platform upload and which is for display/sharing.
- [x] Commit and push the poster package to the national-final integration branch.

