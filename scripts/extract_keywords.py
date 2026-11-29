import argparse
import re
from pathlib import Path

PATTERNS = {
    "email": r"[\w.+-]+@[\w-]+\.[\w.-]+",
    "date": r"\d{4}-\d{2}-\d{2}",
    "url": r"https?://[^\s]+",
}

def extract(text):
    result = {}
    for kind, pattern in PATTERNS.items():
        found = re.findall(pattern, text)
        result[kind] = list(dict.fromkeys(found))
    return result

def main():
    parser = argparse.ArgumentParser(description="提取文本中的邮箱、日期、网址")
    parser.add_argument("--file", required=True, help="文本文件路径")
    args = parser.parse_args()

    path = Path(args.file)
    text = path.read_text(encoding="utf-8")
    for kind, items in extract(text).items():
        print(f"{kind}: {items}")

if __name__ == "__main__":
    main()
