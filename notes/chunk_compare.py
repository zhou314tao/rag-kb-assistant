# 看当前"按行切块"的问题：长短是否悬殊
from pathlib import Path

KB_DIR = Path("data/kb")
chunks = []
for path in sorted(KB_DIR.glob("*.txt")):
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            chunks.append((path.name, line))

lens = [len(text) for name, text in chunks]
print("块数:", len(chunks))
longest = max(chunks, key=lambda c: len(c[1]))
shortest = min(chunks, key=lambda c: len(c[1]))
print("最长:", len(longest[1]), "字 |", longest[0], "|", longest[1][:30])
print("最短:", len(shortest[1]), "字 |", shortest[0], "|", shortest[1])
print("平均:", round(sum(lens) / len(lens)), "字")
