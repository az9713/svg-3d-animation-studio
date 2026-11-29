"""Portable selection of fonts and a local Playwright browser for review sheets."""
from pathlib import Path
from PIL import ImageFont


def review_font(name, size):
    windows_font = Path("C:/Windows/Fonts") / name
    return ImageFont.truetype(str(windows_font), size) if windows_font.is_file() else ImageFont.load_default(size=size)


def chrome_path():
    chrome = Path("C:/Program Files/Google/Chrome/Application/chrome.exe")
    return str(chrome) if chrome.is_file() else None
