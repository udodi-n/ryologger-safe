"""RYOLOGGER Safe Edition: a visible, local input demonstration.

Only characters deliberately typed at this program's own ``demo>`` prompt are
recorded, and each change is written to log.txt immediately. It does not read
keyboard input from other applications.
"""
from pathlib import Path
import codecs
import os
import sys

from sysinfo import get_system_info

PROJECT_DIR = Path(__file__).resolve().parent
LOG_FILE = PROJECT_DIR / "log.txt"
PROMPT = "demo> "


class LiveLog:
    """Keep log.txt in sync with completed lines plus the current input line."""

    def __init__(self, path):
        self.path = path
        existing = path.read_text(encoding="utf-8") if path.exists() else ""
        if existing and not existing.endswith("\n"):
            existing += "\n"
        self.committed = existing
        self.current = ""
        self.lines_completed = 0
        self._write()

    def _write(self):
        # Rewriting keeps multibyte characters and backspaces consistent.
        self.path.write_text(self.committed + self.current, encoding="utf-8")

    def type_char(self, char):
        self.current += char
        self._write()

    def backspace(self):
        if not self.current:
            return False
        self.current = self.current[:-1]
        self._write()
        return True

    def commit_line(self):
        self.committed += self.current + "\n"
        self.current = ""
        self.lines_completed += 1
        self._write()

    def discard_current(self):
        self.current = ""
        self._write()


def show_startup_info():
    print("RYOLOGGER Safe Edition - local input demonstration")
    print(f"Project directory: {PROJECT_DIR}")
    print(f"Output file: {LOG_FILE}")
    print("System information:")
    for name, value in get_system_info().items():
        print(f"  {name}: {value}")
    print()
    print("Only text you type at the 'demo>' prompt below is recorded.")
    print("Every keystroke is saved to log.txt immediately; Backspace removes")
    print("the last character and Enter starts a new line.")
    print("Type /quit and press Enter, or press Ctrl+C / Ctrl+D, to stop.")
    print()


def handle_character(char, live, echo):
    """Apply one character to the live log. Returns (status, keep_running)."""
    if char in ("\x03", "\x04"):
        print()
        message = "Interrupted. Exiting." if char == "\x03" else "Input closed. Exiting."
        print(message)
        return "stop"
    if char in ("\r", "\n"):
        if live.current.strip() == "/quit":
            live.discard_current()
            print()
            print("Exiting.")
            return "stop"
        live.commit_line()
        print()
        print(f"Saved line {live.lines_completed} to {LOG_FILE}")
        print(PROMPT, end="", flush=True)
        return "continue"
    if char in ("\b", "\x7f"):
        if live.backspace() and echo:
            print("\b \b", end="", flush=True)
        return "continue"
    if char.isprintable():
        live.type_char(char)
        if echo:
            print(char, end="", flush=True)
    return "continue"


def discard_escape_sequence(fd):
    """Ignore arrow/function-key escape sequences in the interactive prompt."""
    import select

    if not select.select([fd], [], [], 0.05)[0]:
        return
    second = os.read(fd, 1)
    if second in (b"[", b"O"):
        while select.select([fd], [], [], 0.05)[0]:
            nxt = os.read(fd, 1)
            if not nxt or 0x40 <= nxt[0] <= 0x7E:
                return


def run_session(live):
    decoder = codecs.getincrementaldecoder("utf-8")("replace")

    if sys.stdin.isatty() and os.name == "nt":
        import msvcrt

        print(PROMPT, end="", flush=True)
        while True:
            char = msvcrt.getwch()
            if char in ("\x00", "\xe0"):  # special key prefix
                msvcrt.getwch()
                continue
            if handle_character(char, live, echo=True) != "continue":
                return

    if sys.stdin.isatty():
        import termios
        import tty

        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            # cbreak affects only this program's own terminal input, not global input.
            tty.setcbreak(fd, termios.TCSADRAIN)
            print(PROMPT, end="", flush=True)
            while True:
                data = os.read(fd, 1)
                if not data:
                    print()
                    print("Input closed. Exiting.")
                    return
                if data == b"\x1b":
                    discard_escape_sequence(fd)
                    continue
                for char in decoder.decode(data):
                    if handle_character(char, live, echo=True) != "continue":
                        return
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

    # Non-interactive stdin (for example, piped test input): still process
    # one character at a time so log.txt updates are immediate.
    print(PROMPT, end="", flush=True)
    while True:
        data = sys.stdin.buffer.read(1)
        if not data:
            print()
            print("Input closed. Exiting.")
            return
        for char in decoder.decode(data):
            if handle_character(char, live, echo=False) != "continue":
                return


def main():
    show_startup_info()
    live = LiveLog(LOG_FILE)
    try:
        run_session(live)
    except KeyboardInterrupt:
        print()
        print("Interrupted. Exiting.")
    finally:
        if live.current:
            print(
                f"Stopped. {live.lines_completed} completed line(s) and current "
                f"input recorded in {LOG_FILE}"
            )
        else:
            print(f"Stopped. {live.lines_completed} line(s) recorded in {LOG_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
