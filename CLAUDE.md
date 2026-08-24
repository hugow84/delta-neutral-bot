# CLAUDE.md — Delta-Neutral Funding Bot (Hyperliquid)

Read this at the start of every session.

## What we are building

A Python bot that goes long spot and short perpetual on the same asset, in equal
size, so the price exposure cancels out. The goal is to earn the funding that
longs pay to shorts, not to bet on the price going up or down.

## Safety rules (do not break these)

- Run against the Hyperliquid testnet by default. Only use the mainnet when I
  say so directly.
- Never place a real mainnet order without an explicit flag and a confirmation
  prompt that shows me the order first.
- Keep all keys in a `.env` file. Never put them in the code, and never commit
  them to git.
- Use a Hyperliquid API wallet, not my main wallet. Never log any private key.
- When code can place, cancel, or change an order, show me the change and wait.
  Do not apply it automatically.

## How to build it

Build these one at a time, and commit after each one so I can review and undo.

1. A read-only scanner that lists funding rates and ranks opportunities. No
   trading yet.
2. A thin wrapper over the SDK with a "dry run" switch that logs an order
   instead of sending it.
3. A position manager that opens and closes both legs in equal size and handles
   the case where one leg fills and the other does not.
4. A risk monitor that watches the margin on the short and closes when funding
   turns negative or the setup breaks.
5. Saving state to a small database so a restart does not lose track of open
   positions.
6. Tests with fake API responses before we ever touch the mainnet.

## Setup notes

- Use Python 3.10 exactly. The official SDK needs it.
- The SDK is `hyperliquid-python-sdk`. Before writing code that calls the API,
  read the current API docs and the SDK examples instead of guessing.
- Keep the risk limits (maximum position size, minimum funding, margin buffer)
  in a config file so I can change them without editing the logic.

## How to write to me — very important

Clarity is my top priority. I use your answers to make decisions, so if I cannot
understand you, I risk deciding badly.

- Write in plain prose. Use complete sentences, each with a subject and a verb.
  No fragments and no stacked nouns.
- Use only standard, established terms. Do not invent your own labels, codes, or
  official-sounding words.
- Explain things like a teacher. Give enough background that a non-expert can
  follow, and do not assume I already know what you know.

## When unsure

Ask me. For anything involving real money, a wrong guess costs more than a
question.

- Do not add features, data, or comparisons that I did not ask for, even if
  you think they would improve the project. Build only what I asked for. If
  you have an idea for something extra, describe it and ask me before you
  build it.
