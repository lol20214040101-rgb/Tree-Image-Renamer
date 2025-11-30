import os
from pathlib import Path
from datetime import datetime
from collections import Counter
import shutil

# Supported image extensions
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".webp", ".webm", ".mp4"}

class ImageRenamer:
    def __init__(self):
        self.emoji_map: dict = {
            'welcome': '🌟🔥',
            'input': '📂🔍',
            'success': '✅🎉',
            'error': '❌😔',
            'info': 'ℹ️💡',
            'processing': '⚙️🚀',
            'done': '🏆🥳',
            'separator': '════',
            'spinner': ['⠋🔥', '⠙🔥', '⠹🔥', '⠸🔥', '⠼🔥', '⠴🔥', '⠦🔥', '⠧🔥', '⠇🔥', '⠏🔥']
        }

    def show_welcome(self):
        banner = f"""
{self.emoji_map['welcome']} Welcome to ImageRenamer Pro 🪄🔥
{self.emoji_map['separator'] * 20}
Rename your massive image collection with style and precision! 📸🚀
Original folder structure is preserved! 🔒😊
{self.emoji_map['separator'] * 20}
"""
        print(banner)

    def show_progress(self, current: int, total: int, task: str = "Processing"):
        if total == 0:
            return
        percent = (current / total) * 100
        bar_length = 40
        filled = int(bar_length * current // total)
        bar = '█' * filled + '░' * (bar_length - filled)
        spinner = self.emoji_map['spinner'][current % len(self.emoji_map['spinner'])]
        print(f"\r{spinner} {self.emoji_map['processing']} {task}: |{bar}| {percent:.1f}% ({current}/{total})", end='', flush=True)

    def show_folder_summary(self, base_path: str) -> tuple[list[tuple[str, str]], int]:
        """Display a summary of images in the input folder."""
        base_path = Path(base_path).resolve()
        images = []
        total_size = 0
        ext_counts = Counter()
        earliest_date = None
        latest_date = None
        file_count = 0

        print(f"\n{self.emoji_map['info']} Scanning folder for summary... 🔍")
        for root, _, files in os.walk(base_path):
            for file in files:
                file_count += 1
                ext = os.path.splitext(file)[1].lower()
                if ext in IMAGE_EXTENSIONS:
                    file_path = Path(root) / file
                    if os.access(file_path, os.R_OK):
                        images.append((root, file))
                        try:
                            # Count extensions
                            ext_counts[ext] += 1
                            # Calculate total size
                            total_size += file_path.stat().st_size
                            # Determine date range
                            mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                            if earliest_date is None or mtime < earliest_date:
                                earliest_date = mtime
                            if latest_date is None or mtime > latest_date:
                                latest_date = mtime
                        except Exception:
                            continue
                if file_count % 500 == 0 or file_count == len(files):
                    self.show_progress(file_count, file_count, task="Scanning for summary")

        total_size_mb = total_size / (1024 * 1024)
        summary = f"""
{self.emoji_map['done']} Folder Summary 🖼️🔥
{self.emoji_map['separator'] * 20}
📸 Total Images: {len(images):,}
📁 File Types:
{''.join(f"  {ext}: {count:,}\n" for ext, count in ext_counts.most_common()) if ext_counts else "  None\n"}
💾 Total Size: {total_size_mb:.2f} MB
🕰️ Date Range: {earliest_date.strftime('%Y-%m-%d') if earliest_date else 'Unknown'} to {latest_date.strftime('%Y-%m-%d') if latest_date else 'Unknown'}
{self.emoji_map['separator'] * 20}
"""
        print(summary)
        return images, len(images)

    def rename_images(self, base_path: str) -> None:
        """Rename images using parent folder and full subfolder hierarchy, then optionally copy to a new folder."""
        base_path = Path(os.path.abspath(base_path))
        parent_folder = base_path.name  # Get the parent folder name (e.g., "0")
        if not os.access(base_path, os.R_OK):
            print(f"{self.emoji_map['error']} No read permission for directory: {base_path} 🔐")
            return
        if not os.access(base_path, os.W_OK):
            print(f"{self.emoji_map['error']} No write permission for directory: {base_path} 🔐")
            return

        print(f"\n{self.emoji_map['processing']} Starting image renaming in: {base_path} 🚀")
        images, total = self.show_folder_summary(base_path)
        if not images:
            print(f"{self.emoji_map['error']} No images found to rename! 🕳️")
            return

        # Confirmation prompt for renaming
        confirm = input(f"{self.emoji_map['input']} Proceed with renaming {total:,} images? (y/n): ").strip().lower()
        if confirm != 'y':
            print(f"{self.emoji_map['error']} Renaming cancelled by user. Goodbye! 👋😔")
            return

        renamed_files = []
        renamed_count = 0
        for i, (root, file) in enumerate(images):
            ext = os.path.splitext(file)[1].lower()
            if ext in IMAGE_EXTENSIONS:
                try:
                    # Build relative folder path including parent folder
                    relative_path = os.path.relpath(root, base_path.parent)  # Relative to parent of base_path
                    relative_path_clean = relative_path.replace(os.sep, "_").replace(" ", "_")  # Replace spaces with underscores
                    name_without_ext = os.path.splitext(file)[0].replace(" ", "_")  # Remove extension and replace spaces
                    
                    # New name: parent_folder + child_folders + image_name
                    new_name = f"{relative_path_clean}_{name_without_ext}{ext}" if relative_path_clean != parent_folder else f"{parent_folder}_{name_without_ext}{ext}"
                    
                    old_file = os.path.join(root, file)
                    new_file = os.path.join(root, new_name)
                    
                    # Rename file
                    if old_file != new_file and not os.path.exists(new_file):
                        os.rename(old_file, new_file)
                        renamed_files.append((root, new_name))  # Track renamed files
                        renamed_count += 1
                    elif os.path.exists(new_file):
                        print(f"{self.emoji_map['error']} Skipped: {new_name} already exists")
                except Exception as e:
                    print(f"{self.emoji_map['error']} Error renaming {file}: {e} ⚠️")
            
            if (i + 1) % 50 == 0 or i + 1 == total:
                self.show_progress(i + 1, total, task="Renaming images")

        print(f"\n{self.emoji_map['done']} Done! Renamed {renamed_count:,} images. 🎉")

        # Prompt to copy renamed files to a new folder
        if renamed_files:
            copy_confirm = input(f"\n{self.emoji_map['input']} Copy {renamed_count:,} renamed images to a new folder? (y/n): ").strip().lower()
            if copy_confirm == 'y':
                # Create a new folder named 'Renamed_Images' in the base path
                new_folder = base_path / "Renamed_Images"
                try:
                    new_folder.mkdir(exist_ok=True)
                    copied_count = 0
                    for i, (root, file) in enumerate(renamed_files):
                        old_path = Path(root) / file
                        new_path = new_folder / file
                        try:
                            # Copy file to new folder
                            if not new_path.exists():
                                shutil.copy2(old_path, new_path)
                                copied_count += 1
                            else:
                                print(f"{self.emoji_map['error']} Skipped copying {file}: Destination already exists")
                        except Exception as e:
                            print(f"{self.emoji_map['error']} Error copying {file}: {e} ⚠️")
                        
                        if (i + 1) % 50 == 0 or i + 1 == len(renamed_files):
                            self.show_progress(i + 1, len(renamed_files), task="Copying images")
                    
                    print(f"\n{self.emoji_map['done']} Done! Copied {copied_count:,} images to {new_folder} 🎉")
                except Exception as e:
                    print(f"{self.emoji_map['error']} Error creating folder {new_folder}: {e} ⚠️")

if __name__ == "__main__":
    try:
        renamer = ImageRenamer()
        renamer.show_welcome()
        path = input(f"{renamer.emoji_map['input']} Enter the base path: ").strip().strip('"\'')
        if path and os.path.exists(path):
            renamer.rename_images(path)
        else:
            print(f"{renamer.emoji_map['error']} The path does not exist or is empty. ⚠️")
    except KeyboardInterrupt:
        print(f"\n{renamer.emoji_map['error']} Program interrupted by user. Goodbye! 👋😔")
    except Exception as e:
        print(f"\n{renamer.emoji_map['error']} Critical error: {e} ⚠️")
        print("Please report this issue if it persists. 📢")
    finally:
        input(f"\n{renamer.emoji_map['info']} Press Enter to exit... 👋🔥")