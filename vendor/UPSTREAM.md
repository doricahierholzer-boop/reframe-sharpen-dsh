# Vendored upstream: dsh-prompt-rewriter

This directory contains an **unmodified** copy of the `dsh-prompt-rewriter` npm
package, used so the repo is installable offline without asking the user to
install the prompt-rewriter separately.

| | |
|---|---|
| package | `dsh-prompt-rewriter` |
| version | **1.14.0** (published 2026-12-21) |
| source | https://registry.npmjs.org/dsh-prompt-rewriter/-/dsh-prompt-rewriter-1.14.0.tgz |
| repository | https://github.com/huaguoxingkong/dsh-prompt-rewriter |
| license | MIT — `Copyright (c) 2026 dsh-prompt-rewriter contributors` (see `LICENSE`) |
| npm integrity | `sha512-InHcPKWvwKfQhlWc/GCAiiN0Y4SR8YjjFzY66kxLkbDRmPY172jluMNNByQqPmK3hHTo+rMSguTkyNBuGzNDng==` |
| tarball SHA-256 | `1c2968af7041e7d6f19ae1393a4008affc0485a03a89813326a669b82da5273a` |
| tarball SHA-512 (hex) | `2271dc3ca5afc0a7d086559cfc60808a2374638491f188e317363aea4c4b91b0d198f635ef68e5b8c34d07242a3e62b78474e8fab31282e4e4c8d06e1b33439e` |

Vendored on 2026-12-31 from the npm tarball; every upstream file is byte-for-byte
the published package. No source edits were made. Our changes live outside this
directory: `rewriter-rules/` supplies the combined custom rule and `install.py`
sets `ruleSet: custom:reframe-sharpen`.

Read `vendor/dsh-prompt-rewriter/LICENSE`, `NOTICE.md`, `AUTHORS` and
`CHANGELOG.md` for the upstream licence, third-party material notes and
credits. `NOTICE.md` records that some whale-tail contours are MIT
(Copyright (c) 2026 01Virex) and that the DeepSeek brand mark is excluded from
the MIT grant.

## Bundled runtime dependencies

`vendor/dsh-prompt-rewriter/node_modules/` also vendors the three small runtime
dependencies from the local DSH profile's installed tree, so a fresh machine
does not need to download them before the plugin loads:

| package | version | license |
|---|---|---|
| `@deepseek-ai/schemastery` | 3.20.1 | MIT |
| `@deepseek-ai/cosmokit` | 1.10.1 | MIT |
| `@standard-schema/spec` | 1.1.0 | MIT |

Each package keeps its own `LICENSE` and `package.json`.

## Upstream README

The upstream README inside this directory is the 1.14.0 one and mentions
installing from npm or the market. This repository's top-level README is the
install guide for the vendored/offline route.
