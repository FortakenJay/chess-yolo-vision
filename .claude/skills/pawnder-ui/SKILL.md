---
name: pawnder-ui
description: Design rules for every surface this project draws: the coach web page (coach/static/index.html), the e-paper screen (coach/display.py), the OpenCV Board and Camera windows (chessreader/display.py, play.py) and the SVG figures in docs/media. Use when changing layout, colour, type, wording or motion on any of them, or when adding a figure to the docs.
---

# Pawnder UI

The look comes from the LEAK site (chess.jihbinluo.com): near-black canvas, bone and dark-green
board, one green accent, condensed display type, mono labels. Flat, square, quiet.

## Tokens (the `:root` block of `coach/static/index.html` is the source)

| Token | Value | Use |
|---|---|---|
| `--canvas` | `#0d0d0d` | Page background |
| `--surface` / `--surface-2` | `#171717` / `#20201f` | Panels |
| `--line` | `#33322f` | Every border and divider, 1 px |
| `--ink` | `#edeae4` | Text |
| `--muted` / `--fine` | `#aaa69e` / `#77746e` | Secondary text / labels |
| `--bone` | `#e8c9a0` | Moves, squares, the light board squares |
| `--accent` / `--accent-low` | `#2e7d42` / `#1b4a28` | The one accent; dark board squares |
| `--blunder` / `--blunder-text` | `#c4452d` / `#e3745e` | Blunders |
| `--mistake` | `#d98a37` | Mistakes |
| `--threat` | `#d0b43f` | Threat warnings |

Type: **Anton** (display, uppercase, the coach's line), **Instrument Sans** (body), **JetBrains Mono**
(labels, numbers, moves; uppercase with wide tracking for labels). Easing: `cubic-bezier(0.23, 1, 0.32, 1)`.

## Rules

1. **One accent.** Green means "active" or "good". Red, orange and yellow are reserved for blunder,
   mistake and threat. No other hues, no gradients, no shadows, no rounded corners.
2. **The coach's sentence is the hero.** Nothing on the page is larger. Moves inside it are bone.
3. **Labels are mono, uppercase, 11 px, tracked.** Body copy is sentence case.
4. **Numbers are tabular** (`font-variant-numeric: tabular-nums`) so the eval doesn't jitter.
5. **Motion is one thing at a time,** under 450 ms, and off under `prefers-reduced-motion`.
6. **Every control has a visible focus ring** (`outline: 2px solid var(--accent)`), and state is in
   `aria-pressed`, not colour alone.
7. **The page is one file** with no build step and no framework. Keep it that way: a forker should
   be able to read it top to bottom.

## Surfaces

- **Web page** (`coach/static/index.html`): two columns from 960 px, one below. Polls `/api/state`.
- **E-paper** (`coach/display.py`): 800×480, 1 bit. Black and white only, no greys, nothing thinner
  than 2 px, text 18 px or larger. The message auto-shrinks 34→22 px to fit. The ESP32 only copies
  pixels, so layout changes never need a reflash. Check with `GET /display.png`.
- **Board / Camera windows** (`chessreader/display.py`, `play.py`): OpenCV drawing. Tested by
  `tests/test_display.py`; a recorded figure is regenerated with `python tools/make_figures.py`.
- **Docs figures** (`docs/media/*.svg`): same tokens, system-font fallbacks (GitHub strips web
  fonts), solid `#0d0d0d` background so they read in light and dark mode. Each ends with a serif
  italic caption `Fig. N: ...` and the mono sign-off `JIH ET AL., 2026`. Keep text inside its box:
  render the SVG and look before committing.

## Wording on screen

Short, plain, second person. "Play your move. I only speak up when it matters." Say what happened
and what to do: "Can't reach the coach server. In the project folder run `python run.py coach`."
No exclamation marks, no "Oops", no jargon the player didn't ask for (no "centipawns" on screen).
For longer copy use the `jih-et-al-voice` skill.

## Review with the installed UI/UX skills

Restore them once with `npx skills install` (they are listed in `skills-lock.json`). Then:
`better-interface` for a ranked cross-discipline review, `better-accessibility` for keyboard and
ARIA, `better-typography`, `better-colors`, `better-layout`, `better-writing`, `better-ui` for one
discipline each. They review; these tokens and rules decide.
