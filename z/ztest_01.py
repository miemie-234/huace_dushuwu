from datetime import datetime
from ssl import Options
import os
import pytest
import selenium
from selenium.webdriver.chrome import webdriver
from selenium.webdriver.support.wait import WebDriverWait


def pytest_adoption(parser):
    parser.addoption("--headless", action="store_true", default=False, help="Run in headless mode")
    parser.addoption("--base_url", default="https://www.xianyang.gov.cn/", help="base url")
    parser.addoption("--timeout", type=int, default=10, help="explicit wait timeout (seconds)")

def save_screenshot(driver,keyword,save_dir="screenshots"):
    #若目录不存在创建目录
    os.makedirs(save_dir, exist_ok=True)
    #生成时间戳
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    #拼接文件名
    filename = f"search_{keyword}_{timestamp}.png"
    #拼接完整路径
    path = os.path.join("screenshot", filename)
    #selenium截图
    driver.save_screenshot(path)
    #打印绝对路径
    print(f"\n截图已保存：{os.path.abspath(path)}")

def wait_for_results(driver,timeout,expect_url_piece="qt="):
    wait = WebDriverWait(driver, timeout)
    #出现了新窗口/新标签页
    #url发生变化
    def new_windows_or_url_change(d):
        if len(d.window_handles) > len(d.old_handles):
            d.switch_to.window(d.window_handles[-1])
            return True
        else:
            return expect_url_piece in d.current_url
    #两者发生其一
    wait.until(new_windows_or_url_change)
    #等待页面加载
    wait.until(lambda d: d.execute_script("return document.readyState") == "complete")

@pytest.fixture(scope="function")
def driver(request):
    headless = request.config.getoption("headless")
    base_url = request.config.getoption("base_url")

    opts = Options()
    if headless:
        opts.add_argument("--headless=new")
        opts.add_argument("--window-size=1920,1080")
    else:
        opts.add_argument("--start-maximized")

    d = webdriver.Chrome(chrome_options=opts)
    d.get(base_url)
    try:
        yield d
    finally:
        d.quit()

@pytest.fixture(scope="function")
def timeout(request) -> int:
    """获取超时配置"""
    return request.config.getoption("--timeout")


