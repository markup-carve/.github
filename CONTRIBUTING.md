# Contributing to Carve

Thanks for contributing. Carve is a multi-repo project - this page covers the common workflow across all repos.

## Where to File Issues

| Type | Target repo |
|------|-------------|
| Language spec, grammar, or design | [`markup-carve/carve`](https://github.com/markup-carve/carve) |
| Bug in the TypeScript parser / renderer | [`markup-carve/carve-js`](https://github.com/markup-carve/carve-js) |
| Bug in the Rust parser / renderer / CLI | [`markup-carve/carve-rs`](https://github.com/markup-carve/carve-rs) |
| Bug in the PHP parser / renderer | [`markup-carve/carve-php`](https://github.com/markup-carve/carve-php) |
| Bug in a binding (carve-py, carve-rb, carve-go, carve-wasm) | that binding's repo |
| Editor plugin | the relevant plugin repo |

When in doubt, open the issue in `markup-carve/carve` and it will be redirected.

## The Spec-First / Lockstep Workflow

Carve keeps all implementations in sync with the spec. Before a behavioral change lands anywhere:

1. **Spec first** - the specification and conformance corpus in `markup-carve/carve` (`spec/0.2/`) define the authoritative behavior. Changes to parser behavior that are not covered by the corpus need a corpus addition.
2. **Reference oracle** - `carve-js` is the reference implementation. Its output is what the corpus tests are verified against. If `carve-js` and the corpus disagree, the corpus wins.
3. **Lockstep** - after a spec change, the same behavior ships to `carve-rs` and `carve-php` in the same release cycle. PRs that change behavior in one impl without matching PRs (or at least issues) in the others are generally held until parity can be confirmed.

For pure bug fixes that are unambiguously wrong vs. the existing spec, you can fix directly in the relevant impl repo and note "spec already covers this" in the PR.

## Running Tests

### carve-js (TypeScript)
```sh
git submodule update --init
npm install
npm test
```
Conformance tests: `npx vitest run test/corpus.test.ts`.

### carve-rs (Rust)
```sh
cargo test
cargo run -- --help
```
Conformance tests: `cargo test --test conformance -- conformance::`.

### carve-php (PHP)
```sh
composer install
composer test
```
Conformance tests: `vendor/bin/phpunit tests/Conformance`.

### Bindings (carve-py, carve-rb, carve-go, carve-wasm)
See the individual repo README for build and test instructions - each binding wraps carve-rs and has its own build toolchain.

## Conformance Corpus

The corpus is in `markup-carve/carve` at `spec/0.2/conformance/`. Each engine repo has a copy of it, taken at a pinned spec commit:

| Repo | Corpus copy | Pinned commit |
|------|-------------|---------------|
| `carve-js` | `data/conformance/` | `data/spec-pin.json` and the `spec` submodule |
| `carve-rs` | `spec-conformance/` | `spec-data/SOURCE_COMMIT` |
| `carve-php` | `spec/conformance/` | `spec/PINNED` |

When you add or change behavior:

- Add a corpus case (or update the expected output) in a PR to `markup-carve/carve`.
- Update the pinned commit and the copied spec files together in the impl repo to include the new corpus case. Do not edit the copies by hand.
- PRs that change parser output without a matching corpus update will be asked to add one.

## Commit and PR Guidelines

- One logical change per commit. Descriptive subject line, imperative mood ("Fix fence-in-list parser edge case").
- No "Co-authored-by" or AI-tool signature lines.
- No issue/PR references in the commit message body - put those in the PR description.
- No `@mention` tokens outside fenced code blocks in PR titles, bodies, or commit messages (GitHub auto-notifies real users).
- American English in identifiers, comments, and documentation.

## Code Style

Each repo has its own linter/formatter config:

- **carve-js**: ESLint and TypeScript (`npm run typecheck`, which includes `npm run lint`)
- **carve-rs**: `rustfmt` + Clippy (`cargo fmt`, `cargo clippy`)
- **carve-php**: PHP_CodeSniffer + PHPStan (`composer cs-check`, `composer stan`)

Please run the appropriate checks before opening a PR. CI will catch violations, but it is faster to fix locally.

## Repository Settings

Every repository shares one set of merge, branch-protection and label settings.
[REPOSITORY_BASELINE.md](REPOSITORY_BASELINE.md) records them, says how to apply
them to a new repository before its first merge, and ships a read-only checker
that reports anything out of step.

## Security Issues

See [SECURITY.md](SECURITY.md). Do not open public issues for vulnerabilities.
