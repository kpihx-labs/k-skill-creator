---
name: <skill-name>
description: >
  <One or two sentences: what this skill does and exactly when to load it.
  Include concrete trigger phrases so an agent knows when to reach for it.>
license: Apache-2.0
metadata:
  author: KpihX
  scope: <agent-governance | content-authoring | templates-workflow | operations-visual | web | infra>
allowed-tools: Bash, Read, Write, Edit
---

# <Skill name>

> **Related skills:** `k-ui` for any visual, slide, LaTeX or PDF output;
> `k-presentation`, `k-tex`, `k-pdf` per output domain.

## Role

<What the skill owns, where the source of truth lives, and what it never does.>

## Design Kernel & Zero-PII Gate (GRAVE)

Applies to every skill; mandatory when `scope` touches `content-authoring`,
`templates-workflow`, `operations-visual` or `web`:

1. **k-ui Law 5 - Zero Cherry-Picking + Controlled Thematic Accent Adaptation:**
   adopt π-ui all-or-nothing (D1 Obsidienne / L1 Brume surfaces, T3 Net,
   4px / 8px radii, 2-token adaptive SVG logo, live animated π canvas with
   4-corner emergence and shared `shape:pi`, OS-first theme toggle with
   `localStorage('pi-ui-theme')`, glassmorphic mobile drawer). For a thematic
   project, tint only `--k-accent` / `--logo-accent`; never break the form.
2. **Litote discipline (k-ui Law 1):** 1 heading + 1 short line per card,
   1-2 focal points per slide. Detail goes to `## Notes` or `.k-reveal`.
   Presentation skills MUST declare `engine: pi-ui-html | pptx` in README.md
   and RULES.md and use `k-presentation/scripts/litote.py` with LOCKED caps
   (6 words/line, 6 lines, 6 bullets, 36 body words, 2 focal points). Never
   silently relax caps; the sole exception is an audited `density_exception:`
   in RULES.md + `--allow-density-exception` on a template-bound pptx deck.
3. **Zero PII / zero secrets:** no personal names, signatures, family photos,
   private documents, emails, phone numbers, API keys, `.env` files or
   literal `/home/<user>` paths in docs, scripts or fixtures. Use `$HOME` and
   synthetic fixtures. Run `python3 k-skill-creator/scripts/check_skill_pii.py .`
   before publishing.
4. **Zero em-dash (U+2014)** in UI text, code, docs, commit messages, slides,
   LaTeX or PDFs. Forbid AI-cliche accents (`indigo`, `violet`, `purple`,
   neon glows, heavy drop shadows, flat `#000` / `#fff` grounds).

## Workflow

1. <Read the source of truth and binding rules.>
2. <Declare the output engine when relevant.>
3. <Execute, then verify by rendering or running the check target.>
4. <Report honestly what changed and what remains manual.>

## Structure

- `SKILL.md` at root (this file), one H1 heading, valid YAML frontmatter
- `scripts/` for executable files, `assets/` for support files,
  `references/` for documentation, `tests/` for non-regression checks
- `references/insights.md` initialized at creation (mandatory)
- `LICENSE.txt` preserved verbatim when forking an upstream baseline

## Insights Discipline (mandatory)

- Read `$HOME/.agents/skills/<skill-name>/references/insights.md` before non-trivial work in this skill domain.
- Update `$HOME/.agents/skills/<skill-name>/references/insights.md` at the end of the task with durable lessons (mistakes to avoid, validated fixes, and anti-repeat guidance).
- Keep insights autonomous and evolutionary: add/refine/restructure entries proactively to prevent repeated errors.
