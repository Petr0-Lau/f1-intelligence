# Headline presentation benchmark — 2026-08-31

Status: `verified` for the observed production API snapshot; this is a display-quality benchmark, not a claim that the fallback generates equivalent Chinese headlines.

## Evidence set

Source: production `GET /api/stories?section=latest&limit=50`, sampled 2026-08-31.

| Check | Baseline |
| --- | ---: |
| Latest cards examined | 50 |
| Chinese title ends in `相关报道出现新进展` or `合同谈判出现新进展` | 45 (90.0%) |
| Generic cards whose Chinese dek repeated the same template | 45 (100.0%) |
| Generic cards with a non-empty source title already returned as `title_en` | 45 (100.0%) |

The wider production snapshot had 1,820 generic titles among 2,190 Stories (83.1%). Its source titles include English, Portuguese, and X posts. A deterministic keyword expansion cannot safely turn that multilingual set into factual Chinese titles while AI rewriting is disabled.

## Acceptance rule for experiment 006

For a card using one of the two generic fallback templates:

1. retain the existing Chinese title and status;
2. show the existing `title_en` under the explicit `原始标题` label instead of a duplicated Chinese dek;
3. do not alter the stored Story, ranking, source evidence, or API response.

For all other cards, preserve the existing `导语` behaviour. The experiment is accepted only if type checking and desktop/mobile browser checks confirm this split, with no relevant console error.
