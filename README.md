# RYOLOGGER Safe Edition

## What RYOLOGGER is

RYOLOGGER is an educational Python research project. The original implementation
demonstrates how a program can collect basic system information, listen to
keyboard events system-wide, save captured text to a log, report it to a webhook,
and install itself to run at login or startup in the background. Those techniques
can be intrusive and are exactly what this safe edition does **not** do.

## What this safe edition is

This is a separate, nerfed edition of RYOLOGGER. It keeps the harmless
educational parts — system information, Python environment setup, and a visible
input-handling demo — while removing monitoring and persistence.

| Original research implementation | Safe edition |
| --- | --- |
| Listens to keyboard input system-wide | Reads only its own visible `demo>` prompt |
| Sends collected text to a webhook | Makes no network requests |
| Installs systemd/scheduled-task startup | Runs only when launched manually |
| Runs in the background and restarts | Stays visible and exits cleanly |
| Copies files to `~/system-exec` | Writes only inside `ryologger-safe/` |

The original research implementation is left untouched in its own project
location. This edition is not a replacement for it.

## Install and run

Requires Python 3.8 or newer. From this `ryologger-safe` directory, run:

```bash
git clone https://github.com/udodi-n/ryologger-safe
cd ryologger-safe
python3 launch.py      # Linux/macOS
python launch.py       # Windows
```

`launch.py` creates and reuses a `.venv` virtual environment **inside this
directory** and then starts `app.py` in the foreground. No third-party packages
are needed, so nothing is downloaded or installed from the network. The
dependencies are declared in `requirements.txt`.

## What information is collected

- During startup: operating system name, OS release, and Python version.
- During the demo: only printable text that the user deliberately types at the
  `demo>` prompt. Every keystroke is written to `log.txt` immediately, Backspace
  removes the last character from `log.txt`, and Enter finishes the line.

No keyboard input from other applications, terminals, or the rest of the
system is accessed. The prompt reads only its own terminal input while visible
in the foreground.

## Where output is stored

Everything is written to `log.txt` inside this `ryologger-safe` directory:

```text
ryologger-safe/log.txt
```

The exact absolute output path is printed when the program starts and when it
stops. Nothing is written outside this project directory.

## How to stop it

- Type `/quit` and press Enter.
- Or press `Ctrl+C`.
- Or send end-of-input with `Ctrl+D` (Linux/macOS).

The program stays visible while running, runs only when launched manually, and
exits cleanly without restarting itself.

## Features intentionally removed

The following functionality from the original research implementation was
removed rather than disabled by configuration:

- Webhook integrations and all remote transmission (`requests` removed).
- Task Scheduler (`schtasks`) and systemd user service integration.
- Automatic execution on login or system startup.
- Background persistence, daemons, and automatic restart.
- Creation of the `system-exec` directory in the user's home directory.
- Moving or installing project files outside the project directory (`mover.py` removed).
- Global keyboard monitoring and collection of input from other applications
  (`pynput` removed).

## Files

- `launch.py` - creates the local `.venv` and launches `app.py` in the foreground.
- `app.py` - visible local live-input prompt; updates `log.txt` on every keystroke.
- `sysinfo.py` - basic platform information.
- `requirements.txt` - notes that only the standard library is used.
- `log.txt` - local output file for text typed at the prompt.
