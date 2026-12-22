# Visual novel porting with Ren’Py

[简体中文](README.md) · [Godot skill](https://github.com/keshi77Y/galgame-godot-port) · [Illustrated guide](https://github.com/keshi77Y/galgame-godot-port/tree/artbook) · [PDF](https://raw.githubusercontent.com/keshi77Y/galgame-godot-port/artbook/VN-Porting-Illustrated.pdf) · [Skill instructions in Chinese](skills/galgame-renpy-port/SKILL.md)

This Codex skill guides a visual novel port from a recorded interaction to a reproducible check. It covers Ren’Py dialogue, screens, transforms, custom interpreters, prediction and save restoration. The Chinese field guides cover source-engine behavior, UI fidelity, performance, Android controls, testing and the first QLiE case study.

## Try the offline checks

Run from the repository root with Python 3.11 or later. The fixtures contain only synthetic actions and geometry.

```sh
python skills/galgame-renpy-port/scripts/check_port.py
python -m unittest discover -s tests
```

The first command compares 16 steps and three button rectangles. The tests deliberately introduce faults including stale input, skipped navigation levels and unsafe hit areas. Try a [single injected fault](examples/mistap.json).

```sh
python skills/galgame-renpy-port/scripts/check_port.py --observed examples/mistap.json
```

Expect exit code `1` at step 7. The touch should only handle an empty quick-load slot. The faulty record also advances the event and history counters. Every other row is unchanged to isolate this difference.

For the optional engine model, replace the path in the command below.

```sh
python skills/galgame-renpy-port/scripts/run_probe.py --renpy-sdk "PATH/TO/renpy-sdk"
```

Ren’Py runs an init block during SDK lint in a temporary project. The engine receives only the input sequence. The Python runner checks the resulting state transitions. This exercise does not test actual taps, rendering, persistent saves or the Android build.

## Use with a project

Copy [the skill folder](skills/galgame-renpy-port/) to `~/.agents/skills/galgame-renpy-port/` for a personal installation. For a project, use `.agents/skills/galgame-renpy-port/` at the project root. See [Codex skills](https://developers.openai.com/codex/skills/). Keep the bundled resources together. Ask `$galgame-renpy-port` to trace one interaction in a project you are authorized to use. Preserve a copy of the original behavior, explain mobile layout changes, then compare the resulting events and hit areas.

Use `--contract` and `--observed` with `check_port.py` for independently captured records. See the [expected](skills/galgame-renpy-port/assets/contract.json) and [observed](skills/galgame-renpy-port/assets/observed.json) formats. The optional `check_ui.py` requires Pillow and compares aligned opaque PNG captures. Check a small region separately from a full frame. A match cannot establish branch correctness or natural unlocks.

## Scope and license

The [Android study](https://github.com/keshi77Y/renpy-godot-porting-study) covers two implementations of one QLiE title. Each additional game needs independent verification. This repository contains no game assets, proprietary conversion pipeline or device logs.

[Download the main branch ZIP](https://github.com/keshi77Y/galgame-renpy-port/archive/refs/heads/main.zip) for the small standalone package. The original guides, scripts and synthetic fixtures are available under the [MIT license](LICENSE). The separately hosted illustrations, character designs and PDF are outside that license. See [contributing](CONTRIBUTING.md) for a minimal issue report.
