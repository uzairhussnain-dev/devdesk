#!/usr/bin/env python3
"""
======================================================================
AUTOMATION MODULE
Batch file operations and scheduling utilities
======================================================================
"""

import os
import sys
import shutil
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Tuple

# ======================================================================
# CONFIGURATION
# ======================================================================

OPERATIONS = {
    "copy": "Copy files to destination",
    "move": "Move files to destination",
    "rename": "Rename files with pattern",
    "backup": "Create backup of files",
}

# ======================================================================
# HELPER FUNCTIONS
# ======================================================================


def get_files_by_age(folder_path: str, days: int = 7) -> List[str]:
    """
    Get files modified in the last N days.

    Args:
        folder_path: Path to search
        days: Number of days to look back

    Returns:
        List of file paths
    """
    cutoff_time = datetime.now() - timedelta(days=days)
    matching_files = []

    try:
        for root, dirs, files in os.walk(folder_path):
            for filename in files:
                file_path = os.path.join(root, filename)
                mod_time = datetime.fromtimestamp(os.path.getmtime(file_path))

                if mod_time > cutoff_time:
                    matching_files.append(file_path)
    except Exception as e:
        print(f"❌ Error scanning files: {str(e)}", file=sys.stderr)

    return matching_files


def get_files_by_size(folder_path: str, min_size_mb: int = 0, max_size_mb: int = None) -> List[str]:
    """
    Get files within size range.

    Args:
        folder_path: Path to search
        min_size_mb: Minimum file size in MB
        max_size_mb: Maximum file size in MB (None = unlimited)

    Returns:
        List of file paths
    """
    min_bytes = min_size_mb * 1024 * 1024
    max_bytes = max_size_mb * 1024 * 1024 if max_size_mb else float('inf')
    matching_files = []

    try:
        for root, dirs, files in os.walk(folder_path):
            for filename in files:
                file_path = os.path.join(root, filename)
                file_size = os.path.getsize(file_path)

                if min_bytes <= file_size <= max_bytes:
                    matching_files.append(file_path)
    except Exception as e:
        print(f"❌ Error scanning files: {str(e)}", file=sys.stderr)

    return matching_files


def batch_copy_files(source_files: List[str], destination: str) -> Tuple[int, int]:
    """
    Copy multiple files to destination.

    Args:
        source_files: List of source file paths
        destination: Destination folder path

    Returns:
        Tuple of (successful_copies, failed_copies)
    """
    os.makedirs(destination, exist_ok=True)
    success = 0
    failed = 0

    for source_file in source_files:
        try:
            filename = os.path.basename(source_file)
            dest_path = os.path.join(destination, filename)
            shutil.copy2(source_file, dest_path)
            success += 1
            print(f"✅ Copied: {filename}")
        except Exception as e:
            failed += 1
            print(f"❌ Error copying {os.path.basename(source_file)}: {str(e)}")

    return success, failed


def batch_move_files(source_files: List[str], destination: str) -> Tuple[int, int]:
    """
    Move multiple files to destination.

    Args:
        source_files: List of source file paths
        destination: Destination folder path

    Returns:
        Tuple of (successful_moves, failed_moves)
    """
    os.makedirs(destination, exist_ok=True)
    success = 0
    failed = 0

    for source_file in source_files:
        try:
            filename = os.path.basename(source_file)
            dest_path = os.path.join(destination, filename)
            shutil.move(source_file, dest_path)
            success += 1
            print(f"✅ Moved: {filename}")
        except Exception as e:
            failed += 1
            print(f"❌ Error moving {os.path.basename(source_file)}: {str(e)}")

    return success, failed


def batch_rename_files(folder_path: str, pattern: str, replacement: str) -> int:
    """
    Rename files by replacing pattern in filename.

    Args:
        folder_path: Path to search
        pattern: Text pattern to find
        replacement: Text to replace with

    Returns:
        Count of renamed files
    """
    renamed_count = 0

    try:
        for filename in os.listdir(folder_path):
            if os.path.isfile(os.path.join(folder_path, filename)):
                if pattern in filename:
                    new_name = filename.replace(pattern, replacement)
                    old_path = os.path.join(folder_path, filename)
                    new_path = os.path.join(folder_path, new_name)

                    try:
                        os.rename(old_path, new_path)
                        renamed_count += 1
                        print(f"✏️  Renamed: {filename} → {new_name}")
                    except Exception as e:
                        print(f"❌ Error renaming {filename}: {str(e)}")
    except Exception as e:
        print(f"❌ Error scanning directory: {str(e)}")

    return renamed_count


def backup_files(source_folder: str, backup_folder: str) -> Tuple[int, int]:
    """
    Create backup of all files in source folder.

    Args:
        source_folder: Source folder path
        backup_folder: Backup destination folder path

    Returns:
        Tuple of (files_backed_up, failed_backups)
    """
    backup_path = os.path.join(
        backup_folder, f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    )
    os.makedirs(backup_path, exist_ok=True)

    success = 0
    failed = 0

    try:
        for root, dirs, files in os.walk(source_folder):
            for filename in files:
                source_file = os.path.join(root, filename)
                relative_path = os.path.relpath(source_file, source_folder)
                backup_file_path = os.path.join(backup_path, relative_path)

                # Create subdirectories in backup
                os.makedirs(os.path.dirname(backup_file_path), exist_ok=True)

                try:
                    shutil.copy2(source_file, backup_file_path)
                    success += 1
                except Exception as e:
                    failed += 1
                    print(f"❌ Error backing up {filename}: {str(e)}")
    except Exception as e:
        print(f"❌ Error during backup: {str(e)}")

    print(f"\n✅ Backup created at: {backup_path}")
    return success, failed


# ======================================================================
# CLI ENTRY POINT
# ======================================================================


def main():
    """Main entry point."""
    print("======================================================================")
    print("FILE AUTOMATION UTILITY")
    print("======================================================================\n")

    print("Available operations:")
    for op, desc in OPERATIONS.items():
        print(f"  • {op}: {desc}")

    print("\nUsage: python automation.py <operation> <folder_path> [options]\n")


if __name__ == "__main__":
    main()
