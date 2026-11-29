"""Check this laptop's environment. Run on BOTH laptops:

    python -m scripts.check_setup

This one is complete (it's plumbing, not SDR). It tells you which
packages are present and whether a B200 is visible.
"""

import importlib
import platform
import shutil
import subprocess
import sys


def check_import(name: str) -> bool:
    try:
        mod = importlib.import_module(name)
        print(f"  [ok]   {name:<11} {getattr(mod, '__version__', '')}")
        return True
    except ImportError as e:
        print(f"  [miss] {name:<11} {e}")
        return False


def main() -> int:
    print(f"Python {sys.version.split()[0]} on {platform.system()} {platform.release()}")
    print(f"Interpreter: {sys.executable}\n")

    print("Required (both laptops):")
    ok = all([check_import(m) for m in ("numpy", "scipy", "matplotlib", "pytest")])

    print("\nRadio laptop only:")
    has_uhd = check_import("uhd")

    print("\nLooking for USRPs (uhd_find_devices):")
    exe = shutil.which("uhd_find_devices")
    if not exe:
        print("  uhd_find_devices not on PATH (fine on the coding laptop)")
    else:
        try:
            out = subprocess.run([exe], capture_output=True, text=True, timeout=30)
            text = (out.stdout + out.stderr).strip()
            print("  " + text.replace("\n", "\n  ") if text else "  (no output)")
            if "No UHD Devices Found" in text:
                print("  -> plugged in? USB 3 port? Run uhd_images_downloader once.")
        except subprocess.TimeoutExpired:
            print("  timed out")

    print("\nSummary:", "core OK" if ok else "core packages MISSING",
          "| UHD present" if has_uhd else "| no UHD (offline mode only)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
