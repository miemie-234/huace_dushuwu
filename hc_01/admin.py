from time import time, sleep
from selenium import webdriver
import requests
from selenium.webdriver.common.by import By
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as ec

driver = webdriver.Chrome()
driver.maximize_window()

driver.get("http://novel-admin.hctestedu.com/login")
wait = WebDriverWait(driver, 10)
driver.add_cookie({"name": "JSESSIONID", "value": "32cc86c6-3596-47bf-8ec9-f566bf4d7aa1"})
driver.get("http://novel-admin.hctestedu.com/index")


sleep(3)

wait.until(
    ec.element_to_be_clickable((By.XPATH, "//span[text()='系统管理']"))
).click()
sleep(3)
wait.until(ec.visibility_of_element_located((By.XPATH, "//*[@class='active']/ul/li[1]/a"))).click()

wait.until(ec.frame_to_be_available_and_switch_to_it("iframe2"))

# add = driver.find_element(By.CLASS_NAME, "btn  btn-primary")   不能有空格
add_btn = wait.until(
    ec.element_to_be_clickable((By.CSS_SELECTOR, ".btn.btn-primary"))
)
add_btn.click()
print(driver.current_url)
driver.switch_to.default_content()

# 2. 切换到「选择部门」iframe（id 是 layui-layer-iframe1）
dept_iframe = wait.until(
    ec.presence_of_element_located(
        (By.ID, "layui-layer-iframe1")
    )
)
driver.switch_to.frame(dept_iframe)

# 3. 等部门树加载完成（jsTree）
wait.until(
    ec.presence_of_element_located(
        (By.CLASS_NAME, "jstree")
    )
)

# 4. 选择具体部门（示例：技术部）
dept_node = wait.until(
    ec.element_to_be_clickable(
        (By.XPATH, "//a[contains(@class,'jstree-anchor') and .//span[text()='技术部']]")
    )
)
dept_node.click()

# 5. 回到新增用户 iframe（部门选中后会自动回填）
driver.switch_to.default_content()

# 找回“新增用户”的 iframe
add_iframe = wait.until(
    ec.presence_of_element_located(
        (By.XPATH, "//iframe[contains(@src,'/sys/user/add')]")
    )
)
driver.switch_to.frame(add_iframe)

# 6. 校验部门是否已回填（非常推荐）
dept_name_value = driver.find_element(By.ID, "deptName").get_attribute("value")
dept_id_value = driver.find_element(By.ID, "deptId").get_attribute("value")

print("部门名称:", dept_name_value)
print("部门ID:", dept_id_value)# print(len(driver.find_elements(By.TAG_NAME, "iframe")))