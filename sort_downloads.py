#!/usr/bin/env python3
"""Cross-platform Downloads folder sorter (Elementary OS / Linux / Windows / macOS)."""

import argparse
import os
import platform
import shutil
import sys
from pathlib import Path

CATEGORIES: dict[str, set[str]] = {
    "Изображения": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".heic"},
    "Документы": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".rtf", ".csv", ".odt"},
    "Архивы": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"},
    "Видео": {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm"},
    "Аудио": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"},
    "Программы": {".exe", ".msi", ".dmg", ".pkg", ".deb", ".appimage", ".flatpakref", ".apk"},
    "Код": {".py", ".js", ".ts", ".html", ".css", ".json", ".xml", ".yaml", ".yml", ".sql", ".sh"},
}

IGNORE_EXTENSIONS: set[str] = {".crdownload", ".part", ".tmp", ".opdownload"}
IGNORE_FILES: set[str] = {"desktop.ini", "thumbs.db", ".ds_store"}


def detect_downloads_dir() -> Path:
    """Automatically detects the Downloads directory on Windows, Linux, and macOS."""
    system = platform.system()

    if system == "Windows":
        try:
            import winreg

            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders",
            ) as key:
                raw_path, _ = winreg.QueryValueEx(
                    key, "{374DE290-123F-4565-9164-39C4925E467B}"
                )
                candidate = Path(os.path.expandvars(raw_path))
                if candidate.is_dir():
                    return candidate
        except OSError:
            pass

    elif system == "Linux":
        user_dirs = Path.home() / ".config" / "user-dirs.dirs"
        if user_dirs.is_file():
            try:
                for line in user_dirs.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if line.startswith("XDG_DOWNLOAD_DIR="):
                        value = line.split("=", 1)[1].strip().strip('"').strip("'")
                        value = value.replace("$HOME", str(Path.home()))
                        candidate = Path(os.path.expandvars(value))
                        if candidate.is_dir():
                            return candidate
            except OSError:
                pass

    for name in ("Downloads", "Dowload", "Загрузки"):
        candidate = Path.home() / name
        if candidate.is_dir():
            return candidate

    return Path.home() / "Downloads"


def get_target_folder_name(extension: str, by_ext: bool = False) -> str:
    ext = extension.lower()
    if not ext:
        return "Без_расширения"
    if not by_ext:
        for folder_name, extensions in CATEGORIES.items():
            if ext in extensions:
                return folder_name
    return ext.lstrip(".").upper()


def get_unique_path(dest_path: Path) -> Path:
    if not dest_path.exists():
        return dest_path
    counter = 1
    while True:
        candidate = dest_path.parent / f"{dest_path.stem}_{counter}{dest_path.suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def sort_downloads(target_dir: Path, by_ext: bool = False, dry_run: bool = False) -> None:
    if not target_dir.exists() or not target_dir.is_dir():
        print(f"Error: directory not found -> {target_dir}")
        sys.exit(1)

    print(f"Target folder: {target_dir}")
    if dry_run:
        print("Dry-run mode (--dry-run): no files will be moved.\n")

    moved_count = 0
    for item in target_dir.iterdir():
        if not item.is_file():
            continue
        if item.name.startswith(".") or item.name.lower() in IGNORE_FILES:
            continue

        ext = item.suffix.lower()
        if ext in IGNORE_EXTENSIONS:
            continue

        folder_name = get_target_folder_name(ext, by_ext=by_ext)
        dest_folder = target_dir / folder_name

        if dest_folder.exists() and not dest_folder.is_dir():
            print(f"Skipped {item.name}: path {dest_folder} is occupied by a file.")
            continue

        dest_path = get_unique_path(dest_folder / item.name)
        print(f"{item.name} -> {folder_name}/{dest_path.name}")

        if not dry_run:
            try:
                dest_folder.mkdir(exist_ok=True)
                shutil.move(str(item), str(dest_path))
                moved_count += 1
            except (PermissionError, OSError) as exc:
                print(f"Failed to move {item.name}: {exc}")
        else:
            moved_count += 1

    action = "Would sort" if dry_run else "Sorted"
    print(f"\nDone! {action} {moved_count} file(s).")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Sort files in the Downloads folder by category or file extension."
    )
    parser.add_argument(
        "-p",
        "--path",
        type=Path,
        default=None,
        help="Custom folder path to sort (auto-detected by default).",
    )
    parser.add_argument(
        "--by-ext",
        action="store_true",
        help="Sort strictly into extension-named folders (PDF, JPG, ZIP) instead of categories.",
    )
    parser.add_argument(
        "-n",
        "--dry-run",
        action="store_true",
        help="Show where files would be moved without making changes.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    args = parse_args()
    folder = args.path.expanduser().resolve() if args.path else detect_downloads_dir()
    sort_downloads(folder, by_ext=args.by_ext, dry_run=args.dry_run)
