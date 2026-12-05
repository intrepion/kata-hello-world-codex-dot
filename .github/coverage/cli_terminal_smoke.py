"""End-to-end smoke test of the built CLI over a real pseudo-terminal."""
import errno
import fcntl
import os
import re
import select
import signal
import struct
import sys
import termios
import time

def smoke(executable, quit_key):
    fd, slave = os.openpty()
    original_mode = termios.tcgetattr(slave)
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 12, 60, 0, 0))
    child = os.fork()
    if child == 0:
        try:
            os.close(fd)
            os.setsid()
            fcntl.ioctl(slave, termios.TIOCSCTTY, 0)
            for stream in (0, 1, 2):
                os.dup2(slave, stream)
            if slave > 2:
                os.close(slave)
            os.environ["TERM"] = "xterm-256color"
            os.execv(executable, [executable])
        except BaseException:
            os._exit(125)
    status = None
    output = bytearray()

    def read_chunk(timeout):
        if select.select([fd], [], [], timeout)[0]:
            try:
                output.extend(os.read(fd, 8192))
            except OSError as exc:
                if exc.errno != errno.EIO:
                    raise
        if len(output) > 1048576:
            raise AssertionError("Unexpectedly large terminal output")

    try:
        def first_row(contents=None):
            cells = bytearray(b" " * 60)
            row, col = 0, 0
            for token in re.split(rb"(\x1b\[[0-?]*[ -/]*[@-~])", output if contents is None else contents):
                position = re.fullmatch(rb"\x1b\[(\d*);(\d*)[Hf]", token)
                if position:
                    row, col = (max(0,int(n or b"1") - 1) for n in position.groups())
                elif not token.startswith(b"\x1b"):
                    for ch in token:
                        if ch >= 32:
                            if row == 0 and col < len(cells):
                                cells[col] = ch
                            col += 1
            return bytes(cells)
        deadline = time.monotonic() + 5
        while b"Hello, World!" not in first_row() and time.monotonic() < deadline:
            read_chunk(0.1)
            exited, result = os.waitpid(child, os.WNOHANG)
            if exited:
                status = result
                break
        assert b"Hello, World!" in first_row(), f"Greeting was not drawn; PTY tail: {bytes(output[-384:])!r}"
        assert b"\x1b[?1049h" in output, "The alternate screen was not entered"
        assert not termios.tcgetattr(slave)[3] & (termios.ICANON | termios.ECHO), "Input did not enter raw mode"
        # A real PTY resize emits a non-key event and requests another draw.
        resize_start = len(output)
        fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 13, 62, 0, 0))
        resize_deadline = time.monotonic() + 3
        while b"Hello, World!" not in first_row(output[resize_start:]) and time.monotonic() < resize_deadline:
            read_chunk(0.1)
        assert b"Hello, World!" in first_row(output[resize_start:]), "Greeting was not redrawn after resize"
        # CSI-u supplies q release and repeat events, not q presses.
        for data in (b"x", b"\x1b[113;1:3u", b"\x1b[113;1:2u"):
            os.write(fd, data)
            time.sleep(0.15)
            exited, result = os.waitpid(child, os.WNOHANG)
            if exited:
                status = result
            assert not exited, "A non-quit key, release, or repeat closed the app"
        os.write(fd, quit_key)
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            read_chunk(0.1)
            exited, result = os.waitpid(child, os.WNOHANG)
            if exited:
                status = result
                break
        assert status is not None, "Quit key did not close the app"
        assert os.waitstatus_to_exitcode(status) == 0, "CLI did not exit cleanly"
        drain = time.monotonic() + 0.5
        while b"\x1b[?1049l" not in output and time.monotonic() < drain:
            read_chunk(0.05)
        assert b"\x1b[?1049l" in output, "The alternate screen was not restored"
        assert termios.tcgetattr(slave) == original_mode, "Original terminal settings were not restored"
    finally:
        if status is None:
            os.kill(child, signal.SIGKILL)
            os.waitpid(child, 0)
        os.close(fd)
        os.close(slave)

if __name__ == "__main__":
    path = os.path.abspath(sys.argv[1])
    smoke(path, b"q")
    smoke(path, b"\x1b")
    print("CLI redrew after a real PTY resize, ignored unrelated input plus q release/repeat, and restored the terminal after q and Escape.")
