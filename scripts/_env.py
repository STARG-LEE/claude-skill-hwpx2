# -*- coding: utf-8 -*-
"""Locate the external tools this skill relies on.

Why this exists: HWP/HWPX work needs a few binaries (kordoc via Node, a Chromium
browser for PDF, poppler's pdftotext) plus Python packages. Their locations vary
per machine and are often NOT on PATH (e.g. Windows winget installs land in
%LOCALAPPDATA%). This module finds them once so every script behaves the same,
and lets the user override any path with an environment variable.
"""
import os, shutil, sys, glob

def _first_existing(paths):
    for p in paths:
        if p and os.path.exists(p):
            return p
    return None

def find_kordoc():
    """kordoc CLI (Node). Reads .hwp/.hwpx/PDF/Office -> markdown; generates HWPX."""
    env = os.environ.get("KORDOC")
    if env:
        return env
    onpath = shutil.which("kordoc") or shutil.which("kordoc.cmd") or shutil.which("kordoc.ps1")
    if onpath:
        return onpath
    return _first_existing([
        os.path.expandvars(r"%APPDATA%\npm\kordoc.cmd"),
        os.path.expanduser("~/AppData/Roaming/npm/kordoc.cmd"),
        os.path.expanduser("~/.npm-global/bin/kordoc"),
        "/usr/local/bin/kordoc",
    ])

def find_browser():
    """A Chromium-family browser for headless HTML->PDF (Edge or Chrome)."""
    env = os.environ.get("BROWSER_BIN")
    if env:
        return env
    return _first_existing([
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        shutil.which("msedge"), shutil.which("chrome"),
        shutil.which("google-chrome"), shutil.which("chromium"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ])

def find_pdftotext():
    env = os.environ.get("PDFTOTEXT")
    if env:
        return env
    return shutil.which("pdftotext")

def find_starg_read():
    """Optional: STARG-LEE 'hwpx' skill's hwpx_read module dir (best .hwp table reader)."""
    env = os.environ.get("HWPX_SKILL_DIR")
    cands = [env] if env else []
    cands += [
        os.path.expanduser("~/.claude/skills/hwpx"),
        os.path.expandvars(r"%USERPROFILE%\.claude\skills\hwpx"),
    ]
    for c in cands:
        if c and os.path.exists(os.path.join(c, "hwpx_read.py")):
            return c
    return None

def have_python_hwpx():
    try:
        import hwpx  # noqa
        return True
    except Exception:
        return False

if __name__ == "__main__":
    print("kordoc     :", find_kordoc())
    print("browser    :", find_browser())
    print("pdftotext  :", find_pdftotext())
    print("starg hwpx :", find_starg_read())
    print("python-hwpx:", have_python_hwpx())
    print("PyMuPDF    :", __import__("importlib").util.find_spec("fitz") is not None)
