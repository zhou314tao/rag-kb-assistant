class Dog:
    species = "犬科"
    def __init__(self, name):
        self.name = name
        self._age = 1
    @property
    def age(self):
        return self._age
    @age.setter
    def age(self, value):
        if not 0 <= value <= 20:
            raise ValueError("age 必须在 0-20")
        self._age = value
    def speak(self):
        return f"{self.name}: 汪"

class Puppy(Dog):
    def speak(self):
        return super().speak() + "（幼犬）"

class EmptyFolderError(Exception):
    pass

def read_age(x):
    try:
        age = int(x)
        if age < 0:
            raise ValueError("年龄不能为负")
    except ValueError as e:
        print("捕获:", e)
        age = 0
    else:
        print("没出错")
    finally:
        print("无论如何都执行")
    return age

d = Puppy("旺财")
d.age = 3
print(d.name, d.species, d.speak(), d.age)
print(read_age("abc"))

from pathlib import Path
import re

p = Path("data/sample/a.txt")
print(p.name, p.stem, p.suffix, p.parent)
folder = Path("data/sample")
print([f.name for f in folder.glob("*.txt")])

text = "联系 zhang@example.com，日期 2026-11-28，网站 https://www.example.com/a"
print(re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", text))
print(re.findall(r"\d{4}-\d{2}-\d{2}", text))
print(re.findall(r"https?://[^\s]+", text))
