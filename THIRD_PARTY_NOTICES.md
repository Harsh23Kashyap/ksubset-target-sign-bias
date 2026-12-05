# Third-party notices

## Unslop

The site's visual review used Unslop by Damir Sokolovsky (https://github.com/heydamir/unslop, https://heydamir.design/unslop), commit 620163e, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Its signs list, `skills/unslop/references/signs.md`, was the checklist for `website/UNSLOP_REVIEW.md`. No Unslop text or code is copied into the site.

## Build tools for the site

`website/` is built with Vite 7.3.8 (MIT) and type-checked with TypeScript 5.9.3 (Apache-2.0). Both are build-time dependencies listed in `website/package.json`. The only part of either in `website/dist/` is the short module-preload helper that Vite adds to the built script (MIT).

## Python dependencies

The study code runs on torch 2.6.0 (BSD-3-Clause) and numpy 2.2.6 (BSD-3-Clause), and the tests use pytest 9.0.2 (MIT), all pinned in `environment/uv.lock`. They are installed by `uv sync`, not copied into this package.

## The paper's code

The released code for the paper (https://github.com/UCLA-StarAI/SIMPLE, commit f7a9888) is under a noncommercial research-use license. It was read, not run, and none of it is copied into this package's public files.
