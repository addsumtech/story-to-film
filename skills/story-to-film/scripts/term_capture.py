#!/usr/bin/env python3
"""Record a real terminal into timestamped rows of styled text. Requires POSIX and pyte."""
# Adapted from https://github.com/addsumtech/topic-to-video at 29149f52.
# Copyright (c) 2026 Leo-Lyu, addsumtech. MIT, see LICENSE-topic-to-video.txt.
import argparse
import json
import os
import pty
import re
import select
import signal
import struct
import sys
import time

# kitty keyboard-protocol and other private queries pyte does not parse (it printed their final byte as text), and
# xterm's key-mode sets (CSI > 4 ; 2 m, modifyOtherKeys, sent by Claude Code at start): pyte reads them as SGR 4 and
# underlined every cell after them (Claude film, 2026-12-04)
_PRIVATE = re.compile(rb"\x1b\[[<>=?][0-9;]*[uqcm]")
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}")


def _screen(cols, rows, fd):
    import pyte

    class Screen(pyte.Screen):
        def report_device_status(self, *a, **k):     # pyte rejects the private form (CSI ? 6 n) a TUI asks
            k.pop("private", None)
            return super().report_device_status(*a, **k)

        def write_process_input(self, data):          # answer the program's own queries (cursor position)
            os.write(fd, data.encode())

    return Screen(cols, rows)


def frame(scr, t):
    """The grid as rows of runs: [[text, {fg, bg, b, i, u, r}], ...]; wide characters are their own run with w: 2."""
    out = []
    for y in range(scr.lines):
        row, runs, x = scr.buffer[y], [], 0
        while x < scr.columns:
            c = row[x]
            st = {"fg": c.fg, "bg": c.bg}
            for k, a in (("b", "bold"), ("i", "italics"), ("u", "underscore"), ("r", "reverse")):
                if getattr(c, a):
                    st[k] = 1
            wide = x + 1 < scr.columns and row[x + 1].data == "" and c.data != ""
            if wide:
                st["w"] = 2
            ch = c.data or " "
            if runs and runs[-1][1] == st and not wide and "w" not in runs[-1][1]:
                runs[-1][0] += ch
            else:
                runs.append([ch, st])
            x += 2 if wide else 1
        out.append(runs)
    return {"t": round(t, 3), "cursor": [scr.cursor.x, scr.cursor.y, 0 if scr.cursor.hidden else 1], "rows": out}


def _cells(runs):
    out = []
    for text, st in runs:
        if st.get("w"):
            out.append([text, st])
        else:
            out.extend([ch, dict(st)] for ch in text)
    return out


def _runs(cells):
    runs = []
    for ch, st in cells:
        if runs and runs[-1][1] == st and "w" not in st:
            runs[-1][0] += ch
        else:
            runs.append([ch, st])
    return runs


def replace(fr, pairs):
    """Swap each A for B in a frame's text, cell for cell, in the style A started with (B padded with spaces to A's
    width; B wider than A fails: the cells after it belong to something else)."""
    for a, b in pairs:
        if len(b) > len(a):
            raise ValueError("--replace %r=>%r: the new text is longer than the old; it would not fit its cells" % (a, b))
        b = b + " " * (len(a) - len(b))
        for y, runs in enumerate(fr["rows"]):
            cells = _cells(runs)
            line = "".join(c[0] for c in cells)
            i = line.find(a)
            while i >= 0:
                st = dict(cells[i][1])
                for k, ch in enumerate(b):
                    cells[i + k] = [ch, dict(st)]
                line = "".join(c[0] for c in cells)
                i = line.find(a, i + len(b))
            fr["rows"][y] = _runs(cells)
    return fr


CONFIRM_KEYS = {"\r", "\n", "\r\n", "y", "Y", "yes\r", "y\r", "Y\r"}
UPDATE_PROMPT = re.compile(r"\b(update|upgrade)\b[^\n]{0,80}(\?|\bnow\b|\bavailable\b)|\bnew version\b", re.I)


class KeyRefused(Exception):
    """A key that would have confirmed a program's self-update."""


def screen_text(scr):
    return "\n".join(scr.display)


def capture(cmd, cols=100, rows=30, cwd=None, wait=6.0, keys=(), typed="", type_at=None, type_every=0.06,
            keep_env=False):
    env = dict(os.environ) if keep_env else {k: os.environ[k] for k in ("HOME", "PATH", "LANG", "USER", "LOGNAME", "SHELL")
                                             if k in os.environ}
    env.update(TERM="xterm-256color", COLORTERM="truecolor", COLUMNS=str(cols), LINES=str(rows))
    if os.path.basename(cmd[0]) == "claude":
        # Claude Code counts a fullscreen launch that ends "before it was healthy" (a capture always does) as a crash,
        # and after two turns fullscreen off for every later session on the machine; this override skips that canary
        env["CLAUDE_CODE_NO_FLICKER"] = "1"
    env.setdefault("LANG", "en_US.UTF-8")
    import pyte
    pid, fd = pty.fork()
    if pid == 0:
        try:
            if cwd:
                os.chdir(cwd)
            os.execvpe(cmd[0], cmd, env)
        finally:
            os._exit(127)
    import fcntl
    import termios
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
    scr = _screen(cols, rows, fd)
    stream = pyte.ByteStream(scr)
    events = sorted([(float(k[0]), k[1], False, k[2] if len(k) > 2 else None) for k in keys] +
                    [((type_at if type_at is not None else wait) + i * type_every, ch, True, None)
                     for i, ch in enumerate(typed)])
    end = max([wait] + [e[0] + 0.6 for e in events])
    frames, t0, ei, pending, typed_before, refused = [], time.time(), 0, None, False, None

    def drain(timeout=0.02):
        """Feed everything the program has written so far (up to `timeout` s of waiting); False once it has exited."""
        while True:
            r, _, _ = select.select([fd], [], [], timeout)
            if not r:
                return True
            try:
                data = os.read(fd, 65536)
            except OSError:
                return False
            if not data:
                return False
            stream.feed(_PRIVATE.sub(b"", data))
            timeout = 0

    try:
        while True:
            now = time.time() - t0
            if now >= end:
                break
            if pending is not None and now >= pending:
                drain(0)
                frames.append(frame(scr, now))
                pending = None
            if ei < len(events) and now >= events[ei][0]:
                if events[ei][2] and typed_before:
                    drain(0)                       # the screen with the last character drawn: a full interval after it
                    frames.append(frame(scr, now))
                if not events[ei][2]:
                    drain(0)
                    shown = screen_text(scr)
                    if events[ei][1] in CONFIRM_KEYS and UPDATE_PROMPT.search(shown):
                        refused = KeyRefused("the program is asking to update itself; %r was NOT pressed (it would run an "
                                         "installer on this machine). Start it with its update check off, or answer "
                                         "the prompt's 'skip'. Screen: %s" % (events[ei][1], " ".join(shown.split())[:200]))
                        break
                    expect = events[ei][3]
                    if expect and expect.lower() not in shown.lower():
                        print("term_capture: key %r at %.1f s skipped: %r is not on screen" % (events[ei][1], events[ei][0], expect),
                              file=sys.stderr)
                        ei += 1
                        continue
                os.write(fd, events[ei][1].encode())
                if events[ei][2]:
                    typed_before = True
                    if not any(e[2] for e in events[ei + 1:]):
                        pending = now + type_every     # after the last character, the same interval
                ei += 1
            if not drain(0.02):
                break
        frames.append(frame(scr, time.time() - t0))
    finally:
        # leave the way a person would (Ctrl-C twice), and only then by signal
        for sig in (None, None, signal.SIGTERM, signal.SIGKILL):
            try:
                if sig is None:
                    os.write(fd, b"\x03")
                else:
                    os.kill(pid, sig)
                end = time.time() + 1.0
                while time.time() < end:
                    if os.waitpid(pid, os.WNOHANG)[0]:
                        break
                    time.sleep(0.05)
                else:
                    continue
                break
            except (OSError, ChildProcessError):
                break
    os.close(fd)
    if refused:
        raise refused
    return frames


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--out", required=True)
    parser.add_argument("--cwd")
    parser.add_argument("--cols", type=int, default=100)
    parser.add_argument("--rows", type=int, default=30)
    parser.add_argument("--wait", type=float, default=6)
    parser.add_argument("--keys", type=json.loads, default=[], help='JSON list of [seconds,key,optional expected text]')
    parser.add_argument("--type", default="")
    parser.add_argument("--type-at", type=float)
    parser.add_argument("--type-every", type=float, default=.06)
    parser.add_argument("--replace", action="append", default=[], metavar="OLD=>NEW")
    if "--" not in argv:
        parser.error("end the options with -- followed by the command to record")
    i = argv.index("--")
    args = parser.parse_args(argv[:i])
    cmd = argv[i+1:]
    if not cmd or min(args.rows, args.cols, args.wait, args.type_every) <= 0:
        parser.error("supply a command and positive dimensions, interval and timeout")
    if any(ord(ch)<32 for ch in args.type):
        parser.error("--type is for plain text only")
    if os.path.lexists(args.out):
        parser.error("choose a new output filename")
    pairs = [part.partition("=>") for part in args.replace]
    if any(not old or not sep for old, sep, new in pairs):
        parser.error("--replace takes OLD=>NEW")
    if not isinstance(args.keys, list) or any(
            not isinstance(row, list) or len(row) not in (2,3)
            or not isinstance(row[0], (float,int)) or not all(isinstance(k,str) for k in row[1:])
            for row in args.keys):
        parser.error("--keys takes an array of [seconds, key, optional expected text]")
    try:
        frames = capture(cmd, args.cols, args.rows, args.cwd, args.wait, args.keys,
                         args.type, args.type_at, args.type_every)
        frames = [replace(f, [(a,b) for a,_,b in pairs]) for f in frames]
    except (KeyRefused, OSError, ValueError, ImportError) as e:
        parser.error(str(e))
    names = {os.environ.get("USER", ""), os.environ.get("LOGNAME", "")}
    private = [x for x in {os.path.expanduser("~")} | names | {n[:5] for n in names if len(n)>=5} if len(x)>2]
    for number, f in enumerate(frames):
        for runs in f["rows"]:
            line = "".join(r[0] for r in runs)
            if _EMAIL.search(line) or any(x in line for x in private):
                parser.error(f"possible email, home path or username in frame {number}, use --replace")
    if not any(r[0].strip() for f in frames for row in f["rows"] for r in row):
        parser.error("no terminal output captured")
    with open(args.out, "x", encoding="utf-8") as dest:
        json.dump({"cols":args.cols, "rows":args.rows, "frames":frames}, dest, ensure_ascii=False)
    print(f'{len(frames)} frame(s) -> {args.out}')


if __name__ == "__main__":
    main(sys.argv[1:])
