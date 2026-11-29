# Downloads Sorter

A lightweight, cross-platform Python script that automatically organizes downloaded files into subfolders based on their file extensions. Works out of the box on **Elementary OS (Linux)**, **Windows**, and **macOS** using only the Python standard library.

## Features

- **Automatic Downloads folder detection**:
  - **Elementary OS / Linux**: reads `~/.config/user-dirs.dirs` (`XDG_DOWNLOAD_DIR`), supporting localized folder names (e.g., `Downloads`, `Загрузки`).
  - **Windows**: queries the Windows Registry for the actual Downloads folder path (even if moved to another drive or OneDrive).
  - **Fallback**: checks `~/Downloads`, `~/Dowload`, and `~/Загрузки`.
- **Smart organization**: groups files into categories (`Изображения` / Images, `Документы` / Documents, `Архивы` / Archives, `Видео` / Videos, `Аудио` / Audio, `Программы` / Programs, `Код` / Code) or sorts strictly by extension (`--by-ext`).
- **Safe by default**:
  - avoids overwriting existing files by appending `_1`, `_2`, etc.;
  - ignores active/incomplete browser downloads (`.crdownload`, `.part`, `.tmp`, `.opdownload`);
  - skips hidden and system files (`desktop.ini`, `thumbs.db`, `.DS_Store`, `.*`);
  - supports preview mode (`--dry-run`).

## Requirements

- Python **3.9+** (no external packages required).

## Installation

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>
```

## Usage

### Elementary OS / Linux / macOS

Run the script (the Downloads folder is detected automatically):

```bash
python3 sort_downloads.py
```

Or make it executable and run it directly:

```bash
chmod +x sort_downloads.py
./sort_downloads.py
```

### Windows

```powershell
python sort_downloads.py
```

### CLI Options

| Flag | Description |
| --- | --- |
| `-p`, `--path <path>` | Specify a custom folder path manually (e.g., `~/Dowload` or `D:\Dowload`) |
| `--by-ext` | Sort strictly into extension-named folders (`PDF`, `PNG`, `ZIP`) instead of categories |
| `-n`, `--dry-run` | Preview mode: print planned moves without modifying any files |

**Examples:**

```bash
# Preview changes without moving files
python3 sort_downloads.py --dry-run

# Sort a specific folder strictly by file extension
python3 sort_downloads.py --path ~/Dowload --by-ext
```

## Scheduled Automation

### Linux (cron)

Open your crontab with `crontab -e` and add a rule to run every hour:

```cron
0 * * * * /usr/bin/python3 /full/path/to/sort_downloads.py
```

### Windows (Task Scheduler)

Create a basic task in **Task Scheduler** with:
- **Program/script**: `pythonw.exe` (runs silently without a console window)
- **Arguments**: `C:\path\to\sort_downloads.py`

## Default Categories

You can customize folder names and extensions in the `CATEGORIES` dictionary inside `sort_downloads.py`:

- **Изображения (Images)**: `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.svg`, `.webp`, `.ico`, `.heic`
- **Документы (Documents)**: `.pdf`, `.doc`, `.docx`, `.xls`, `.xlsx`, `.ppt`, `.pptx`, `.txt`, `.rtf`, `.csv`, `.odt`
- **Архивы (Archives)**: `.zip`, `.rar`, `.7z`, `.tar`, `.gz`, `.bz2`, `.xz`
- **Видео (Videos)**: `.mp4`, `.mkv`, `.avi`, `.mov`, `.wmv`, `.flv`, `.webm`
- **Аудио (Audio)**: `.mp3`, `.wav`, `.flac`, `.aac`, `.ogg`, `.m4a`
- **Программы (Programs)**: `.exe`, `.msi`, `.dmg`, `.pkg`, `.deb`, `.appimage`, `.flatpakref`, `.apk`
- **Код (Code)**: `.py`, `.js`, `.ts`, `.html`, `.css`, `.json`, `.xml`, `.yaml`, `.yml`, `.sql`, `.sh`

Any unmatched file extension is placed into a folder named after the extension itself (e.g., `TORRENT`, `ISO`).

## License

MIT
