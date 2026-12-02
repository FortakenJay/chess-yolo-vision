# Chess YOLO Vision

A camera that watches a real chess board, an engine that judges each move, and a coach that speaks
up when it matters. The engine and the AI are sockets: swap either without touching the rest.

![Fig. 4: the pipeline](media/system.svg)

## Start here

| You are | Read, in order |
|---|---|
| New, and want to see it run | [Setup](humans/Setup.md) part 1: five minutes, no hardware |
| Bringing your own engine | [Plug in your engine](humans/Plug-in-your-engine.md) |
| Forking this for a club | [Fork guide](humans/Fork-guide.md) |
| Setting up the camera | [Setup](humans/Setup.md) part 3, then [Hardware](humans/Hardware.md) |
| A coding agent | [`llm/INDEX.md`](llm/INDEX.md), then the `_domain` file for what you are changing |

## Pages

| Page | What is in it |
|---|---|
| [Setup](humans/Setup.md) | From a fresh clone to a coached game, with pictures |
| [Plug in your engine](humans/Plug-in-your-engine.md) | Three routes to replace Stockfish, the contract, the 13 checks |
| [Pick your AI](humans/Pick-your-AI.md) | A free Gemini key in two minutes; any other provider; what the AI may say |
| [The coach](humans/The-coach.md) | Running it, the web page, when it speaks, the HTTP interface |
| [Play a game](humans/Play-a-game.md) | Every command and key, fixing a misread |
| [Hardware](humans/Hardware.md) | The camera board, the e-paper screen, the network, camera speed |
| [How it works](humans/How-it-works.md) | How a move is read from pixels, step by step, with the maths |
| [Architecture](humans/Architecture.md) | The four packages, the path of one move, who imports whom |
| [Configuration](humans/Configuration.md) | Every setting in `config.yaml` |
| [Testing](humans/Testing.md) | The test suite, the replay harness, measured results |
| [Development](humans/Development.md) | Tooling, CI/CD, verifying a change, code structure |
| [Troubleshooting](humans/Troubleshooting.md) | Symptoms and fixes |
| [Fork guide](humans/Fork-guide.md) | The map, what to make your own, what you can delete |
| [Decision log](humans/Decision-log.md) | What was chosen, what was considered, why |
| [Series log](humans/Series-log.md) | The build as episodes: each bug, its fix, its commit |

## Navigate the code

- The graph: [`graphify-out/GRAPH_REPORT.md`](../graphify-out/GRAPH_REPORT.md) lists the most connected
  parts of the code. Open `graphify-out/graph.html` in a browser to click through it.
- The file map for agents: [`llm/FILEMAP.md`](llm/FILEMAP.md).

*Jih et al., 2026*
