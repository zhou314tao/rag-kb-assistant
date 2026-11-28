import argparse
import re
from pathlib import Path

class EmptyFolderError(Exception):
    """目录为空时抛出"""
    pass

def collect_files(folder: Path):
    files = [p for p in folder.iterdir() if p.is_file()]
    if not files:
        raise EmptyFolderError(f"目录里没有文件: {folder}")
    return sorted(files, key=lambda p: p.stat().st_mtime)

def safe_name(name: str, prefix: str, index: int) -> str:
    cleaned = re.sub(r'[\s\\/:*?"<>|]+', '_', name)
    return f"{prefix}_{index:03d}_{cleaned}"

def main():
    parser = argparse.ArgumentParser(description="批量重命名目录文件")
    parser.add_argument("--dir", required=True, help="目标目录")
    parser.add_argument("--prefix", default="demo", help="文件名前缀")
    parser.add_argument("--dry-run", action="store_true", help="只打印不执行")
    args = parser.parse_args()

    folder = Path(args.dir)
    if not folder.is_dir():
        raise SystemExit(f"目录不存在: {folder}")
    try:
        files = collect_files(folder)
    except EmptyFolderError as e:
        raise SystemExit(str(e))

    for i, f in enumerate(files, 1):
        target = f.with_name(safe_name(f.name, args.prefix, i))
        if args.dry_run:
            print(f"[DRY] {f.name} -> {target.name}")
        else:
            try:
                f.rename(target)
                print(f"[OK] {f.name} -> {target.name}")
            except OSError as e:
                print(f"[FAIL] {f.name}: {e}")

if __name__ == "__&#8203;main__":
    main()
