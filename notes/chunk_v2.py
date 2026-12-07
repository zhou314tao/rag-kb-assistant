from pathlib import Path

KB_DIR = Path("data/kb")
MAX_LEN = 150

def split_long(text):
    if len(text) <= MAX_LEN:
        return [text]
    sentences = text.replace("。", "。\n").replace("？", "？\n").replace("！", "！\n").splitlines()
    blocks, cur = [], ""
    for s in sentences:
        if len(cur) + len(s) <= MAX_LEN:
            cur += s
        else:
            if cur:
                blocks.append(cur)
            cur = s
    if cur:
        blocks.append(cur)
    return blocks

def load_chunks():
    chunks = []
    for path in sorted(KB_DIR.glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        for para in text.split("\n\n"):
            para = para.strip()
            if not para:
                continue
            merged = []
            for line in para.splitlines():
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if line.startswith("-") and merged:
                    merged[-1] += " " + line
                else:
                    merged.append(line)
            for line in merged:
                for block in split_long(line):
                    chunks.append((path.name, block))
    return chunks

chunks = load_chunks()
lens = [len(text) for name, text in chunks]
print("新策略块数:", len(chunks))
print("最长:", max(lens), "字")
print("最短:", min(lens), "字")
print("平均:", round(sum(lens) / len(lens)), "字")
