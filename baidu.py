from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager

driver = webdriver.Chrome(ChromeDriverManager().install())
driver.get("https://chat.so-gov.cn/sample_v4/?siteCode=6104000004")

# 找输入框
box = driver.find_element(By.CSS_SELECTOR, 'textarea')
box.send_keys("如何申请护照？")
box.send_keys(Keys.ENTER)

# 等待回答出现
import time
time.sleep(5)

# 抓取回答
answers = driver.find_elements(By.CSS_SELECTOR, ".bot, .answer, .message.bot")
for a in answers:
    print(a.text)

driver.save_screenshot("sogov_test.png")
driver.quit()
