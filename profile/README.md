<h1 align="center">markup-carve</h1>

<p align="center">
  <em>Markup that respects humans and parsers.</em>
</p>

---

### Why

- **Visual mnemonics** - syntax resembles its output (`/italic/`, `*bold*`, `{_underline_}`, `{~strike~}`)
- **One way to do things** — no ambiguity, no redundant syntax
- **Learnable in 10 seconds, memorable after 10 days** — designed around how non-technical users actually mark up text
- **No expressive blind spots** — every output is achievable without workarounds
- **Linear parsing** — no backtracking; a reference may come before its definition
- **Safe by spec** — every conformant renderer filters URL schemes and script-bearing attributes, and raw HTML is off by default. If you accept untrusted attributes, [also run a DOM sanitizer](https://github.com/markup-carve/.github/blob/main/SECURITY.md#raw-html-and-untrusted-input)

### Projects

**Language**

| Project | Description |
|---|---|
| [**carve**](https://github.com/markup-carve/carve) | Language definition, design rationale, and quick reference. [Docs →](https://markup-carve.github.io/carve/) |

**Implementations**

| Project | Description |
|---|---|
| [**carve-js**](https://github.com/markup-carve/carve-js) | Reference TypeScript implementation. |
| [**carve-php**](https://github.com/markup-carve/carve-php) | PHP parser and HTML renderer, with converters from Markdown, HTML, BBCode, and Djot. |
| [**carve-php-media-embed**](https://github.com/markup-carve/carve-php-media-embed) | Opt-in carve-php extension — embeds audio/video from 30+ providers via media-embed. |
| [**carve-rs**](https://github.com/markup-carve/carve-rs) | Rust parser and HTML renderer with a `carve` CLI; passes the spec corpus. |
| [**carve-wasm**](https://github.com/markup-carve/carve-wasm) | WASM bindings for carve-rs. *Early.* |
| [**carve-py**](https://github.com/markup-carve/carve-py) | Python bindings (PyO3) over carve-rs; native wheels via maturin, output identical to the carve-rs CLI. |
| [**carve-go**](https://github.com/markup-carve/carve-go) | Pure-Go module (wazero + WASI over carve-rs); no cgo. |
| [**carve-rb**](https://github.com/markup-carve/carve-rb) | Native Ruby gem (magnus over carve-rs). |

**Editor support**

| Project | Description |
|---|---|
| [**intellij-carve**](https://github.com/markup-carve/intellij-carve) | JetBrains IDEs (IntelliJ, PhpStorm, WebStorm, ...): highlighting, live preview, HTML export. |
| [**vscode-carve**](https://github.com/markup-carve/vscode-carve) | VS Code extension — syntax highlighting, snippets, live preview. |
| [**zed-carve**](https://github.com/markup-carve/zed-carve) | Zed editor support. |
| [**emacs-carve**](https://github.com/markup-carve/emacs-carve) | Emacs major mode (`carve-mode`): font-lock highlighting, imenu, outline. |
| [**vim-carve**](https://github.com/markup-carve/vim-carve) | Vim and Neovim support: regex syntax plus Neovim Tree-sitter integration. |
| [**sublime-carve**](https://github.com/markup-carve/sublime-carve) | Sublime Text package (syntax highlighting). |
| [**kate-carve**](https://github.com/markup-carve/kate-carve) | Kate, KWrite and KDevelop syntax highlighting. |
| [**helix-carve**](https://github.com/markup-carve/helix-carve) | Helix editor support (languages.toml + tree-sitter queries). |
| [**obsidian-carve**](https://github.com/markup-carve/obsidian-carve) | Obsidian source and reading views for `.crv` notes. |
| [**orca-carve**](https://github.com/markup-carve/orca-carve) | Orca editor plugin: live preview and source highlighting for `.crv` files. |
| [**tree-sitter-carve**](https://github.com/markup-carve/tree-sitter-carve) | Tree-sitter grammar (highlighting, structural editing). |
| [**carve-lsp**](https://github.com/markup-carve/carve-lsp) | Language server: diagnostics, completion, hover, rename, folding, formatting, and semantic tokens. |

These provide **source-mode** editing: you write Carve markup and get highlighting,
snippets, and a rendered preview side by side.

**Publishing**

| Project | Description |
|---|---|
| [**carve-press**](https://github.com/markup-carve/carve-press) | First-party static site generator for `.crv` content - file-based routing, search, blog, feed, and build-time link and cross-reference validation. Its own documentation site is built with it. [Site &rarr;](https://markup-carve.github.io/carve-press/) |
| [**carve-latex**](https://github.com/markup-carve/carve-latex) | Publication-grade LaTeX and PDF output - a document class, bibliography and index support, for work that has to look typeset rather than rendered. |
| [**carve-sile**](https://github.com/markup-carve/carve-sile) | Carve input for SILE and resilient.sile, for typesetting that needs fine control over the page. |

**Styling and syntax highlighting**

| Project | Description |
|---|---|
| [**carve-css**](https://github.com/markup-carve/carve-css) | The stylesheet for Carve's rendered HTML - admonitions, tab sets, code groups, callouts, figures, footnotes, glossary, index. Scoped under `.carve`, themed by overriding custom properties, in four layers (tokens, core, extensions, print). |
| [**highlightjs-carve**](https://github.com/markup-carve/highlightjs-carve) | highlight.js language definition, as its own package because highlight.js no longer merges new languages into core. UMD and dependency-free. |
| [**pygments-carve**](https://github.com/markup-carve/pygments-carve) | Pygments lexer, found through an entry point - installing it makes `carve` and `crv` working fence words in MkDocs, Sphinx, Zensical and `pygmentize`. |
| [**rouge-carve**](https://github.com/markup-carve/rouge-carve) | Rouge lexer - highlights `.crv` wherever Rouge runs, including GitLab and Jekyll. |
| [**tempest-highlight-carve**](https://github.com/markup-carve/tempest-highlight-carve) | Carve support for `tempest/highlight`, for server-side highlighting of `.crv` source. |

The first styles Carve's *output*; the other four color Carve *source* shown as
a code block. A document usually wants both.

**Integrations**

| Project | Description |
|---|---|
| [**carve-grammars**](https://github.com/markup-carve/carve-grammars) | **WYSIWYG** rich-text editing via Tiptap / ProseMirror, with a Carve serializer for **roundtripping** (Carve &harr; rich text &harr; Carve). Also ships **Prism** and **highlight.js** grammars for web syntax highlighting. |
| [**carve-wysiwyg**](https://github.com/markup-carve/carve-wysiwyg) | Ready-to-use WYSIWYG editor app built on the carve-grammars Tiptap kit — visual editing, a live Carve source pane, and an HTML preview. |
| [**carve-components**](https://github.com/markup-carve/carve-components) | React and Vue `<Carve>` components for rendering Carve in web apps (SSR-safe, safe-by-default HTML). |
| [**laravel-carve**](https://github.com/markup-carve/laravel-carve) | Laravel package (carve-php engine) — Blade directives, a `Carve` facade, a validation rule, and render caching. ([demo app](https://github.com/markup-carve/laravel-carve-demo)) |
| [**symfony-carve**](https://github.com/markup-carve/symfony-carve) | Symfony bundle (carve-php engine) - Twig filters and functions, `carve:render`/`lint`/`fmt`/`convert` console commands, a `ValidCarve` constraint, cache-pool caching, and configurable safe mode. ([demo app](https://github.com/markup-carve/symfony-carve-demo)) |
| [**cakephp-carve**](https://github.com/markup-carve/cakephp-carve) | CakePHP plugin (carve-php engine) - a view helper and `.crv` templates, a validation rule, an ORM behavior, console commands, and render caching. |
| [**wp-carve**](https://github.com/markup-carve/wp-carve) | WordPress plugin (carve-php engine) — live preview, paste, REST API. |
| [**shopware-carve**](https://github.com/markup-carve/shopware-carve) | Shopware 6 plugin (carve-php engine) — Twig filters, CMS element, product/category fields, admin live preview, mail. |
| [**vite-plugin-carve**](https://github.com/markup-carve/vite-plugin-carve) | Vite plugin — import `.crv` documents as rendered HTML. *Early.* |
| [**webpack-loader-carve**](https://github.com/markup-carve/webpack-loader-carve) | Webpack and Next.js loader for build-time `.crv` imports. |
| [**mkdocs-carve**](https://github.com/markup-carve/mkdocs-carve) | MkDocs plugin — render `.crv` documentation pages via carve-py. |
| [**zensical-carve**](https://github.com/markup-carve/zensical-carve) | Zensical, the MkDocs successor - a superfences block plus a whole-page `.crv` preprocessor. |
| [**docusaurus-carve**](https://github.com/markup-carve/docusaurus-carve) | Docusaurus docs plugin for authoring routed documentation pages in `.crv`. |
| [**astro-carve**](https://github.com/markup-carve/astro-carve) | Astro integration — import `.crv` into Astro pages/components as rendered HTML. |
| [**eleventy-carve**](https://github.com/markup-carve/eleventy-carve) | Eleventy (11ty) plugin — `.crv` as a template format with frontmatter. |
| [**hugo-carve**](https://github.com/markup-carve/hugo-carve) | Hugo preprocessor (via carve-go) — convert `.crv` content to HTML pages. |
| [**jekyll-carve**](https://github.com/markup-carve/jekyll-carve) | Jekyll converter plugin — render `.crv` via the carve-lang Ruby gem. |
| [**reveal-carve**](https://github.com/markup-carve/reveal-carve) | reveal.js presentations written in Carve, as a runtime plugin or a static build step. |
| [**tempest-carve**](https://github.com/markup-carve/tempest-carve) | Tempest framework integration, safe by default. |
| [**echo-carve**](https://github.com/markup-carve/echo-carve) | Echo integration, backed by carve-rs through a small C ABI. |
| [**carve-okf**](https://github.com/markup-carve/carve-okf) | Export a Carve document as an Open Knowledge Format bundle. |
| [**carve-pdf**](https://github.com/markup-carve/carve-pdf) | Render Carve to PDF via the `crv2pdf` CLI - headless Chrome (CDP) with a pluggable PHP or JS Carve backend; also emits HTML, Markdown, and text, with batch and watch modes. |
| [**carve-hexapdf**](https://github.com/markup-carve/carve-hexapdf) | Render Carve to PDF via the pure-Ruby HexaPDF engine (over the carve-lang gem). |
| [**pandoc-carve**](https://github.com/markup-carve/pandoc-carve) | Bidirectional Pandoc bridge — export Carve to LaTeX, Typst, DOCX, PDF and every pandoc writer; import anything pandoc reads (DOCX, LaTeX, RST, ...) as Carve. |
| [**pdf-to-carve**](https://github.com/markup-carve/pdf-to-carve) | PDFs and document images → Carve. AI-free for born-digital PDFs, optional vision path for scans; extraction yields validated JSON that a deterministic writer turns into Carve. |
| [**docling-carve**](https://github.com/markup-carve/docling-carve) | Docling documents and JSON to Carve, with provenance, image assets, review diagnostics, and Python, CLI, HTTP, and MCP interfaces. |

**WYSIWYG vs source editing:** the editor plugins above edit Carve *source* with a
read-only preview. For *WYSIWYG* (edit the rendered document directly), use
[**carve-wysiwyg**](https://github.com/markup-carve/carve-wysiwyg), a ready editor
app built on the [**carve-grammars**](https://github.com/markup-carve/carve-grammars)
Tiptap kit, whose serializer **roundtrips** rich text back to Carve source.
(carve-js also ships Markdown/Djot → Carve migration helpers for one-way
conversion.)

**AI / agent tooling**

| Project | Description |
|---|---|
| [**carve-mcp**](https://github.com/markup-carve/carve-mcp) | Model Context Protocol server - authoring, linting, converting and rendering Carve from an agent. |
| [**carve-skill**](https://github.com/markup-carve/carve-skill) | Claude Code / agent authoring skill — front-loads the correct syntax and the Markdown/Djot traps so AI tools write valid Carve the first time. |

**Resources**

| Project | Description |
|---|---|
| [**awesome-carve**](https://github.com/markup-carve/awesome-carve) | Curated list of Carve tools, libraries, and resources. |
| [**carve-bench**](https://github.com/markup-carve/carve-bench) | Cross-engine render performance benchmarks (carve-js / carve-php / carve-rs). |
| [**pandoc-format-fidelity**](https://github.com/markup-carve/pandoc-format-fidelity) | How much of a document survives a conversion: identical AST probes through every pandoc writer and reader, Carve included. |
| [**carve-conformance**](https://github.com/markup-carve/carve-conformance) | Machine-checked models of the parsing rules and cross-format AST compatibility tests, compared against the reference implementations. |

### Install the CLI

```
brew install markup-carve/carve/carve
```

The tap lives in [**homebrew-carve**](https://github.com/markup-carve/homebrew-carve) and also carries `crv2pdf`.
Every implementation above is installable from its own language's registry as well.

### A taste

```crv
# Heading

/italic/  *bold*  {_underline_}  {~strike~}  {=highlight=}

![Photo](img.jpg)
^ Figure 1: caption attaches to the image above

|= Name  |= Role     |
| Ada    | Author    |
| Linus  | Reviewer  |
^ Table caption
```

### Get involved

Issues, ideas, and PRs welcome on any project repo.
Browse [awesome-carve](https://github.com/markup-carve/awesome-carve) for tools and integrations.
