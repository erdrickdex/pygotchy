# PyGotchy

A virtual pet simulator inspired by the classic Tamagotchi, built entirely in Python and played in the terminal.

> **Work in Progress** — This project is actively being developed and improved.

## About

**PyGotchy** is my final project submission for Code in Place 2026. It's a terminal-based virtual pet that you can feed, play with, hydrate, put to sleep, and clean — all through keyboard controls. Neglect your pet and its health will deteriorate. Take good care of it and watch it thrive!

## How to Play

Once started, you'll be greeted with a splash screen, then prompted to name your pet. After that, the game loop begins:

| Key | Action     |
|-----|------------|
| `1` | Feed       |
| `2` | Play       |
| `3` | Give water |
| `4` | Sleep      |
| `5` | Clean      |
| `Q` | Quit       |

Your pet has six stats — **Health**, **Hunger**, **Thirst**, **Energy**, **Happiness**, and **Cleanliness** — that decay over time. Keep them topped up or your pet will get sick and eventually... well, don't let that happen.

## Tick Duration & Time Manipulation

The game runs on a **tick-based system** controlled by the `TICK_DURATION` constant (in seconds). Each tick triggers stat decay, random events, and age progression.

- **Default:** `TICK_DURATION = 10` (one tick every 10 seconds)
- **For testing/debugging:** Lower the value (e.g., `1`) to speed things up significantly.
- **For a more realistic pace:** Increase it (e.g., `3600` for one tick per hour).

This makes it easy to test the full lifecycle of a pet without waiting hours.

## Libraries Used

| Library                                          | Purpose                                                            |
|--------------------------------------------------|--------------------------------------------------------------------|
| [blessed](https://pypi.org/project/blessed/)     | Terminal UI — cursor control, colors, and real-time key input      |
| [pygame](https://pypi.org/project/pygame/)       | Sound effects via `pygame.mixer` (plays `.wav` files)              |
| `time`                                           | Delays (`time.sleep`) and tracking action cooldowns                |
| `datetime`                                       | Displaying the current date and time on screen                     |
| `random`                                         | Random cry sounds and random events                                |

## Built with Gemini & Antigravity

This project was developed with the assistance of **Google Gemini** and **Antigravity IDE** for brainstorming and debugging throughout the development process.

## Planned Features

- **Evolution system** — Pets evolve into different forms based on how well you care for them, unlocking new appearances and abilities over time.
- **More species** — Additional pet species beyond Cyber-cat, each with unique ASCII art, stats, and personality traits.
- **AI sprite generator** — Use AI to procedurally generate random species sprites, so every playthrough can feature a one-of-a-kind pet.

> **Note:** Sound effects are optional. The game will run fine without `.wav` files — it gracefully handles missing audio.
