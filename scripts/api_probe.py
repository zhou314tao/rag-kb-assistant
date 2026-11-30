"""HTTP 请求探针：演示 requests 调用接口、状态码、超时与重试。

用法：
    python -m scripts.api_probe
"""

import time
import requests


def show_status(r):
    """根据状态码打印人话解释，返回是否成功。"""
    code = r.status_code
    print(f"状态码: {code}")
    if code == 200:
        print("200 = 成功")
        return True
    elif code == 404:
        print("404 = 地址不存在（URL 写错或资源没了）")
    elif code == 401:
        print("401 = 未登录（要带 API key）")
    elif code == 403:
        print("403 = 没权限（登录了但没资格）")
    elif code == 429:
        print("429 = 请求太频繁（被限流，要放慢或重试）")
    elif code >= 500:
        print("5xx = 服务器自己出错了")
    return False


def probe(url, timeout=5):
    """请求一个 URL，处理超时和连接错误。"""
    try:
        r = requests.get(url, timeout=timeout)
        print(f"响应前 100 字符: {r.text[:100]}")
        return show_status(r)
    except requests.Timeout:
        print(f"超时: 超过 {timeout} 秒没响应")
    except requests.ConnectionError:
        print("连接失败: 网络不通或域名写错")
    return False


def probe_with_retry(url, retries=3, timeout=5):
    """最多重试 retries 次，成功就停止。"""
    for i in range(1, retries + 1):
        print(f"\n--- 第 {i} 次尝试 ---")
        if probe(url, timeout):
            print("成功，停止重试")
            return True
        if i < retries:
            print("失败，等 1 秒后重试...")
            time.sleep(1)
    print(f"{retries} 次都失败了")
    return False


def demo_json():
    """演示 JSON 解析：服务器返回的 JSON 字符串转成 Python 字典。"""
    print("=== 演示 1：正常请求 + JSON 解析 ===")
    try:
        r = requests.get("https://httpbin.org/get", timeout=10)
        print(f"状态码: {r.status_code}")
        data = r.json()  # JSON 字符串 -> Python 字典
        print(f"你的公网 IP: {data['origin']}")
        print(f"请求的 URL: {data['url']}")
    except Exception as e:
        print(f"请求失败: {type(e).__name__}: {e}")


def main():
    demo_json()

    print("\n=== 演示 2：404 找不到 ===")
    probe("https://httpbin.org/status/404")

    print("\n=== 演示 3：超时（故意设极短超时）===")
    probe("https://httpbin.org/get", timeout=0.001)

    print("\n=== 演示 4：失败重试 3 次（请求 500 错误）===")
    probe_with_retry("https://httpbin.org/status/500")


if __name__ == "__main__":
    main()
