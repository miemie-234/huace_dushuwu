import os
import pytest
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# ========== 命令行选项 ==========
def pytest_addoption(parser):
    """添加自定义命令行选项"""
    parser.addoption("--headless", action="store_true", help="run in headless mode")
    parser.addoption("--base-url", default="https://www.xianyang.gov.cn/", help="base url")
    parser.addoption("--timeout", type=int, default=10, help="explicit wait timeout (seconds)")


# ========== 通用工具函数 ==========
def save_screenshot(driver, keyword, save_dir="screenshots"):
    """保存截图并自动追加时间戳和关键词"""
    os.makedirs(save_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"search_{keyword}_{timestamp}.png"
    path = os.path.join(save_dir, filename)
    driver.save_screenshot(path)
    print(f"\n截图已保存：{os.path.abspath(path)}")


def wait_for_results(driver, old_handles, timeout, expect_url_piece="qt="):
    """等待"新窗口打开或当前页 URL 变化"为止；随后等待页面 ready"""
    wait = WebDriverWait(driver, timeout)
    
    def new_window_or_url_change(d):
        # 新窗口
        if len(d.window_handles) > len(old_handles):
            d.switch_to.window(d.window_handles[-1])
            return True
        # 或者当前页 URL 已经变成结果页
        return expect_url_piece in d.current_url
    
    wait.until(new_window_or_url_change)
    # 等页面 ready（比硬 sleep 稳）
    wait.until(lambda d: d.execute_script("return document.readyState") == "complete")


# ========== Fixtures ==========
@pytest.fixture(scope="function")
def driver(request):
    """初始化和清理浏览器"""
    headless = request.config.getoption("--headless")
    base_url = request.config.getoption("--base-url")
    
    opts = Options()
    if headless:
        opts.add_argument("--headless=new")
        opts.add_argument("--window-size=1920,1080")  # 无头时给定尺寸便于完整截图
    else:
        opts.add_argument("--start-maximized")
    
    d = webdriver.Chrome(options=opts)
    d.get(base_url)
    
    try:
        yield d
    finally:
        d.quit()


@pytest.fixture(scope="function")
def timeout(request) -> int:
    """获取超时配置"""
    return request.config.getoption("--timeout")


# ========== Tests ==========
class TestSearch:
    """搜索功能的参数化测试"""
    
    @pytest.mark.parametrize(
        "keyword,expected_text",
        [
            pytest.param("市长", "市长", id="市长"),
            pytest.param("政府", "政府", id="政府"),
            pytest.param("公告", "公告", id="公告"),
            pytest.param("新闻", "新闻", id="新闻"),
        ],
    )
    def test_search(self, driver, timeout, keyword, expected_text):
        """参数化搜索测试"""
        # 等待并输入关键词
        search_input = WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((By.ID, "q"))
        )
        search_input.clear()
        search_input.send_keys(keyword)
        
        # 等待并点击按钮
        button = WebDriverWait(driver, timeout).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, ".xy-search button"))
        )
        old_handles = driver.window_handles
        button.click()
        
        # 等待结果页（新窗口 or 同窗口）
        wait_for_results(driver, old_handles, timeout, expect_url_piece="qt=")
        
        # 无论断言通过与否都截图，方便排查
        try:
            page_source = driver.page_source
            assert expected_text in page_source, f"未在结果页中找到关键词: {expected_text}"
        finally:
            save_screenshot(driver, keyword)


if __name__ == "__main__":
    # 直接 python 运行本文件
    pytest.main(["-v", "-s", __file__])
