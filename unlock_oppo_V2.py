"""Start a named scrcpy window. Unlock your device manually before running."""
import shutil
import subprocess

if __name__ == "__main__":
    program = shutil.which("scrcpy")
    if not program:
        raise SystemExit("Add scrcpy to PATH or launch it with --window-title Endfield.")
    subprocess.run([program, "--window-title", "Endfield"], check=True)
