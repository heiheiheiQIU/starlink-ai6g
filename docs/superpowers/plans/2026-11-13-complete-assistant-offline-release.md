# Complete Assistant Offline Release Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rebuild the Windows offline delivery so the shipped frontend, run API, RAG knowledge base, and optional DeepSeek provider work from one package without embedding any API credential.

**Architecture:** Extend the existing tracked-source bundle builder to include the reviewed knowledge sources and a credential-safe PowerShell launcher. Strengthen portable acceptance to prove the assistant status, knowledge index, cited local fallback, static frontend, run API, and golden scenarios from a fresh environment. Build a versioned replacement package, independently accept it, then replace the D-drive final-delivery runtime artifact and documentation.

**Tech Stack:** Python 3.12, FastAPI, SQLite FTS/lexical retrieval, React/Vite, PowerShell, pytest.

**Spec:** User request on 2026-11-13 to ship one complete frontend/backend package and re-record with the real assistant.

## Global Constraints

- Never embed, print, archive, hash, or commit the user's API key.
- The package must run without internet in local-evidence mode and optionally use DeepSeek when a key is entered at process start.
- Preserve formal result boundaries and negative-result wording.
- Use a new versioned package; do not silently mutate the previously accepted v1 archive.
- The final D-drive package must contain a single authoritative README and recording entrypoint.

## Review Focus

- Missing knowledge-source files must be caught by acceptance rather than producing an empty RAG page.
- A frontend containing assistant routes with a backend lacking them must fail acceptance.
- No credential value may appear in the archive or acceptance logs.
- Invalid/unavailable provider must degrade to cited local evidence rather than breaking the platform.
- Fresh Windows extraction must install and start without Node or Git.

---

### Task 1: Package contract for assistant runtime

**Files:**
- Modify: `tests/test_demo_bundle.py`
- Modify: `scripts/build_demo_bundle.py`

**Interfaces:**
- Produces: runtime path selection containing `backend/assistant/**` and every file named by `backend.assistant.sources.SOURCE_SPECS`.

- [ ] Write failing tests asserting all reviewed knowledge sources enter the runtime payload and the package generates a credential-free assistant launcher.
- [ ] Run the focused tests and confirm failure for missing knowledge sources/launcher.
- [ ] Implement the minimal builder changes.
- [ ] Run focused tests and the existing bundle tests.
- [ ] Commit the task.

### Task 2: Portable assistant acceptance

**Files:**
- Modify: `tests/test_demo_bundle.py`
- Modify: `scripts/demo_acceptance.py`

**Interfaces:**
- Consumes: assistant endpoints from `backend.api.main`.
- Produces: acceptance report fields proving provider status, non-empty knowledge, and a cited local-evidence answer.

- [ ] Write a failing test for the required assistant route/knowledge/chat checks.
- [ ] Run it and confirm the old acceptance contract fails.
- [ ] Implement exact HTTP checks without external model calls.
- [ ] Run focused and backend assistant tests.
- [ ] Commit the task.

### Task 3: Build, fresh-machine acceptance, and secret scan

**Files:**
- Create locally: versioned bundle directory, ZIP, metadata, and acceptance directory under ignored `runs/`.

**Interfaces:**
- Consumes: committed builder and acceptance scripts.
- Produces: a v2 ZIP with recorded SHA256 and passing fresh extraction acceptance.

- [ ] Build the current frontend and run the full Python/frontend suites.
- [ ] Build a new v2 offline bundle from committed files.
- [ ] Extract it to a new directory and run `accept.py` with Python 3.12.
- [ ] Verify assistant endpoints, local citations, frontend assets, golden scenarios, ZIP integrity, and absence of the known API key or any `sk-` credential pattern.

### Task 4: Replace final D-drive delivery and recording instructions

**Files:**
- Update: final delivery `06_复现与离线包/` runtime ZIP.
- Update: final delivery README and video script.
- Update: outer delivery manifest/ZIP.

**Interfaces:**
- Consumes: accepted v2 ZIP and metadata.
- Produces: one D-drive final-delivery folder and outer ZIP whose hashes match their contents.

- [ ] Copy only the accepted v2 package into the final runtime directory and archive v1 outside the submission folder.
- [ ] Rewrite startup instructions to use `start_with_assistant.ps1` for online model or `start.py` for offline evidence mode.
- [ ] Update the recording script to use the single-port package at `http://127.0.0.1:8000`.
- [ ] Rebuild and verify the outer ZIP and manifests.

### Task 5: Final review

- [ ] Review the complete diff and package inventory against the five review-focus risks.
- [ ] Re-run fresh verification commands and report exact paths, hashes, and remaining limitations.
