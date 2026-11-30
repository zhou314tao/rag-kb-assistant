"""NumPy / Pandas 入门练习：用最小的例子看懂数组统计、缺失值、分组聚合。

运行：
    python notes/data_basics.py

所有数据都写死在文件里，不依赖外部文件，直接跑即可。
"""

# ========== 第一部分：NumPy ==========
# C 类比：numpy 的 array 就是 C 的数组，但支持"整块运算"，不用手写循环。
import numpy as np

scores = np.array([85, 92, 78, 88, 95])
print("=== NumPy 数组 ===")
print("整个数组:", scores)
print("第 1 个:", scores[0])          # 和 C 数组一样，下标从 0 开始
print("最后 1 个:", scores[-1])       # Python 特有：-1 是倒数第一个
print("切片 1-3:", scores[1:3])       # 取下标 1、2，不含 3

# 整块统计：C 里要写循环累加，numpy 一行搞定
print("平均分:", scores.mean())
print("最高分:", scores.max())
print("最低分:", scores.min())
print("总分:", scores.sum())

# 整块运算：C 里要 for 循环每个元素 +5，numpy 直接相加
print("每人加 5 分:", scores + 5)


# ========== 第二部分：Pandas ==========
# C 类比：DataFrame 就是"结构体数组"，或者一张 Excel 表格。
# 每一列是一个字段，每一行是一条记录。
import pandas as pd

data = {
    "姓名": ["张三", "李四", "王五", "赵六", "钱七", "孙八"],
    "班级": ["A", "A", "B", "B", "A", "B"],
    "语文": [85, 92, 78, 88, 90, 76],
    "数学": [90, 88, None, 95, 85, 80],   # None 表示缺失（王五没考数学）
}
df = pd.DataFrame(data)

print("\n=== Pandas 表格 ===")
print(df)

# 缺失值：王五的数学是空（NaN）。fillna 用某个值填掉。
# 这里用"全班数学平均分"来填，比直接填 0 合理。
math_mean = df["数学"].mean()           # mean() 会自动跳过空值
print("\n数学平均分（自动忽略空值）:", math_mean)
df["数学"] = df["数学"].fillna(math_mean)
print("填充缺失值后:")
print(df)

# 分组聚合：按班级分组，分别算语文、数学的平均分。
# 对应 SQL 的：SELECT 班级, AVG(语文), AVG(数学) FROM 表 GROUP BY 班级
print("\n=== 按班级分组统计（对应 SQL GROUP BY）===")
result = df.groupby("班级")[["语文", "数学"]].mean()
print(result)

# 分组后还能排序
print("\n按语文平均分降序:")
print(result.sort_values("语文", ascending=False))
