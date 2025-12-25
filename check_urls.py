import requests
import urllib3
from urllib3.exceptions import InsecureRequestWarning
from requests.exceptions import RequestException, ConnectTimeout
import time

# 关闭 verify=False 的警告
urllib3.disable_warnings(InsecureRequestWarning)

session = requests.Session()

def check_urls(file_path):
    urls = []

    # 读取文件中的 URL，一行一个
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            urls.append(line.strip())

    dead = []

    for i, url in enumerate(urls, start=1):
        print(f"[{i}/{len(urls)}] 检查：{url or '(空链接)'}")

        # ① 空 URL
        if not url:
            print("  ❌ EMPTY_URL：链接为空")
            dead.append((url, "EMPTY_URL"))
            continue

        try:
            resp = session.get(
                url,
                timeout=10,
                verify=False,
                allow_redirects=True
            )

            code = resp.status_code

            # ② 状态码异常
            if code >= 400:
                print(f"  ❌ HTTP错误：{code}")
                dead.append((url, code))
                continue

            text = resp.text.strip()

            # ③ 内容为空
            if text == "":
                print("  ❌ EMPTY_CONTENT：页面内容为空")
                dead.append((url, "EMPTY_CONTENT"))
                continue

            # ④ 内容太短（异常页面）
            if len(text) < 50:
                print("  ❌ VERY_SHORT_CONTENT：内容过短")
                dead.append((url, "VERY_SHORT_CONTENT"))
                continue

            # 正常链接
            # print("  ✔ 正常")

        except RequestException as e:
            print(f"  ❌ 请求异常：{e}")
            dead.append((url, "EXCEPTION"))

        time.sleep(0.1)

    print("\n=== 检查完成，疑似空/死链 {0} 条 ===".format(len(dead)))
    for url, status in dead:
        print(f"[{status}] {url}")

    # 保存到文件
    with open("dead_links.txt", "w", encoding="utf-8") as f:
        for url, status in dead:
            f.write(f"[{status}] {url}\n")


if __name__ == "__main__":
    check_urls("links.txt")   # 修改成你的文件名
