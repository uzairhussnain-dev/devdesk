#!/usr/bin/env python3
"""
======================================================================
FILE CLEANER MODULE
Removes empty directories and temporary files
======================================================================
"""

import os
import sys
from pathlib import Path
from typing import List

# ======================================================================
# CONFIGURATION
# ======================================================================

TEMP_EXTENSIONS = [".tmp", ".bak", ".backup", ".cache", ".temp"]
SYSTEM_FOLDERS = [".DS_Store", "Thumbs.db", "desktop.ini"]

# ======================================================================
# HELPER FUNCTIONS
# ======================================================================


def is_empty_directory(directory_path: str) -> bool:
    """Check if a directory is empty."""
    try:
        return len(os.listdir(directory_path)) == 0
    except Exception:
        return False


def is_temp_file(filename: str) -> bool:
    """Check if a file is a temporary file."""
    extension = os.path.splitext(filename)[1].lower()
    return extension in TEMP_EXTENSIONS or filename in SYSTEM_FOLDERS


def remove_temp_files(folder_path: str) -> int:
    """
    Remove temporary and system files from directory.
    Returns the count of removed files.
    """
    removed_count = 0

    try:
        for root, dirs, files in os.walk(folder_path):
            for filename in files:
                if is_temp_file(filename):
                    file_path = os.path.join(root, filename)
                    try:
                        os.remove(file_path)
                        removed_count += 1
                        print(f"🗑️  Removed: {filename}")
                    except Exception as e:
                        print(f"❌ Error removing {filename}: {str(e)}", file=sys.stderr)
    except Exception as e:
        print(f"❌ Error scanning directory: {str(e)}", file=sys.stderr)

    return removed_count


def remove_empty_directories(folder_path: str) -> int:
    """
    Remove empty directories recursively.
    Returns the count of removed directories.
    """
    removed_count = 0

    try:
        # Walk from bottom to top to remove nested empty dirs first
        for root, dirs, files in os.walk(folder_path, topdown=False):
            for dirname in dirs:
                dir_path = os.path.join(root, dirname)
                if is_empty_directory(dir_path):
                    try:
                        os.rmdir(dir_path)
                        removed_count += 1
                        print(f"📁 Removed empty directory: {dirname}")
                    except Exception as e:
                        print(f"❌ Error removing {dirname}: {str(e)}", file=sys.stderr)
    except Exception as e:
        print(f"❌ Error scanning directory: {str(e)}", file=sys.stderr)

    return removed_count


# ======================================================================
# MAIN CLEANER
# ======================================================================


def clean_directory(folder_path: str) -> dict:
    """
    Clean a directory by removing temp files and empty directories.
    Returns statistics of cleaning operations.
    """
    if not os.path.isdir(folder_path):
        raise ValueError(f"Invalid directory: {folder_path}")

    print(f"🧹 Cleaning directory: {folder_path}\n")

    temp_removed = remove_temp_files(folder_path)
    empty_removed = remove_empty_directories(folder_path)

    stats = {
        "temp_files_removed": temp_removed,
        "empty_dirs_removed": empty_removed,
        "total_removed": temp_removed + empty_removed,
    }

    return stats


# ======================================================================
# CLI ENTRY POINT
# ======================================================================


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("❌ Usage: python cleaner.py <folder_path>", file=sys.stderr)
        sys.exit(1)

    folder_path = sys.argv[1]

    try:
        stats = clean_directory(folder_path)

        summary = (
            f"✅ Directory cleaned successfully!\n"
            f"📊 Summary:\n"
            f"  • Temp files removed: {stats['temp_files_removed']}\n"
            f"  • Empty directories removed: {stats['empty_dirs_removed']}\n"
            f"  • Total items removed: {stats['total_removed']}"
        )

        print(f"\n{summary}")
    except Exception as e:
        print(f"❌ Fatal error: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
