from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

URL = "https://www.selenium.dev/selenium/web/web-form.html"

def setup():
    options = webdriver.ChromeOptions()
    # 如需无头运行可打开下一行
    # options.add_argument("--headless=new")
    driver = webdriver.Chrome(options=options)
    driver.get(URL)
    # 确保标题已就绪
    WebDriverWait(driver, 10).until(EC.title_is("Web form"))
    return driver

def teardown(driver):
    driver.quit()

def test_eight_components():
    driver = setup()
    try:
        assert driver.title == "Web form"

        text_box = driver.find_element(By.NAME, "my-text")
        submit_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")

        text_box.send_keys("Selenium")
        submit_button.click()

        # 关键：等待新页面上的 #message 出现并可见
        message = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.ID, "message"))
        )
        assert message.text == "Received!"

        # 可选的额外校验：URL 已带上参数
        assert "my-text=Selenium" in driver.current_url
    finally:
        teardown(driver)

if __name__ == "__main__":
    test_eight_components()
