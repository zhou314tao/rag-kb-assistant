import json
import urllib.request

data = json.dumps({"question": "哪种动物爱吃鱼？"}).encode("utf-8")
req = urllib.request.Request(
    "http://127.0.0.1:8000/ask",
    data=data,
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(req) as resp:
    print(resp.read().decode("utf-8"))
