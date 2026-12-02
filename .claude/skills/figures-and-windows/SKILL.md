---
name: figures-and-windows
description: Design rules for what this project draws: the OpenCV Board and Camera windows (chessreader/display.py, play.py) and the SVG figures in docs/media. Use when changing layout, colour, type or wording in either window, or when adding or editing a figure in the docs.
---

# Figures and windows

The look comes from the LEAK site (chess.jihbinluo.com): near-black canvas, bone and dark-green
board, one green accent, condensed display type, mono labels. Flat, square, quiet.

## Tokens

| Token | Value | Use |
|---|---|---|
| canvas | `#0d0d0d` | Figure background |
| surface | `#171717` | Boxes |
| line | `#33322f` | Every border, 1.5 px |
| ink | `#edeae4` | Text |
| muted / fine | `#aaa69e` / `#77746e` | Secondary text / labels |
| bone | `#e8c9a0` | Code, file names, light squares |
| accent / accent-low | `#2e7d42` / `#1b4a28` | The one accent (the socket); dark squares |
| warning hues | `#c4452d` `#d98a37` `#d0b43f` | Reserved for blunder, mistake, threat. Not decoration |

Type: Anton (display, uppercase), Instrument Sans (body), JetBrains Mono (labels, code).

## SVG figures (`docs/media/*.svg`)

1. Solid `#0d0d0d` background, so the figure reads in GitHub's light and dark modes.
2. System-font fallbacks in every `font` stack: GitHub strips web fonts.
3. One accent. A dashed green box means "swappable". A grey dashed box means "optional".
4. Every figure ends with a serif italic caption, `Fig. N: ...`, and the mono sign-off
   `JIH ET AL., 2026`. Numbers follow the README: 1 camera, 2 Board window, 3 pipeline, 4 engine socket.
5. Text stays inside its box. Render the SVG and look at it before committing; long mono strings
   are the usual overflow.
6. `<title>` and `<desc>` say what the figure shows, for screen readers.

## The two windows (`chessreader/display.py`, `play.py`)

- Drawn with OpenCV, so colours are BGR tuples in `display.py`. Reuse the named ones.
- The Board window is the camera's own image, flattened. Overlays stay thin and few: a soft tint for
  the last move, dots for what the camera sees, numbered badges only while a question is open.
- The panel under the board: the evaluation is the largest thing, then the best move. Status text
  says what the program is doing in the player's words.
- `tests/test_display.py` pins the rendering. `python tools/make_figures.py sessions/<folder>` redraws
  the README's two real figures from a recorded game.

## Wording

Short, plain, second person. Say what happened and what to do next: "Something is covering the
board." No exclamation marks, no jargon the player didn't ask for. For longer copy use the
`jih-et-al-voice` skill.

## Review

`npx skills install` restores the UI/UX review skills listed in `skills-lock.json` (`better-*`,
`interface-review`, `teardown`). They review; these rules decide.
