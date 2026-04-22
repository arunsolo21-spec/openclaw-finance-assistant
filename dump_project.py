import os
import sys

ROOT_DIR = r"C:\Users\arun0\Videos\financial-ai-pipeline"
OUTPUT_FILE = os.path.join(ROOT_DIR, "project_dump.txt")
EXCLUDE_DIRS = {"venv", "__pycache__", ".git", "node_modules", ".pytest_cache", "dist", "build"}
BINARY_EXTENSIONS = {".pyc", ".pyo", ".so", ".dll", ".exe", ".whl", ".db", ".sqlite", ".bin", ".png", ".jpg", ".jpeg", ".gif", ".ico"}
MAX_FILE_SIZE_MB = 10

def is_binary(filepath: str) -> bool:
    ext = os.path.splitext(filepath)[1].lower()
    if ext in BINARY_EXTENSIONS:
        return True
    try:
        with open(filepath, "rb") as f:
            chunk = f.read(8192)
            return b"\x00" in chunk
    except:
        return True

def get_tree(dir_path: str, prefix: str = "") -> list:
    lines = []
    try:
        items = sorted(os.listdir(dir_path))
    except PermissionError:
        return lines
    
    dirs, files = [], []
    for item in items:
        if item in EXCLUDE_DIRS:
            continue
        full_path = os.path.join(dir_path, item)
        if os.path.isdir(full_path):
            dirs.append(item)
        else:
            files.append(item)
            
    for i, f in enumerate(files):
        is_last = i == len(files) - 1 and len(dirs) == 0
        connector = "└── " if is_last else "├── "
        lines.append(f"{prefix}{connector}{f}")
        
    for i, d in enumerate(dirs):
        is_last = i == len(dirs) - 1
        connector = "└── " if is_last else "├── "
        lines.append(f"{prefix}{connector}{d}")
        extension = "    " if is_last else "│   "
        lines.extend(get_tree(os.path.join(dir_path, d), prefix + extension))
        
    return lines

def write_project_dump():
    if not os.path.isdir(ROOT_DIR):
        print(f"❌ Root directory not found: {ROOT_DIR}")
        sys.exit(1)

    print(f"📦 Scanning project at: {ROOT_DIR}")
    print(f"📤 Output will be saved to: {OUTPUT_FILE}")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
        out.write("PROJECT DUMP: financial-ai-pipeline\n")
        out.write("=" * 80 + "\n\n")
        
        out.write("📁 DIRECTORY STRUCTURE:\n")
        tree = get_tree(ROOT_DIR)
        for line in tree:
            out.write(line + "\n")
        out.write("\n" + "=" * 80 + "\n\n")

        file_count = 0
        skipped_count = 0
        
        for root, dirs, files in os.walk(ROOT_DIR):
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
            
            for file in files:
                filepath = os.path.join(root, file)
                rel_path = os.path.relpath(filepath, ROOT_DIR)
                
                if is_binary(filepath):
                    skipped_count += 1
                    continue
                    
                try:
                    size = os.path.getsize(filepath)
                    if size > MAX_FILE_SIZE_MB * 1024 * 1024:
                        out.write(f"⏭️ SKIPPED (Too Large >{MAX_FILE_SIZE_MB}MB): {rel_path}\n\n")
                        skipped_count += 1
                        continue
                        
                    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                        
                    out.write(f"{'='*80}\n")
                    out.write(f"FILE: {rel_path}\n")
                    out.write(f"{'='*80}\n")
                    out.write(content + "\n\n")
                    file_count += 1
                except Exception as e:
                    out.write(f"❌ ERROR reading {rel_path}: {e}\n\n")
                    skipped_count += 1

        out.write(f"\n{'='*80}\n")
        out.write(f"DUMP COMPLETE\n")
        out.write(f"✅ Files processed: {file_count}\n")
        out.write(f"⏭️ Skipped (binary/cache/large): {skipped_count}\n")
        out.write(f"📁 Output: {OUTPUT_FILE}\n")

    print(f"\n✅ Project dump complete!")
    print(f"📊 {file_count} files written | {skipped_count} skipped")
    print(f"💾 Saved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    write_project_dump()