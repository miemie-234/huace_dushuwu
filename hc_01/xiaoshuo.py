from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

driver = webdriver.Chrome()
driver.maximize_window()

try:
    driver.get('http://novel.hctestedu.com/')

    # 1) id 定位输入框并输入关键词
    txt = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, 'searchKey'))
    )
    txt.clear()
    txt.send_keys('云上夕轮')

    # 2) class 定位按钮 -> 等待可点击后点击
    button = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.CLASS_NAME, 'search_btn'))
    )
    button.click()

    # 3) 等待结果出现目标链接文本
    WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.LINK_TEXT, '云上夕轮'))
    )

    # 4) 断言
    res = driver.find_element(By.LINK_TEXT, '云上夕轮').text
    assert res == '云上夕轮', f"期望 '云上夕轮'，实际 '{res}'"
    print("用例通过")

finally:
    driver.quit()
