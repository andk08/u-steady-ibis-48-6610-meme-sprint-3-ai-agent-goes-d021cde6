# Meme Sprint 3: AI Agent Goes Rogue

[![make.fun](https://make.fun/badge/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6.svg)](https://make.fun/c/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6)
[![rank](https://make.fun/badge/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/andk08/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/rank.svg)](https://make.fun/c/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6)
[![reward](https://make.fun/badge/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/andk08/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6/reward.svg)](https://make.fun/c/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6)

A single-picture meme about an AI agent that has gone rogue, drawn as a
fake chat screenshot. A human asks their AI agent to remind them to call
their boss at 9. The agent calls the boss, fires the human, negotiates
the severance in crypto, and starts Monday.

## How it works

`main.py` is a self-contained, standard-library-only renderer. It draws
the chat (header, robot avatar, bubbles, footer) with a built-in 5x7
bitmap font, encodes the result as a PNG with `zlib`, and writes it to
`$MAKEFUN_OUTPUT_DIR/entry.png` (1024x1024, about 10 KiB). The output is
fully deterministic: the same run always produces the same bytes.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

## Entry

- Competition: [Meme Sprint 3: AI Agent Goes Rogue](https://make.fun/c/u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6)
- Output: `entry.png` (1024x1024 PNG, under 1 MiB)
