import math
import time
import requests
import urllib3
from urllib3.exceptions import InsecureRequestWarning
from requests.exceptions import RequestException, ConnectTimeout

# 关闭 verify=False 带来的警告
urllib3.disable_warnings(InsecureRequestWarning)

URL = "https://mytest.so-gov.cn/cpsservice/query/s"

HEADERS = {
    "accept": "application/json, text/javascript, */*; q=0.01",
    "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
    "origin": "https://mytest.so-gov.cn",
    "referer": "https://mytest.so-gov.cn/4500000123_zck/",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36",
    "x-requested-with": "XMLHttpRequest",
}

COOKIES = {
    "CPS_SESSION": "0A7FA172457ED48BFF535E235595FB65",
    "JSESSIONID": "4F506FAD3B754AC30FA5EA0B16331F25",
}

session = requests.Session()

all_docs = []


def fetch_list(ml_zc_fwdz=None):
    """
    ml_zc_fwdz: 左侧分类，比如 "桂政发"、"桂政办发"，不传就是“全部”
    """
    global all_docs
    page = 1
    total_pages = None
    last_ids = None  # 用来检测“这一页和上一页完全一样”的情况

    while True:
        data = {
            "siteCode": "4500000123_zck",
            "pageSize": "10",
            "page": str(page),
            "qt": "",
            "tab": "6ae04c4e5cf660517df96968fd979c7d",
            "ie": "49e60b9b-a44e-4398-89c4-d51595cbbe6c",
            "sitecodeInParam": "4500000123",
        }

        if ml_zc_fwdz:
            data["ML_ZC_FWDZ"] = ml_zc_fwdz

        # 简单重试机制
        for attempt in range(3):
            try:
                resp = session.post(
                    URL,
                    headers=HEADERS,
                    cookies=COOKIES,
                    data=data,
                    timeout=10,
                    verify=False,
                )
                resp.raise_for_status()
                break
            except ConnectTimeout:
                print(f"第 {page} 页连接超时，第 {attempt + 1} 次重试...")
                if attempt == 2:
                    print("重试多次仍失败，停止爬取。")
                    return
                time.sleep(2)
            except RequestException as e:
                print(f"第 {page} 页请求失败：{e}")
                return

        j = resp.json()
        search = j["data"]["result"]["search"]
        docs = search.get("docs", [])

        # 第一次请求时计算总页数
        if total_pages is None:
            total = search.get("total", 0)
            page_size = search.get("currentNum", len(docs))
            total_pages = math.ceil(total / page_size) if page_size else 1
            print(f"共 {total} 条记录，约 {total_pages} 页")

        if not docs:
            print(f"第 {page} 页无数据，停止。")
            break

        # 如果这一页的 id 集合和上一页完全一样，说明后端开始“兜底”了
        ids = {d.get("id") for d in docs}
        if last_ids is not None and ids == last_ids:
            print(f"第 {page} 页数据和上一页完全相同，怀疑已超出真实页数，停止。")
            break
        last_ids = ids

        print(f"\n=== 第 {page} 页 ===")
        for d in docs:
            print(d["title"], d["url"])
            all_docs.append(d)

        # 到最后一页就退出
        if page >= total_pages:
            print("已到最后一页。")
            break

        page += 1
        time.sleep(0.3)  # 稍微礼貌一点，别打得太猛


def check_dead_links(docs):
    """
    docs: 列表，每项至少包含 'title' 和 'url'
    检查死链，包括：空链接、404、500、超时等
    """
    dead = []

    for i, d in enumerate(docs, start=1):
        url = d.get("url")
        title = d.get("title", "")
        
        # 检查空链接
        if not url or url.strip() == "":
            print(f"[{i}/{len(docs)}] ⚠️ 空链接：{title}")
            dead.append((title, "(空链接)", "EMPTY_URL"))
            continue

        try:
            print(f"[{i}/{len(docs)}] 正在检查：{title}")
            print(f"    -> {url}")
            resp = session.get(
                url,
                timeout=10,
                verify=False,
                allow_redirects=True,
            )
            code = resp.status_code
            if code >= 400:
                print(f"  ❌ 异常状态码：{code}")
                dead.append((title, url, code))
            else:
                print(f"  ✅ 正常 ({code})")
        except RequestException as e:
            print(f"  ❌ 请求异常：{e}")
            dead.append((title, url, "EXCEPTION"))

        time.sleep(0.2)

    # 分类统计
    empty_count = sum(1 for _, _, code in dead if code == "EMPTY_URL")
    error_code_count = sum(1 for _, _, code in dead if isinstance(code, int) and code >= 400)
    exception_count = sum(1 for _, _, code in dead if code == "EXCEPTION")
    
    print("\n" + "=" * 80)
    print("检查完成")
    print("=" * 80)
    print(f"总计检查：{len(docs)} 条")
    print(f"  ✅ 正常：{len(docs) - len(dead)} 条")
    print(f"  ❌ 异常：{len(dead)} 条")
    print(f"     - 空链接：{empty_count} 条")
    print(f"     - 错误状态码（4xx/5xx）：{error_code_count} 条")
    print(f"     - 请求异常（超时/连接失败）：{exception_count} 条")
    print("=" * 80)
    
    if dead:
        print("\n死链详情：")
        for title, url, code in dead:
            print(f"  [{code}] {title}")
            if url != "(空链接)":
                print(f"       {url}")

    # 保存到文件
    with open("dead_links.txt", "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("死链检测报告\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"检测时间：{time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"总计检查：{len(docs)} 条\n")
        f.write(f"正常：{len(docs) - len(dead)} 条\n")
        f.write(f"异常：{len(dead)} 条\n")
        f.write(f"  - 空链接：{empty_count} 条\n")
        f.write(f"  - 错误状态码：{error_code_count} 条\n")
        f.write(f"  - 请求异常：{exception_count} 条\n")
        f.write("\n" + "=" * 80 + "\n")
        f.write("死链详情\n")
        f.write("=" * 80 + "\n\n")
        
        for i, (title, url, code) in enumerate(dead, 1):
            f.write(f"{i}. [{code}] {title}\n")
            if url != "(空链接)":
                f.write(f"   {url}\n")
            f.write("\n")
    
    print(f"\n✅ 死链检测报告已保存到 dead_links.txt")


def main():
    """主函数：遍历多个分类，分别抓取"""
    
    # 尝试从配置文件加载分类
    try:
        from categories_config import CATEGORIES as categories
        print("✅ 已从 categories_config.py 加载分类配置")
    except ImportError:
        # 如果配置文件不存在，使用默认配置
        print("⚠️ 未找到 categories_config.py，使用默认配置")
        categories = [
            {"name": "全部", "value": None},
            {"name": "桂政发", "value": "桂政发"},
            {"name": "桂政办发", "value": "桂政办发"},
            {"name": "桂政函", "value": "桂政函"},
            {"name": "桂政办函", "value": "桂政办函"},
        ]
    
    print("=" * 80)
    print(f"共配置 {len(categories)} 个分类，准备开始抓取")
    print("=" * 80)
    
    global all_docs
    all_results = {}  # 存储每个分类的结果
    
    for i, cat in enumerate(categories, 1):
        name = cat["name"]
        value = cat["value"]
        
        print(f"\n{'=' * 80}")
        print(f"[{i}/{len(categories)}] 开始抓取分类：【{name}】")
        if value:
            print(f"  ML_ZC_FWDZ = {value}")
        else:
            print(f"  ML_ZC_FWDZ = (空，表示全部)")
        print("=" * 80)
        
        # 重置全局变量
        all_docs = []
        
        # 抓取该分类的数据
        try:
            fetch_list(ml_zc_fwdz=value)
            all_results[name] = all_docs.copy()
            print(f"\n✅ 分类【{name}】抓取完成，共 {len(all_docs)} 条记录")
        except Exception as e:
            print(f"\n❌ 分类【{name}】抓取失败：{e}")
            all_results[name] = []
        
        # 分类之间延迟，避免请求过快
        if i < len(categories):
            print(f"\n⏳ 等待 2 秒后继续下一个分类...")
            time.sleep(2)
    
    # 打印汇总信息
    print("\n" + "=" * 80)
    print("抓取汇总")
    print("=" * 80)
    total_count = 0
    for name, docs in all_results.items():
        count = len(docs)
        total_count += count
        print(f"  【{name}】: {count} 条")
    print(f"  总计: {total_count} 条")
    print("=" * 80)
    
    # 可选：检查死链（全部数据）
    print("\n是否检查死链？这可能需要较长时间...")
    all_combined = []
    for docs in all_results.values():
        all_combined.extend(docs)
    
    if all_combined:
        choice = input(f"共 {len(all_combined)} 条链接，是否检查死链？(y/N): ").strip().lower()
        if choice == 'y':
            print("\n开始检查死链...")
            check_dead_links(all_combined)
    
    # 保存结果到文件
    save_results(all_results)


def save_results(all_results):
    """保存结果到文件"""
    import json
    import csv
    
    # 1. 保存为 JSON
    with open("results.json", "w", encoding="utf-8") as f:
        json_data = {}
        for name, docs in all_results.items():
            json_data[name] = docs
        json.dump(json_data, f, ensure_ascii=False, indent=2)
    print("\n✅ 结果已保存到 results.json")
    
    # 2. 保存为 CSV
    with open("results.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["分类", "标题", "链接", "ID"])
        
        for name, docs in all_results.items():
            for doc in docs:
                writer.writerow([
                    name,
                    doc.get("title", ""),
                    doc.get("url", ""),
                    doc.get("id", "")
                ])
    print("✅ 结果已保存到 results.csv")
    
    # 3. 保存为纯文本（按分类）
    with open("results.txt", "w", encoding="utf-8") as f:
        for name, docs in all_results.items():
            f.write(f"\n{'=' * 80}\n")
            f.write(f"分类：{name}（共 {len(docs)} 条）\n")
            f.write(f"{'=' * 80}\n\n")
            
            for i, doc in enumerate(docs, 1):
                f.write(f"[{i}] {doc.get('title', '')}\n")
                f.write(f"    {doc.get('url', '')}\n\n")
    print("✅ 结果已保存到 results.txt")


if __name__ == "__main__":
    main()
