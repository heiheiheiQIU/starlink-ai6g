# Interactive Frontend and RAG Assistant Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a real, evidence-grounded assistant with a visible SQLite knowledge base and enrich the health/window stage with authoritative run context and interactive data.

**Architecture:** FastAPI owns secrets, retrieval, SQLite persistence and the OpenAI-compatible provider call. React consumes typed read-only assistant and run-context APIs, keeps standard scenarios visibly separate from live runs, and renders retrieval/database state instead of fixed assistant copy. Existing six-step navigation remains stable; health detail is added inside the forecast stage.

**Tech Stack:** Python 3.12, FastAPI, Pydantic, SQLite/FTS5, standard-library HTTP client, React 18, TypeScript, Vite, Vitest.

**Spec:** `docs/superpowers/specs/2026-11-12-interactive-frontend-rag-design.md`

## Global Constraints

- Do not modify report, PPT or video artifacts in this plan.
- Never write or return the real API key; configuration comes only from server-side environment variables.
- Browser-visible copy must avoid member codes, internal milestone names, “门禁/签核/契约样例” and absolute paths.
- Standard-scenario values remain explicitly labeled; live values come only from backend run artifacts.
- The assistant must cite retrieved chunks or refuse; it must not invent experiment numbers or upgrade publication status.
- No new heavy embedding-model or vector-database dependency.
- Existing formal-run artifacts and frozen Learned results are read-only.

## Review Focus

- API key absent, invalid or provider timeout: return an explicit local-evidence or unavailable mode without leaking configuration.
- SQLite FTS5 unavailable or query contains punctuation/Chinese terms: deterministic fallback retrieval still returns bounded, cited chunks.
- Unknown, running, failed and completed run IDs: context endpoint preserves run-state semantics and never reads outside the run directory.
- Missing RUL or forecast band: UI preserves `null + reason_codes` instead of manufacturing a value.
- Assistant response contains a citation not present in retrieval results: reject or strip the unsupported citation before returning it.

---

### Task 1: SQLite Evidence Store and Bounded Retrieval

**Files:**
- Create: `backend/assistant/__init__.py`
- Create: `backend/assistant/contracts.py`
- Create: `backend/assistant/store.py`
- Create: `backend/assistant/sources.py`
- Create: `tests/test_assistant_store.py`

**Interfaces:**
- Produces: `KnowledgeStore(db_path: Path, repo_root: Path)`, `ensure_index()`, `status()`, `collections()`, `search(query: str, limit: int) -> list[RetrievedChunk]`.
- Consumes: a fixed allowlist of repository-relative verified Markdown/JSON sources from the design.

- [ ] **Step 1: Write failing store tests** for schema creation, allowlisted indexing, relative-path output, Chinese retrieval, bounded chunk size, FTS fallback and secret-like file exclusion.
- [ ] **Step 2: Run the focused test and verify RED.**
- [ ] **Step 3: Implement the SQLite schema, deterministic chunking, allowlist, FTS5 detection and lexical fallback.** Tables: `documents`, `chunks`, `collections`, `retrieval_log`, `metadata`.
- [ ] **Step 4: Run the focused test and verify GREEN.**
- [ ] **Step 5: Commit the completed store.**

### Task 2: Real Provider Proxy and Assistant API

**Files:**
- Create: `backend/assistant/provider.py`
- Create: `backend/assistant/service.py`
- Modify: `backend/api/main.py`
- Create: `tests/test_assistant_api.py`
- Create: `.env.example`

**Interfaces:**
- Consumes: `KnowledgeStore.search()` from Task 1.
- Produces: `GET /assistant/status`, `GET /assistant/knowledge`, `POST /assistant/chat`; `AssistantService.chat(question, run_id=None)`.
- Environment: `ASSISTANT_API_BASE`, `ASSISTANT_API_KEY`, `ASSISTANT_MODEL`, `ASSISTANT_TIMEOUT_S`.

- [ ] **Step 1: Write failing API tests** for provider-configured mode, missing-key local-evidence mode, no-evidence refusal, timeout/error handling, citation binding, length limits and response secrecy.
- [ ] **Step 2: Run the focused tests and verify RED.**
- [ ] **Step 3: Implement an injectable OpenAI-compatible client** using a server-side Authorization header, bounded timeout and no credential logging.
- [ ] **Step 4: Implement retrieval-augmented chat and the three FastAPI endpoints.** Provider output may supply prose only; citations are bound by server-side retrieval IDs.
- [ ] **Step 5: Add placeholder-only environment documentation and run tests GREEN.**
- [ ] **Step 6: Commit the assistant backend.**

### Task 3: Read-only Run Context API

**Files:**
- Modify: `backend/api/service.py`
- Modify: `backend/api/main.py`
- Create: `tests/test_run_context_api.py`

**Interfaces:**
- Produces: `GET /runs/{run_id}/context` with run state, data source, health estimate, forecast windows, latest snapshot and relative evidence identifiers.
- Consumes: sandbox `compiled_config.json`, normal run configuration and events through `checked_file()` only.

- [ ] **Step 1: Write failing context tests** for a completed sandbox run, running run, missing run, missing RUL, no forecast band and traversal/link protection.
- [ ] **Step 2: Run focused tests and verify RED.**
- [ ] **Step 3: Implement bounded context extraction without scientific recomputation.** Use source values only; derived display labels are forbidden in the API.
- [ ] **Step 4: Run focused tests and verify GREEN.**
- [ ] **Step 5: Commit the context endpoint.**

### Task 4: Typed Frontend APIs and Health Forecast Detail

**Files:**
- Create: `frontend/src/api/assistant.ts`
- Create: `frontend/src/api/assistant.test.ts`
- Modify: `frontend/src/api/runs.ts`
- Modify: `frontend/src/api/runs.test.ts`
- Create: `frontend/src/components/HealthForecastPanel.tsx`
- Create: `frontend/src/components/HealthForecastPanel.test.tsx`
- Modify: `frontend/src/components/StageExperience.tsx`
- Modify: `frontend/src/components/LiveStageExperience.tsx`
- Modify: `frontend/src/components/StagePanel.tsx`
- Modify: `frontend/src/pages/FlowWorkspace.tsx`

**Interfaces:**
- Consumes: Task 2 assistant responses and Task 3 run context.
- Produces: typed `AssistantApi`, typed `RunContextResponse`, reusable `HealthForecastPanel` for standard and live sources.

- [ ] **Step 1: Write failing client and component tests** for response parsing, error modes, complete health fields, missing RUL reasons, source badge and live/standard distinction.
- [ ] **Step 2: Run the focused frontend tests and verify RED.**
- [ ] **Step 3: Implement typed clients and health detail component.**
- [ ] **Step 4: Integrate standard context and live run context into the forecast stage; do not infer missing fields from events.**
- [ ] **Step 5: Run focused tests GREEN and commit.**

### Task 5: Interactive Assistant and Knowledge-Base Workbench

**Files:**
- Rewrite: `frontend/src/pages/AssistantPage.tsx`
- Modify: `frontend/src/pages/AssistantPage.test.tsx`
- Replace fixture-only use in: `frontend/src/domain/assistant.ts`
- Modify: `frontend/src/domain/assistant.test.ts`
- Modify: `frontend/src/components/FloatingAssistant.tsx`
- Modify: `frontend/src/styles/global.css`

**Interfaces:**
- Consumes: typed `AssistantApi`, shared run ID, status, collections, retrieved chunks and citations.
- Produces: real chat flow, explicit provider/local modes, knowledge collections, retrieval pipeline, hit cards and database statistics.

- [ ] **Step 1: Write failing UI tests** for live POST, loading, provider response, local-evidence response, refusal, API error recovery, run-context toggle, citation cards and knowledge statistics.
- [ ] **Step 2: Run focused tests and verify RED.**
- [ ] **Step 3: Implement the three-column workbench** with no fake typing or fixed answer masquerading as live output.
- [ ] **Step 4: Add restrained retrieval/status animation, responsive layouts and reduced-motion support.**
- [ ] **Step 5: Audit visible copy and remove internal development language.**
- [ ] **Step 6: Run focused tests GREEN and commit.**

### Task 6: Integrated Verification and Visual QA

**Files:**
- Modify only files required by failures found in verification.
- Create: `docs/acceptance/C_interactive_frontend_rag_review_2026-11-12.md`

**Interfaces:**
- Consumes: all earlier tasks.
- Produces: reproducible start/configuration instructions and acceptance evidence without secrets.

- [ ] **Step 1: Run backend assistant/context tests and the full Python suite.**
- [ ] **Step 2: Run the complete frontend test suite, TypeScript check and production build.**
- [ ] **Step 3: Start the backend without a key and verify local-evidence mode; use an injected fake provider for repeatable online-mode acceptance.** Do not expose the user-provided key in commands or logs.
- [ ] **Step 4: Visually inspect 1920×1080 and 1366×768 assistant/forecast pages, including offline, loading, result and error states.**
- [ ] **Step 5: Search rendered copy for internal terms, absolute paths and secret patterns.**
- [ ] **Step 6: Write the acceptance record, run `git diff --check`, and commit final fixes.**
