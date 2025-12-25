import os
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def sousuo():
    driver = setup()

    # 输入关键词并点击搜索
    driver.find_element(By.ID, "q").send_keys("市长")
    button = driver.find_element(By.CSS_SELECTOR, ".xy-search button")
    old_handles = driver.window_handles
    button.click()

    # 等待新窗口并切换
    WebDriverWait(driver, 10).until(EC.new_window_is_opened(old_handles))
    driver.switch_to.window(driver.window_handles[-1])
    WebDriverWait(driver, 10).until(EC.url_contains("qt="))

    # 等待几秒加载完全
    time.sleep(2)

    # 保存截图（带时间戳）
    save_screenshot(driver)

    teardown(driver)

def setup():
    driver = webdriver.Chrome()
    driver.get("https://www.xianyang.gov.cn/")
    driver.maximize_window()
    return driver

def teardown(driver):
    driver.quit()

def save_screenshot(driver):
    """保存截图并自动追加时间戳"""
    save_dir = "screenshots"
    os.makedirs(save_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"search_result_{timestamp}.png"
    path = os.path.join(save_dir, filename)
    driver.save_screenshot(path)
    print(f"截图已保存：{os.path.abspath(path)}")

if __name__ == "__main__":
    sousuo()
