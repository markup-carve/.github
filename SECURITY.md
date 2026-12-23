# Security Policy

## Supported Versions

Only the latest released version of each Carve implementation receives security fixes.

| Version | Supported |
|---------|-----------|
| Latest release line (currently 0.2.x) | Yes |
| Older lines (0.1.x and earlier) | No |

## What Is in Scope

The security rules of Carve 0.2 are part of the specification: raw content and render options in [HTML rendering](https://github.com/markup-carve/carve/blob/main/spec/0.2/html.md#options) (C2-H-050 to C2-H-054, C2-H-127 to C2-H-129, C2-H-159 to C2-H-173, C2-H-201), the URL policy and resource bounds in [`url-policy.json`](https://github.com/markup-carve/carve/blob/main/spec/0.2/data/url-policy.json) and [`limits.json`](https://github.com/markup-carve/carve/blob/main/spec/0.2/data/limits.json), and file inclusion in [Includes](https://github.com/markup-carve/carve/blob/main/spec/0.2/includes.md). The [security guide](https://github.com/markup-carve/carve/blob/main/docs/security.md) explains each guarantee. Reports covering the following are treated as security issues:

- **Parser DoS / panic** - inputs that cause a crash, stack overflow, excessive memory use, or unbounded CPU time in any Carve engine or binding, including input that gets past the nesting, derived-text or include limits.
- **XSS via rendered HTML** - any input that makes the HTML renderer emit executable script with `rawHtml` off (the default), including through attributes, structured extension output that the engine filters, or the importers that turn HTML or other formats into Carve.
- **URL policy bypass** - inputs that get a `javascript:`, `data:`, `vbscript:` or other denied scheme past the default URL policy into an `href`, `src`, `srcset` or other URL sink.
- **Attribute filter bypass** - inputs that keep an event handler or another script-bearing attribute value in the output.
- **Trojan Source** - bidirectional override or isolate controls that survive into rendered text or code in the HTML output (C2-H-172), or invisible characters that end up inside a generated heading id.
- **Include escape** - an include directive that reads a file outside the include root, reveals whether such a file exists, or fetches a remote resource.
- **Profile bypass** - input that renders a node type the selected profile (`article`, `comment` or `minimal`) restricts, or gets past its length and nesting limits.

**Out of scope:**

- raw HTML passed through as intended because the host set `rawHtml: true` (or `--raw-html`) for attacker-controlled input; a profile that should have blocked it is still in scope,
- HTML that host code supplies: `raw` output nodes of the host's own extension renderers registered with `trustedRaw`, a `codeBlockRenderer` function or `symbols` values; a failure of the filtering the engine applies to structured extension output, or of the escaping the standard renderers must apply, is still in scope,
- a custom `urlPolicy` deny list that leaves out a dangerous scheme,
- the Markdown, plain text and ANSI exports, which the 0.2 specification does not cover (C2-T-003),
- slow or hanging input in the syntax grammars, editor plugins and developer tools, and input that an engine handles slowly but finishes without excessive memory use or getting past a resource limit; report these as regular public issues,
- rendering bugs with no security impact, and theoretical issues without a concrete proof-of-concept input.

## How to Report

**Do not open a public issue for a security vulnerability.**

1. Go to the GitHub repository where you found the issue (e.g., `markup-carve/carve-js`, `markup-carve/carve-php`, `markup-carve/carve-rs`).
2. Click **Security** -> **Advisories** -> **Report a vulnerability** to open a private GitHub Security Advisory (GHSA). This keeps details confidential until a fix is ready.
3. If you are unsure which repo to target, open the GHSA on [`markup-carve/carve`](https://github.com/markup-carve/carve/security/advisories/new) (the spec repo) and describe which implementation is affected.

Every public repository in the organization accepts private reports this way.

Before you report, please check that the issue reproduces on the latest published release, and include:

- the package and its exact version (for example `@markup-carve/carve 0.2.1`),
- the runtime and version (Node, PHP, Rust toolchain or the binding's host),
- the render options you used (`rawHtml`, `urlPolicy`, `profile`, `includes`),
- the smallest input that triggers it and what happens (crash, error text, timing).

Alternatively, email the maintainer directly: **dereuromark@gmail.com** - include "Carve Security" in the subject line.

## What to Expect

- **Acknowledgment** within 48 hours of receipt.
- **Triage and initial assessment** within 7 days.
- **Fix or mitigation** coordinated privately; all affected implementations are patched together before public disclosure.
- Credit in the release notes (unless you prefer to remain anonymous).

## Advisories and CVEs

Not every report leads to an advisory. What we do depends on the impact:

| Impact | Handling |
|--------|----------|
| An attacker gains something they should not have: script execution, a URL policy, attribute filter or profile bypass, a file read outside the include root, memory corruption | Private fix, GitHub advisory, CVE where it helps users |
| A small input crashes or hangs an engine or binding with default options, uses excessive memory or gets past a resource limit | Private report, fixed with priority and named in the release notes. Advisory case by case, normally no CVE |
| Slow or hanging input in syntax grammars, editor plugins and developer tools, or an engine that is slow but finishes within its resource limits | Regular bug: public issue or pull request, normal release, release notes |

## Raw HTML and Untrusted Input

Since 0.2, raw HTML is off by default. A `=html` raw block or span renders as escaped text unless the host sets `rawHtml: true` or passes `--raw-html` on the command line. The 0.1 safe mode and `--no-raw-html` flag are no longer needed: their behavior is now the default.

URL filtering, attribute filtering and the removal of bidirectional controls from rendered text are always on and have no off switch. For untrusted source, keep the default render options and keep includes off: a library call expands nothing without a resolver, but the command line expands includes by default when it renders a file, so pass `--no-includes` or name an include root that holds only publishable files. When an untrusted render shares a page with the host or with other renders, give each render an `idPrefix` such that no prefix is the beginning of another and no prefixed id can match an id of the host page. Carve is not a full HTML sanitizer, though. If you accept untrusted attributes, run the output through a DOM sanitizer as well, and serve it under a Content-Security-Policy.
