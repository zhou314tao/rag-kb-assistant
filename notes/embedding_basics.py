# 目标：把文字变成一组数字（向量）

a = "cat dog"
b = "dog cat"

words = ["cat", "dog","bird"]

va = [a.split().count(w) for w in words]
vb = [b.split().count(w) for w in words]

print("词表:", words)
print("a:", a, "->", va)
print("b:", b, "->", vb)
