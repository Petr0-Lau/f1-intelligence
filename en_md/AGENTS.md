# F1 Intelligence repository rules

## Authority

- Product and acceptance requirements: `01 Product/` and `06 Roadmap/`.
- Architecture and data contracts: `02 Architecture/`.
- Source and Agent-Reach findings: `03 Sources/`.
- Consequential choices: `05 Decisions/DECISIONS.md`.
- This repository root is the single project knowledge-base folder; no separate Obsidian vault was found during the initial audit.

## Working rules

- Preserve the Story-first model: source content is evidence; Story is the user-facing object.
- Keep Agent-Reach behind `backend/sources/`; business code must consume internal `RawContent`, never Agent-Reach output directly.
- Prefer RSS and official feeds before webpage/browser extraction.
- Do not store secrets in the repository. Use environment variables or local ignored files.
- Schema changes require a numbered SQL migration and an updated `02 Architecture/DATA_MODEL.md`.
- AI outputs must be structured, validated, versioned, and logged without secrets or full third-party article text.
- False Story merges are worse than duplicate Stories; uncertain matches must remain separate.
- Do not add accounts, payments, social features, live timing, telemetry, or other items listed as V1 non-goals.

## Checks

```bash
python3 -m pytest -q
python3 -m compileall backend
```

Run the API locally with:

```bash
python3 -m uvicorn backend.main:app --reload
```

## Evidence labels

Use `verified`, `inferred`, `unverified`, or `not applicable` in docs and handoffs. A local fixture, build, preview, or static check is not live-provider, device, browser, or production validation.

## Knowledge base

The repository root is the single Obsidian Vault. Start with [[PROJECT]]; use [[SOURCE_AUTHORING]] for source changes and [[CODE_MAP]] for implementation entry points.

## Related

[[PROJECT]] · [[README]] · [[SOURCE_AUTHORING]] · [[CODE_MAP]] · [[V1_ACCEPTANCE]]
