#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sousuo_selenium_param.py
对政务门户的站内搜索进行参数化截图验证（请确保已获授权）。

依赖：selenium、webdriver-manager（可选）
pip install selenium webdriver-manager
"""

import os
import re
import time
import csv
import logging
from datetime import datetime
import argparse

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    NoSuchElementException,
    ElementClickInterceptedException,
    TimeoutException,
    WebDriverException
)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

try:
    # 可选：自动管理 chromedriver
    from webdriver_manager.chrome import ChromeDriverManager
    from selenium.webdriver.chrome.service import Service as ChromeService
    _USE_WDM = True
except ImportError:
    _USE_WDM = False
    logger.warning("未安装 webdriver-manager，将使用系统 PATH 中的 chromedriver")


# --------------------------
# 工具函数
# --------------------------
def ts():
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def safe_mkdir(p):
    os.makedirs(p, exist_ok=True)


def sanitize(name: str) -> str:
    """用于文件名的关键词清洗"""
    name = re.sub(r"[^\u4e00-\u9fa5A-Za-z0-9._-]+", "_", name.strip())
    return name[:60] if len(name) > 60 else name


def find_one(driver, selector: str):
    """
    智能元素定位：根据选择器格式自动判断定位方式
    - XPath: 以 // 或 ( 开头
    - ID: 纯字母数字且无特殊字符
    - CSS: 其他情况
    """
    selector = selector.strip()
    
    # XPath 选择器
    if selector.startswith("//") or selector.startswith("("):
        logger.debug(f"使用 XPath 定位: {selector}")
        return driver.find_element(By.XPATH, selector)
    
    # ID 选择器（无空格且不含特殊字符）
    if " " not in selector and not any(c in selector for c in "#.[/"):
        try:
            logger.debug(f"尝试使用 ID 定位: {selector}")
            return driver.find_element(By.ID, selector)
        except NoSuchElementException:
            logger.debug(f"ID 定位失败，尝试 CSS 定位")
    
    # CSS 选择器
    try:
        logger.debug(f"使用 CSS 定位: {selector}")
        return driver.find_element(By.CSS_SELECTOR, selector)
    except NoSuchElementException:
        # 最后尝试 XPath
        logger.debug(f"CSS 定位失败，尝试 XPath 定位")
        try:
            return driver.find_element(By.XPATH, selector)
        except NoSuchElementException:
            logger.error(f"无法定位元素: {selector}")
            raise NoSuchElementException(f"无法使用任何方式定位元素: {selector}")


def save_screenshot(driver, outdir: str, prefix: str, keyword: str):
    """保存截图到指定目录，文件名包含前缀、关键词和时间戳"""
    safe_mkdir(outdir)
    fname = f"{prefix}_{sanitize(keyword)}_{ts()}.png"
    path = os.path.join(outdir, fname)
    try:
        driver.save_screenshot(path)
        logger.info(f"✅ 截图已保存：{os.path.abspath(path)}")
        return path
    except Exception as e:
        logger.error(f"❌ 截图保存失败：{e}")
        raise


# --------------------------
# 核心流程
# --------------------------
def run_once(driver, args, keyword: str):
    """执行一次搜索测试流程"""
    logger.info(f"\n▶ 开始搜索关键词：{keyword!r}")

    # 访问首页
    try:
        driver.get(args.url)
        logger.info(f"已访问首页：{args.url}")
    except TimeoutException:
        logger.error(f"页面加载超时：{args.url}")
        raise

    # 输入关键词
    try:
        input_el = find_one(driver, args.q_selector)
        input_el.click()
        try:
            input_el.clear()
        except Exception:
            pass
        input_el.send_keys(keyword)
        logger.info(f"已输入关键词：{keyword}")
    except NoSuchElementException as e:
        logger.error(f"无法找到搜索输入框：{args.q_selector}")
        raise

    # 点击按钮或回车提交
    btn_selector = args.button_selector.strip()
    old_handles = driver.window_handles
    
    if btn_selector:
        try:
            find_one(driver, btn_selector).click()
            logger.info("已点击搜索按钮")
        except (NoSuchElementException, ElementClickInterceptedException) as e:
            logger.warning(f"提交按钮点击失败：{e}，尝试使用回车键")
            input_el.send_keys(Keys.ENTER)
    else:
        logger.info("使用回车键提交搜索")
        input_el.send_keys(Keys.ENTER)

    # 等待结果页
    try:
        if not args.same_window:
            logger.info("等待新窗口打开...")
            WebDriverWait(driver, args.timeout).until(
                EC.new_window_is_opened(old_handles)
            )
            driver.switch_to.window(driver.window_handles[-1])
            logger.info("已切换到新窗口")

        if args.url_contains:
            logger.info(f"等待 URL 包含：{args.url_contains}")
            WebDriverWait(driver, args.timeout).until(
                EC.url_contains(args.url_contains)
            )
            logger.info(f"当前 URL：{driver.current_url}")
    except TimeoutException as e:
        logger.error(f"等待结果页超时：{e}")
        raise

    # 页面资源加载缓冲
    logger.info(f"等待页面加载完全（{args.post_wait}秒）...")
    time.sleep(args.post_wait)

    # 截图
    save_screenshot(driver, args.outdir, args.prefix, keyword)
    logger.info(f"✅ 关键词 {keyword!r} 搜索完成")


# --------------------------
# 初始化/销毁
# --------------------------
def setup_driver(args):
    """初始化 Chrome 浏览器驱动"""
    logger.info("正在初始化浏览器...")
    
    chrome_opts = webdriver.ChromeOptions()
    
    # 无头模式配置
    if args.headless:
        chrome_opts.add_argument("--headless=new")
        chrome_opts.add_argument("--window-size=1920,1080")
        logger.info("使用无头模式")
    else:
        chrome_opts.add_argument("--start-maximized")
        logger.info("使用有头模式（窗口最大化）")
    
    # 通用配置（提高稳定性）
    chrome_opts.add_argument("--disable-blink-features=AutomationControlled")  # 隐藏自动化特征
    chrome_opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_opts.add_experimental_option('useAutomationExtension', False)

    try:
        if _USE_WDM and not args.no_wdm:
            logger.info("使用 webdriver-manager 自动管理驱动")
            service = ChromeService(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=chrome_opts)
        else:
            logger.info("使用系统 PATH 中的 chromedriver")
            driver = webdriver.Chrome(options=chrome_opts)
        
        driver.set_page_load_timeout(args.page_load_timeout)
        logger.info(f"浏览器初始化成功（页面加载超时：{args.page_load_timeout}秒）")
        return driver
    except WebDriverException as e:
        logger.error(f"浏览器初始化失败：{e}")
        logger.error("请确保已安装 Chrome 浏览器和 chromedriver")
        raise


def teardown_driver(driver):
    """安全关闭浏览器"""
    try:
        driver.quit()
        logger.info("浏览器已关闭")
    except Exception as e:
        logger.warning(f"关闭浏览器时出现异常：{e}")


# --------------------------
# 参数
# --------------------------
def parse_args():
    p = argparse.ArgumentParser(
        description="站内搜索截图验证（参数化版）"
    )
    p.add_argument("--url", default="https://www.xianyang.gov.cn/",
                   help="首页 URL（默认：咸阳市政府网）")
    p.add_argument("--q-selector", dest="q_selector", default="q",
                   help="搜索输入框选择器（支持 ID/CSS/XPath，默认：q 表示 By.ID('q')）")
    p.add_argument("--button-selector", default=".xy-search button",
                   help="搜索按钮选择器（支持 CSS/XPath；留空则回车提交）")
    p.add_argument("--url-contains", dest="url_contains", default="qt=",
                   help="结果页 URL 应包含的字符串（留空不校验）")
    p.add_argument("--same-window", action="store_true",
                   help="结果是否在同窗口打开（默认新开窗口）")

    # 关键词来源
    p.add_argument("--keyword", "-k", action="append",
                   help="要搜索的关键词；可多次指定：-k 关键词1 -k 关键词2")
    p.add_argument("--keywords-file", help="从文件加载关键词（txt 每行一个；或 csv 第一列/列名keyword）")

    # 运行与输出
    p.add_argument("--outdir", default="screenshots", help="截图输出目录")
    p.add_argument("--prefix", default="search_result", help="截图文件名前缀")
    p.add_argument("--timeout", type=int, default=10, help="显式等待超时（秒）")
    p.add_argument("--post-wait", type=float, default=2.0, help="结果页额外等待（秒）")
    p.add_argument("--delay", type=float, default=1.0, help="两次搜索之间的间隔（秒）")
    p.add_argument("--page-load-timeout", type=int, default=30, help="页面加载超时（秒）")
    p.add_argument("--headless", action="store_true", help="无头模式运行")
    p.add_argument("--no-wdm", action="store_true", help="禁用 webdriver-manager（系统已配好驱动时可用）")
    return p.parse_args()


def load_keywords(args):
    """加载关键词列表（支持命令行参数、txt文件、csv文件）"""
    kws = []
    
    # 从命令行参数加载
    if args.keyword:
        kws.extend(args.keyword)
        logger.info(f"从命令行加载 {len(args.keyword)} 个关键词")
    
    # 从文件加载
    if args.keywords_file:
        if not os.path.exists(args.keywords_file):
            logger.warning(f"关键词文件不存在：{args.keywords_file}")
        else:
            try:
                if args.keywords_file.lower().endswith(".txt"):
                    # TXT 文件：每行一个关键词
                    with open(args.keywords_file, "r", encoding="utf-8") as f:
                        for line in f:
                            line = line.strip()
                            if line and not line.startswith("#"):  # 支持 # 注释
                                kws.append(line)
                    logger.info(f"从 TXT 文件加载 {len(kws)} 个关键词：{args.keywords_file}")
                else:
                    # CSV 文件：第一列或名为 keyword 的列
                    with open(args.keywords_file, "r", encoding="utf-8") as f:
                        reader = csv.DictReader(f)
                        if reader.fieldnames:
                            field = "keyword" if "keyword" in reader.fieldnames else reader.fieldnames[0]
                            count = 0
                            for row in reader:
                                v = (row.get(field) or "").strip()
                                if v:
                                    kws.append(v)
                                    count += 1
                            logger.info(f"从 CSV 文件加载 {count} 个关键词：{args.keywords_file}")
            except Exception as e:
                logger.error(f"读取关键词文件失败：{e}")
                raise
    
    # 去重但保持顺序
    seen = set()
    unique_kws = []
    for kw in kws:
        if kw not in seen:
            seen.add(kw)
            unique_kws.append(kw)
    
    if len(kws) != len(unique_kws):
        logger.info(f"去重后：{len(kws)} -> {len(unique_kws)} 个关键词")
    
    # 如果没有关键词，使用默认值
    if not unique_kws:
        logger.warning("未指定关键词，使用默认关键词")
        unique_kws = ["市长", "政府", "公告", "新闻"]
    
    return unique_kws


def main():
    """主函数：执行参数化搜索测试"""
    args = parse_args()
    keywords = load_keywords(args)

    logger.info("=" * 50)
    logger.info("参数配置")
    logger.info("=" * 50)
    for k, v in vars(args).items():
        logger.info(f"  {k}: {v}")
    logger.info("=" * 50)
    logger.info(f"共 {len(keywords)} 个关键词：{keywords}")
    logger.info("=" * 50)

    # 统计信息
    success_count = 0
    fail_count = 0
    failed_keywords = []
    
    driver = setup_driver(args)
    try:
        for i, kw in enumerate(keywords, 1):
            logger.info(f"\n{'=' * 50}")
            logger.info(f"[{i}/{len(keywords)}] 测试关键词：{kw!r}")
            logger.info("=" * 50)
            try:
                run_once(driver, args, kw)
                success_count += 1
            except Exception as e:
                logger.error(f"❌ 关键词 {kw!r} 执行失败：{e}", exc_info=True)
                fail_count += 1
                failed_keywords.append(kw)
            
            # 间隔延迟（最后一个不需要延迟）
            if i < len(keywords):
                logger.info(f"等待 {args.delay} 秒后继续...")
                time.sleep(args.delay)
    finally:
        teardown_driver(driver)
    
    # 打印测试总结
    logger.info("\n" + "=" * 50)
    logger.info("测试总结")
    logger.info("=" * 50)
    logger.info(f"总计：{len(keywords)} 个关键词")
    logger.info(f"✅ 成功：{success_count} 个")
    logger.info(f"❌ 失败：{fail_count} 个")
    if failed_keywords:
        logger.error(f"失败的关键词：{failed_keywords}")
    logger.info("=" * 50)
    
    return 0 if fail_count == 0 else 1


if __name__ == "__main__":
    main()
