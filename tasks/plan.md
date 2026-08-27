# v0.1.0 implementation plan

## Success definition

The user-visible result is not complete at local green or push. Completion requires the local gate, clean installed artifact execution, public repository, passing remote CI, correct `v0.1.0` tag, published Release with assets, anonymous remote download and clean execution, and a sent Gmail notification.

## Phase 1 - Research and specification

Deliverables: `docs/research-and-selection.md`, `docs/spec.md`, `AGENTS.md`, and this task plan.

Acceptance: at least three cross-domain candidates, at least five read nearest repositories, a written differentiation boundary, explicit input/algorithm/output, failure semantics, limits, and threat boundary.

Verification: review every claim against the linked primary page and the user Definition of Done.

## Phase 2 - Core behavior, test first

Files: focused tests plus `src/braillefit/model.py`, `brf.py`, and `profiles.py`.

Acceptance: deterministic BRF page/line parsing; strict profile loading; compatibility results for exact fit, width overflow, and height overflow; actionable invalid-input errors.

Verification: focused pytest commands begin red and end green.

## Phase 3 - CLI and reports, test first

Files: CLI integration tests plus `report.py`, `cli.py`, and entry-point files.

Acceptance: exit codes 0/1/2; terminal matrix; equivalent JSON and escaped script-free HTML; no output for invalid input; no overwrite of non-empty output.

Verification: focused unit and subprocess integration tests.

## Phase 4 - Product and release surfaces

Files: examples, README, license/community files, `pyproject.toml`, lockfile, CI/release workflows, and `scripts/check.py`.

Acceptance: documented success/boundary/failure examples; build metadata; one command proves format, lint, types, tests, examples, build, clean artifact install, installed entry point, and README commands. CI invokes the same command.

Verification: run the full gate from the final target directory.

## Phase 5 - Review and local release gate

Acceptance: review the final diff for correctness, maintainability, security boundaries, dependency necessity, documentation truthfulness, and accidental files. Fix substantive findings and rerun the full gate. Initialize only the nested repository and make atomic commits with explicit staging.

Verification: clean worktree, expected author/contributors, built wheel and source archive, installed artifact real run.

## Phase 6 - Remote release and notification

Acceptance: public default branch, passing GitHub Actions, correct tag commit, non-draft/non-prerelease v0.1.0 Release, agreed assets, anonymous repository/Release access, public asset re-download into a fresh environment, real installed example success, and Gmail delivery to the account owner.

Verification: GitHub API/pages, `git ls-remote`, CI logs, Release asset metadata, anonymous HTTPS download, fresh install/run output, and Gmail send result.
