import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_FILE = os.path.join(ROOT_DIR, "backend_dump.txt")
EXCLUDE_DIRS = {"venv", "__pycache__", ".git", "node_modules", ".pytest_cache"}
EXCLUDE_FILES = {".env", ".env.local", ".env.production", "backend_dump.txt"}
EXCLUDE_EXT = {".pyc", ".pyo", ".so", ".dll", ".exe"}
MAX_FILE_SIZE_MB = 10

def should_exclude(path: str) -> bool:
    parts = path.split(os.sep)
    for part in parts:
        if part in EXCLUDE_DIRS:
            return True
    filename = os.path.basename(path)
    if filename in EXCLUDE_FILES:
        return True
    if any(filename.endswith(ext) for ext in EXCLUDE_EXT):
        return True
    return False

def is_text_file(filepath: str) -> bool:
    try:
        with open(filepath, "rb") as f:
            chunk = f.read(1024)
            if b"\x00" in chunk:
                return False
        return True
    except Exception:
        return False

def format_file_content(filepath: str, root_dir: str) -> str:
    try:
        relative_path = os.path.relpath(filepath, root_dir)
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        lines = [
            "=" * 80,
            f"FILE: {relative_path}",
            "=" * 80,
            content,
            "",
        ]
        return "\n".join(lines)
    except Exception as e:
        return f"\n{'=' * 80}\nFILE: {filepath}\n{'=' * 80}\n[ERROR: {str(e)}]\n"

def main():
    total_size = 0
    file_count = 0
    skipped_count = 0
    
    with open(OUTPUT_FILE, "w", encoding="utf-8") as outfile:
        outfile.write(f"Backend Dump - {ROOT_DIR}\n")
        outfile.write("=" * 80 + "\n\n")
        
        for root, dirs, files in os.walk(ROOT_DIR):
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
            
            for file in files:
                filepath = os.path.join(root, file)
                
                if should_exclude(filepath):
                    skipped_count += 1
                    continue
                
                if not is_text_file(filepath):
                    skipped_count += 1
                    continue
                
                try:
                    file_size = os.path.getsize(filepath)
                    if file_size > MAX_FILE_SIZE_MB * 1024 * 1024:
                        skipped_count += 1
                        continue
                    
                    total_size += file_size
                    file_count += 1
                    content = format_file_content(filepath, ROOT_DIR)
                    outfile.write(content)
                    
                except Exception as e:
                    skipped_count += 1
                    continue
    
    print(f"✅ Dump complete: {file_count} files, {total_size / 1024:.1f} KB")
    print(f"⚠️  Skipped: {skipped_count} files (excluded/binary/too large)")
    print(f"📁 Output: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()