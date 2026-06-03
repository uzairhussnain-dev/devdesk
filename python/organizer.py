#!/usr/bin/env python3
"""
======================================================================
FILE ORGANIZER MODULE
Organizes files in a directory by type (Images, Videos, Documents, etc.)
======================================================================
"""

import sys
import os
import shutil
from pathlib import Path
from typing import Dict, List

# ======================================================================
# CONFIGURATION
# ======================================================================

FILE_TYPES = {
    "Images": [".png", ".jpg", ".jpeg", ".gif", ".bmp", ".svg", ".webp", ".ico"],
    "Videos": [".mp4", ".mkv", ".mov", ".avi", ".flv", ".wmv", ".webm"],
    "Audio": [".mp3", ".wav", ".aac", ".flac", ".m4a", ".wma", ".ogg"],
    "Documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".pptx", ".odt"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"],
    "Code": [".py", ".js", ".ts", ".java", ".cpp", ".c", ".html", ".css", ".json"],
}

# ======================================================================
# HELPER FUNCTIONS
# ======================================================================


def get_file_extension(filename: str) -> str:
    """Get file extension (lowercase)."""
    return os.path.splitext(filename)[1].lower()


def get_category_for_file(extension: str, file_types: Dict[str, List[str]]) -> str:
    """
    Determine the category for a file based on its extension.
    Returns the category name or 'Others' if not found.
    """
    for category, extensions in file_types.items():
        if extension in extensions:
            return category
    return "Others"


def create_directory_safe(directory_path: str) -> bool:
    """
    Safely create a directory.
    Returns True if successful, False otherwise.
    """
    try:
        os.makedirs(directory_path, exist_ok=True)
        return True
    except Exception as e:
        print(f"❌ Error creating directory {directory_path}: {str(e)}", file=sys.stderr)
        return False


def move_file_safe(source: str, destination: str) -> bool:
    """
    Safely move a file from source to destination.
    Handles cases where destination file already exists.
    """
    try:
        if os.path.exists(destination):
            base, ext = os.path.splitext(os.path.basename(destination))
            counter = 1
            new_destination = os.path.join(
                os.path.dirname(destination), f"{base}_{counter}{ext}"
            )
            while os.path.exists(new_destination):
                counter += 1
                new_destination = os.path.join(
                    os.path.dirname(destination), f"{base}_{counter}{ext}"
                )
            destination = new_destination

        shutil.move(source, destination)
        return True
    except Exception as e:
        print(f"❌ Error moving file {source}: {str(e)}", file=sys.stderr)
        return False


# ======================================================================
# MAIN ORGANIZER
# ======================================================================


def organize_directory(folder_path: str) -> tuple[int, int]:
    """
    Organize files in the given directory by type.

    Args:
        folder_path: Path to the folder to organize

    Returns:
        Tuple of (files_moved, files_skipped)
    """
    if not os.path.isdir(folder_path):
        raise ValueError(f"Invalid directory: {folder_path}")

    moved_count = 0
    skipped_count = 0
    error_count = 0

    try:
        files = [f for f in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, f))]

        for filename in files:
            file_path = os.path.join(folder_path, filename)

            # Skip hidden files and system files
            if filename.startswith("."):
                skipped_count += 1
                continue

            extension = get_file_extension(filename)

            # Skip files without extension
            if not extension:
                skipped_count += 1
                continue

            # Determine category
            category = get_category_for_file(extension, FILE_TYPES)

            # Create category folder
            target_folder = os.path.join(folder_path, category)
            if not create_directory_safe(target_folder):
                error_count += 1
                continue

            # Move file
            target_path = os.path.join(target_folder, filename)
            if move_file_safe(file_path, target_path):
                moved_count += 1
            else:
                error_count += 1

    except Exception as e:
        print(f"❌ Organization error: {str(e)}", file=sys.stderr)
        raise

    return moved_count, skipped_count, error_count


# ======================================================================
# CLI ENTRY POINT
# ======================================================================


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("❌ Usage: python organizer.py <folder_path>", file=sys.stderr)
        sys.exit(1)

    folder_path = sys.argv[1]

    try:
        moved, skipped, errors = organize_directory(folder_path)
        
        summary = (
            f"✅ Organized {moved} files successfully!\n"
            f"📊 Summary:\n"
            f"  • Files moved: {moved}\n"
            f"  • Files skipped: {skipped}\n"
            f"  • Errors: {errors}"
        )
        
        print(summary)
    except Exception as e:
        print(f"❌ Fatal error: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()