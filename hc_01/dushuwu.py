from selenium import webdriver
from time import sleep
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.expected_conditions import title_is, title_contains
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.wait import WebDriverWait

driver = webdriver.Chrome()
driver.maximize_window()

driver.get('http://novel.hctestedu.com/user/login.html')
# wait = WebDriverWait(driver, 3).until(title_is('会员登录_读书屋'))
WebDriverWait(driver, 3).until(title_contains('会员登录'))

driver.find_element(By.ID, "txtUName").send_keys('17796710000')
driver.find_element(By.ID, "txtPassword").send_keys('123456')
driver.find_element(By.ID, "btnLogin").click()
# WebDriverWait(driver, 3).until(ec.text_to_be_present_in_element_value((By.XPATH, '//input[@value = "登录"]'), '登录'))

WebDriverWait(driver, 10).until(
    ec.presence_of_element_located((By.LINK_TEXT, '我的书架'))
)
# driver.find_element(By.LINK_TEXT, '全部作品').click()
# driver.find_element(By.LINK_TEXT, '30万字以下').click()
# sleep(1)
# driver.find_element(By.LINK_TEXT, "蚁的世界").click()
# sleep(2)

WebDriverWait(driver, 5).until(
    ec.element_to_be_clickable((By.LINK_TEXT, '全部作品'))
).click()

WebDriverWait(driver, 5).until(
    ec.element_to_be_clickable((By.LINK_TEXT, '30万字以下'))
).click()

WebDriverWait(driver, 5).until(
    ec.element_to_be_clickable((By.LINK_TEXT, "蚁的世界"))
).click()
name = driver.find_element(By.CSS_SELECTOR, "h1")

driver.find_element(By.ID, "cFavs").click()

# WebDriverWait(driver, 3).until(ec.visibility_of_element_located((By.LINK_TEXT, '已在书架')))
driver.implicitly_wait(5)
# sleep(5)

print(name.text)
driver.quit()

