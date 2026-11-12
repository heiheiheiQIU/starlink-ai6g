# Competition Narrative Finalization Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Finalize the report, 15-page competition deck, and judge-facing frontend around a value-first narrative while preserving every formal-result limitation and publication boundary.

**Architecture:** `docs/report/report_v3.md` is the narrative source of truth. The presentation story consumes the same positioning and evidence hierarchy, while the frontend applies the same terms to operational pages and keeps the detailed negative result inside the strategy-evaluation evidence view. Existing evidence files and formal-result parsers remain unchanged.

**Tech Stack:** Markdown, Node.js 20+, native `node:test`, repository presentation builder, React 18, TypeScript 5.9, Vitest 2, Vite 6, pnpm 9.

**Spec:** `docs/superpowers/specs/2026-11-12-competition-narrative-finalization-design.md`

**任务映射：** Task 1 定稿报告，Task 2 定稿PPT，Task 3 定稿前端，Task 4 完成跨材料一致性审计。

## Global Constraints

- Preserve all verified values: 180 trajectories, 540/540 policy runs, EDF 46.54%, Value 51.15%, Learned 0%, 2160/2160 idle decisions, and both negative confidence intervals.
- Preserve `result_signoff=pending` and formal verdict `未完成` until B supplies the gated unified release object.
- Do not claim real satellite data, real 6G network deployment, hardware-in-loop validation, or positive AI gain.
- Do not mix Hybrid, recovery training, sandbox runs, or later models into the frozen formal experiment.
- Keep the report introduction within the official 300–500 Chinese-character requirement.
- Keep exactly 15 main slides and 5 answer-backup slides.
- Keep source/scope disclosure visible once per relevant frontend view without repeating it in every panel.
- Do not expose A/B/C internal task IDs, `accepted_with_notes`, `fixture`, H00, internal gates, or receipt language in judge-facing UI.
- Preserve existing visual branding, background treatment, live-run behavior, and formal-result validation rules.

## Review Focus

1. A value-first rewrite could accidentally omit the Learned negative result; report, slide 12, and the formal-results panel must each retain the verified numbers and deployment prohibition.
2. A terminology rewrite could alter runtime semantics; tests must distinguish standard simulation data from authoritative online-run results.
3. A presentation reorder could break the fixed 15+5 contract or evidence resource mapping; story and build tests must pin both.
4. A frontend hierarchy change could promote an unsigned statistical result to a released verdict; parser and panel tests must keep the publication state subordinate.
5. Report expansion could introduce unsupported claims or unresolved placeholders; final scans must reject forbidden claims, stale A-review wording, absolute paths, and internal project language.

---

### Task 1: Expand and Rebalance the Report Source of Truth

**Files:**
- Modify: `docs/report/report_v3.md:7-122`
- Modify: `docs/report/report_v3.md:292-443`
- Create: `tests/report_narrative_finalization.test.mjs`

**Interfaces:**
- Consumes: verified facts from `docs/evidence/B/delegated_execution_2026-11-10/analysis/summary.json` and the approved design spec.
- Produces: the canonical project positioning, five-part introduction, six-layer background, formal-result narrative order, and three-path deployment story consumed by Tasks 2 and 3.

- [ ] **Step 1: Add a failing narrative contract test**

Create `tests/report_narrative_finalization.test.mjs` with assertions that:

- the introduction contains `健康感知`, `task×mode`, `约束解码`, `540/540`, and a single concise deployment-boundary statement;
- the background contains six named paragraphs or subheadings covering 6G/NTN evolution, constellation operations, resource constraints, heterogeneous telemetry, existing-method gaps, and AI necessity;
- `540/540` appears before the detailed Learned `0%` disclosure in the formal-results section;
- the report retains `2160`, both baseline percentages, and `result_signoff=pending`;
- the report contains the three deployment paths `测运控决策辅助`, `星座批量运维`, and `间歇链路`;
- the report does not contain stale wording that A review is pending.

- [ ] **Step 2: Run the report contract and confirm it fails**

Run: `node --test tests/report_narrative_finalization.test.mjs`

Expected: FAIL because the six-layer background labels and deployment-path wording are absent or incomplete.

- [ ] **Step 3: Rewrite the introduction and expand the background**

Modify `docs/report/report_v3.md` to:

- keep the introduction at 300–500 Chinese characters;
- move detailed `0%`, `2160`, and confidence-interval values out of the introduction;
- add six evidence-based background paragraphs with explicit causal links from 6G/NTN evolution to the joint scheduling problem;
- retain existing policy and SIA citations and avoid adding unsupported market numbers.

- [ ] **Step 4: Reorder technical validation and expand deployment value**

Modify Chapters 4 and 5 so formal evidence appears in this order: run completeness, rule-baseline capability, deployment-gate behavior, detailed Learned limitation, next-version conditions. Add clearly separated “implemented / adaptable / planned validation” language for the three deployment paths.

- [ ] **Step 5: Run the report contract**

Run: `node --test tests/report_narrative_finalization.test.mjs`

Expected: PASS.

- [ ] **Step 6: Commit the report batch**

```bash
git add docs/report/report_v3.md tests/report_narrative_finalization.test.mjs
git commit -m "docs(C): strengthen value-first competition report"
```

### Task 2: Reframe the 15-Page Presentation Story

**Files:**
- Modify: `scripts/presentation_story_v2.mjs:39-220`
- Modify: `tests/presentation_story_v2.test.mjs`
- Modify: `tests/presentation_build_v2.test.mjs`
- Regenerate: `docs/presentation/generated/星地智调_主讲稿_v3_正式结果工程化版.pptx`
- Regenerate: presentation preview PNGs and montage under the builder's configured private/output directory.

**Interfaces:**
- Consumes: the report positioning from Task 1 and existing evidence assets referenced by `figure(...)` / `screenshot(...)`.
- Produces: `MAIN_SLIDES` with the approved 15-page order and `BACKUP_SLIDES` with detailed evidence boundaries.

- [ ] **Step 1: Update the presentation story tests first**

Change tests to assert the following main-slide subjects by position:

- S2 6G星地运营压力;
- S4 业务需求与指标;
- S9 可交互工程平台;
- S10 参数、事件与指标联动;
- S11 540次共享轨迹验证;
- S12 模型上线校验与规则基线;
- S13 核心创新;
- S14 部署与推广;
- S15 summary without `0%`, `全 idle`, or `退化`.

Also assert that only S12 among main slides contains the detailed `2160` / Learned `0%` limitation and that S12 retains `未完成` and publication-review wording.

- [ ] **Step 2: Run story and build tests and confirm they fail**

Run: `node --test tests/presentation_story_v2.test.mjs tests/presentation_build_v2.test.mjs`

Expected: FAIL on the old slide order and old S11 title.

- [ ] **Step 3: Reorder and rewrite `MAIN_SLIDES`**

Edit `scripts/presentation_story_v2.mjs` while preserving its schema. Reuse existing evidence assets where they support the new subject. Keep evidence-dense copy, direct titles, source notes, and visible scope boundaries. Update stale A-review wording to “A/C复核完成，统一发布对象待生成”.

- [ ] **Step 4: Reassign backup-page details**

Keep five backups. Ensure they carry detailed training coverage, formal confidence intervals/four-tier vocabulary, energy accounting, leakage control, and anonymous team collaboration. Do not duplicate main-slide conclusions without adding technical detail.

- [ ] **Step 5: Run all presentation contract tests**

Run: `node --test tests/presentation_story_v2.test.mjs tests/presentation_layouts_v2.test.mjs tests/presentation_design.test.mjs tests/presentation_build_v2.test.mjs`

Expected: all tests PASS.

- [ ] **Step 6: Build and render the main/full deck**

Run the repository's `scripts/build_presentation_v2.mjs` export commands documented by its CLI help. Verify that the main deck contains 15 slides, the full deck contains 20, and the final PPTX path remains unchanged.

- [ ] **Step 7: Inspect the rendered montage and representative slides**

Inspect cover, S2, S6, S9, S10, S12, and S15 for text overflow, background consistency, evidence readability, and whether S12 truthfully discloses the limitation without visually defining the whole project.

- [ ] **Step 8: Commit the presentation batch**

```bash
git add scripts/presentation_story_v2.mjs tests/presentation_story_v2.test.mjs tests/presentation_build_v2.test.mjs docs/presentation/generated/星地智调_主讲稿_v3_正式结果工程化版.pptx
git commit -m "feat(C): reframe competition presentation around business value"
```

### Task 3: Refine Judge-Facing Frontend Language and Result Hierarchy

**Files:**
- Modify: `frontend/src/domain/productLanguage.ts`
- Modify: `frontend/src/domain/dataSource.ts`
- Modify: `frontend/src/domain/productLanguage.test.ts`
- Modify: `frontend/src/pages/OverviewPage.tsx`
- Modify: `frontend/src/pages/OverviewPage.test.tsx`
- Modify: `frontend/src/pages/FlowWorkspace.tsx`
- Modify: `frontend/src/components/OperationsBar.tsx`
- Modify: `frontend/src/components/EngineerDetails.tsx`
- Modify: `frontend/src/components/FormalResultsPanel.tsx`
- Modify: `frontend/src/components/FormalResultsPanel.test.tsx`
- Modify additional judge-facing components only where the banned internal/demo wording is visible.

**Interfaces:**
- Consumes: existing `RunController`, formal-analysis parser, live-run events, and the report terminology from Task 1.
- Produces: a single product-language map and judge-facing views using “标准仿真场景 / 自动推演 / 场景仿真数据 / 正式配对评估 / 发布校验”.

- [ ] **Step 1: Write failing product-language tests**

Update `productLanguage.test.ts`, `OverviewPage.test.tsx`, and `FormalResultsPanel.test.tsx` to require:

- page-source badges use `场景仿真数据` instead of `演示数据`;
- Overview lists the five capabilities and shows a single standard-simulation disclosure;
- Flow controls say `自动推演` and `在线任务执行`;
- the formal panel title is `正式配对评估`;
- unsigned completed evidence says `技术结果已核验 · 发布状态待同步`;
- formal evidence still shows `负`, `540/540`, and `未完成` where required;
- no judge-facing render contains `fixture`, `accepted_with_notes`, H00, or internal task identifiers.

- [ ] **Step 2: Run the targeted frontend tests and confirm they fail**

Run: `pnpm --dir frontend test:run -- src/domain/productLanguage.test.ts src/pages/OverviewPage.test.tsx src/components/FormalResultsPanel.test.tsx`

Expected: FAIL on old demo terminology and result-panel copy.

- [ ] **Step 3: Centralize product terms**

Edit `productLanguage.ts` and `dataSource.ts` so visible source labels and explanations use the approved terms. Keep internal TypeScript identifiers such as `fixture` unchanged where they are protocol/runtime types; only visible copy changes.

- [ ] **Step 4: Rebalance Overview and Flow copy**

Update Overview to foreground the five capabilities and a real-run identity when present. Replace repeated disclaimers with one low-weight source statement. Update Flow and Operations copy to use “仿真场景 / 推演 / 在线任务” without changing run-mode behavior.

- [ ] **Step 5: Reorder the formal-results visual hierarchy**

In `FormalResultsPanel.tsx`, show run completeness and baseline context before detailed comparisons, use the approved unsigned status wording, retain both detailed comparison cards and provenance, and keep fail-closed behavior unchanged.

- [ ] **Step 6: Run the targeted frontend tests**

Run: `pnpm --dir frontend test:run -- src/domain/productLanguage.test.ts src/pages/OverviewPage.test.tsx src/components/FormalResultsPanel.test.tsx`

Expected: PASS.

- [ ] **Step 7: Run full frontend verification**

Run: `pnpm --dir frontend test:run`

Expected: all tests PASS.

Run: `pnpm --dir frontend build`

Expected: TypeScript check and Vite production build PASS.

- [ ] **Step 8: Commit the frontend batch**

```bash
git add frontend/src
git commit -m "feat(C): prioritize operational value in judge-facing UI"
```

### Task 4: Cross-Material Consistency and Release-Ready Audit

**Files:**
- Create: `docs/audits/C_competition_narrative_finalization_review_2026-11-12.md`
- Modify only if verification finds a mismatch: report, story, or frontend files from Tasks 1–3.

**Interfaces:**
- Consumes: all outputs from Tasks 1–3.
- Produces: a cross-material audit recording facts, prohibited wording scan, tests, build state, remaining B-only publication placeholders, and final material boundaries.

- [ ] **Step 1: Run a cross-material terminology and fact scan**

Use `rg` against `docs/report/report_v3.md`, `scripts/presentation_story_v2.mjs`, and judge-facing frontend source. Confirm consistent use of project positioning, AI output, 6G inputs, 180/540 scale, negative technical result, pending publication state, and deployment boundary.

- [ ] **Step 2: Run forbidden-language and stale-state scans**

Reject unresolved `TODO`, absolute local paths, stale “A复核中” wording, internal member task codes in publishable copy, unsupported “AI优于规则” claims, and any phrase implying real in-orbit deployment.

- [ ] **Step 3: Run the complete verification set**

Run:

```text
node --test tests/report_narrative_finalization.test.mjs
node --test tests/presentation_story_v2.test.mjs tests/presentation_layouts_v2.test.mjs tests/presentation_design.test.mjs tests/presentation_build_v2.test.mjs
pnpm --dir frontend test:run
pnpm --dir frontend build
git diff --check
```

Expected: every command exits 0.

- [ ] **Step 4: Write the finalization audit**

Record exactly what changed, verification counts, the final PPT path, report status, frontend status, and the only remaining external dependency: B's gated unified release object. State that this dependency changes publication status/hash only, not the narrative structure.

- [ ] **Step 5: Commit the audit batch**

```bash
git add docs/audits/C_competition_narrative_finalization_review_2026-11-12.md
git commit -m "docs(C): audit competition narrative finalization"
```
