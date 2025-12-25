# Selenium + Pytest 参数化 UI 测试笔记

## 📋 目录
1. [项目概述](#项目概述)
2. [代码结构](#代码结构)
3. [核心概念详解](#核心概念详解)
4. [代码逐行解析](#代码逐行解析)
5. [运行方式](#运行方式)
6. [常见问题](#常见问题)

---

## 项目概述

本项目实现了基于 **Selenium** 和 **pytest** 的参数化 UI 自动化测试，用于测试咸阳政府网站的搜索功能。

**测试目标：**
- 搜索不同关键词（市长、政府、公告、新闻）
- 验证搜索结果是否包含关键词
- 自动截图保存测试结果

**技术栈：**
- Python 3.x
- Selenium WebDriver
- pytest 测试框架
- Chrome 浏览器

---

## 代码结构

```
selenium_study/
├── sousuo_pytest_param.py       # 主测试文件
├── screenshots/                  # 截图保存目录（自动创建）
│   ├── search_市长_20251103_143025.png
│   ├── search_政府_20251103_143027.png
│   ├── search_公告_20251103_143030.png
│   └── search_新闻_20251103_143033.png
└── selenium_pytest_参数化测试笔记.md  # 本笔记
```

---

## 核心概念详解

### 1. Pytest Fixture（固定装置）

**作用：** 管理测试的前置和后置操作

```python
@pytest.fixture(scope="function")
def driver(self):
    # ========== setup（前置操作）==========
    driver = webdriver.Chrome()
    driver.get("https://www.xianyang.gov.cn/")
    driver.maximize_window()
    
    yield driver  # 返回 driver 给测试函数
    
    # ========== teardown（后置操作）==========
    driver.quit()
```

**Scope 作用域：**
- `function`（默认）：每个测试函数运行前后都执行
- `class`：每个测试类运行前后执行一次
- `module`：每个模块运行前后执行一次
- `session`：整个测试会话运行前后执行一次

**优势：**
- ✅ 自动管理资源（不需要手动关闭浏览器）
- ✅ 代码复用（多个测试共享同一个 fixture）
- ✅ 测试隔离（每个测试都有独立的浏览器实例）

---

### 2. 参数化测试 `@pytest.mark.parametrize`

**作用：** 用不同的数据运行同一个测试

```python
@pytest.mark.parametrize("keyword,expected_text", [
    ("市长", "市长"),
    ("政府", "政府"),
    ("公告", "公告"),
    ("新闻", "新闻"),
])
def test_search(self, driver, keyword, expected_text):
    # 测试代码
```

**执行流程：**
```
pytest 自动生成 4 个测试用例：
1. test_search[市长-市长]
2. test_search[政府-政府]
3. test_search[公告-公告]
4. test_search[新闻-新闻]
```

**参数说明：**
- 第一个参数：`"keyword,expected_text"` - 参数名（用逗号分隔）
- 第二个参数：列表 - 每个元组是一组测试数据

**高级用法：**
```python
# 单个参数
@pytest.mark.parametrize("keyword", ["市长", "政府", "公告"])

# 多个参数（笛卡尔积）
@pytest.mark.parametrize("browser", ["chrome", "firefox"])
@pytest.mark.parametrize("keyword", ["市长", "政府"])
# 会生成 2×2=4 个测试用例
```

---

### 3. Selenium 显式等待

**WebDriverWait：** 等待特定条件满足

```python
WebDriverWait(driver, 10).until(EC.new_window_is_opened(old_handles))
```

**参数：**
- `driver`：浏览器驱动对象
- `10`：最长等待时间（秒）
- `EC`：expected_conditions（期望条件）

**常用等待条件：**
```python
from selenium.webdriver.support import expected_conditions as EC

# 等待元素可见
EC.visibility_of_element_located((By.ID, "element_id"))

# 等待元素可点击
EC.element_to_be_clickable((By.ID, "button_id"))

# 等待新窗口打开
EC.new_window_is_opened(old_handles)

# 等待 URL 包含指定文本
EC.url_contains("search")

# 等待标题包含指定文本
EC.title_contains("搜索结果")
```

**隐式等待 vs 显式等待：**
| 类型 | 代码 | 优缺点 |
|------|------|--------|
| 隐式等待 | `driver.implicitly_wait(10)` | 全局生效，但不够灵活 |
| 显式等待 | `WebDriverWait(driver, 10).until(...)` | 针对特定元素，更精确 |

---

## 代码逐行解析

### 完整代码

```python
import os
import time
import pytest
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class TestSearch:
    """搜索功能的参数化测试类"""
    
    @pytest.fixture(scope="function")
    def driver(self):
        """初始化和清理浏览器的 fixture"""
        driver = webdriver.Chrome()
        driver.get("https://www.xianyang.gov.cn/")
        driver.maximize_window()
        yield driver
        driver.quit()
    
    @pytest.mark.parametrize("keyword,expected_text", [
        ("市长", "市长"),
        ("政府", "政府"),
        ("公告", "公告"),
        ("新闻", "新闻"),
    ])
    def test_search(self, driver, keyword, expected_text):
        """参数化搜索测试"""
        # 输入关键词并点击搜索
        driver.find_element(By.ID, "q").send_keys(keyword)
        button = driver.find_element(By.CSS_SELECTOR, ".xy-search button")
        old_handles = driver.window_handles
        button.click()
        
        # 等待新窗口并切换
        WebDriverWait(driver, 10).until(EC.new_window_is_opened(old_handles))
        driver.switch_to.window(driver.window_handles[-1])
        WebDriverWait(driver, 10).until(EC.url_contains("qt="))
        
        # 等待页面加载完全
        time.sleep(2)
        
        # 验证搜索结果（可选）
        page_source = driver.page_source
        assert expected_text in page_source, f"未找到关键词: {expected_text}"
        
        # 保存截图
        self.save_screenshot(driver, keyword)
    
    def save_screenshot(self, driver, keyword):
        """保存截图并自动追加时间戳和关键词"""
        save_dir = "screenshots"
        os.makedirs(save_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"search_{keyword}_{timestamp}.png"
        path = os.path.join(save_dir, filename)
        driver.save_screenshot(path)
        print(f"\n截图已保存：{os.path.abspath(path)}")


if __name__ == "__main__":
    # 使用 pytest 运行测试
    pytest.main(["-v", "-s", __file__])
```

---

### 详细解析

#### 1. 导入模块（第 1-8 行）

```python
import os          # 文件和目录操作
import time        # 时间延迟
import pytest      # pytest 测试框架
from datetime import datetime  # 生成时间戳
from selenium import webdriver  # Selenium 浏览器驱动
from selenium.webdriver.common.by import By  # 元素定位方式
from selenium.webdriver.support.ui import WebDriverWait  # 显式等待
from selenium.webdriver.support import expected_conditions as EC  # 等待条件
```

---

#### 2. 测试类（第 11 行）

```python
class TestSearch:
```

**pytest 命名规范：**
- 测试文件：`test_*.py` 或 `*_test.py`
- 测试类：`Test*`
- 测试方法：`test_*`

---

#### 3. Fixture - 浏览器管理（第 14-21 行）

```python
@pytest.fixture(scope="function")
def driver(self):
    driver = webdriver.Chrome()          # 创建 Chrome 浏览器
    driver.get("https://www.xianyang.gov.cn/")  # 访问网站
    driver.maximize_window()              # 最大化窗口
    yield driver                          # 返回给测试方法
    driver.quit()                         # 测试后关闭浏览器
```

**执行顺序：**
```
1. 创建浏览器
2. 访问网站
3. 最大化窗口
4. 执行测试（yield 暂停）
5. 关闭浏览器
```

---

#### 4. 参数化装饰器（第 23-28 行）

```python
@pytest.mark.parametrize("keyword,expected_text", [
    ("市长", "市长"),
    ("政府", "政府"),
    ("公告", "公告"),
    ("新闻", "新闻"),
])
```

**实际效果：**
- 生成 4 个独立的测试用例
- 每个测试使用不同的关键词
- pytest 会显示每个测试的参数

---

#### 5. 测试方法（第 29-50 行）

```python
def test_search(self, driver, keyword, expected_text):
```

**参数来源：**
- `self`：类方法必需
- `driver`：来自 fixture（第 14 行）
- `keyword, expected_text`：来自参数化装饰器（第 23 行）

**测试步骤：**

##### 步骤 1：输入关键词（第 32-36 行）
```python
driver.find_element(By.ID, "q").send_keys(keyword)  # 定位搜索框，输入关键词
button = driver.find_element(By.CSS_SELECTOR, ".xy-search button")  # 定位搜索按钮
old_handles = driver.window_handles  # 保存当前窗口句柄
button.click()  # 点击搜索
```

##### 步骤 2：处理新窗口（第 38-40 行）
```python
# 等待新窗口打开
WebDriverWait(driver, 10).until(EC.new_window_is_opened(old_handles))

# 切换到最新的窗口
driver.switch_to.window(driver.window_handles[-1])

# 等待搜索结果页面加载（URL 包含 qt= 参数）
WebDriverWait(driver, 10).until(EC.url_contains("qt="))
```

**窗口切换说明：**
```python
# driver.window_handles 返回所有窗口句柄的列表
# 例如：['CDwindow-123', 'CDwindow-456']
# [-1] 表示最后一个元素，即最新打开的窗口
```

##### 步骤 3：验证和截图（第 43-50 行）
```python
time.sleep(2)  # 等待页面完全加载

# 断言验证
page_source = driver.page_source  # 获取页面源代码
assert expected_text in page_source, f"未找到关键词: {expected_text}"

# 保存截图
self.save_screenshot(driver, keyword)
```

---

#### 6. 截图保存方法（第 52-60 行）

```python
def save_screenshot(self, driver, keyword):
    save_dir = "screenshots"
    os.makedirs(save_dir, exist_ok=True)  # 创建目录（exist_ok=True 表示目录存在时不报错）
    
    # 生成时间戳：20251103_143025
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 生成文件名：search_市长_20251103_143025.png
    filename = f"search_{keyword}_{timestamp}.png"
    
    # 拼接完整路径
    path = os.path.join(save_dir, filename)
    
    # 保存截图
    driver.save_screenshot(path)
    
    # 打印绝对路径
    print(f"\n截图已保存：{os.path.abspath(path)}")
```

**文件命名规则：**
```
格式：search_{关键词}_{时间戳}.png
示例：search_市长_20251103_143025.png
```

---

#### 7. 主程序入口（第 63-65 行）

```python
if __name__ == "__main__":
    pytest.main(["-v", "-s", __file__])
```

**参数说明：**
- `-v`：verbose，显示详细信息
- `-s`：显示 print 输出
- `__file__`：当前文件路径

---

## 运行方式

### 方式 1：直接运行 Python 脚本
```bash
python sousuo_pytest_param.py
```

### 方式 2：使用 pytest 命令

#### 基本运行
```bash
pytest sousuo_pytest_param.py
```

#### 显示详细输出
```bash
pytest sousuo_pytest_param.py -v -s
```

#### 只运行包含特定关键词的测试
```bash
pytest sousuo_pytest_param.py -k "市长"
```

#### 生成 HTML 测试报告
```bash
# 需要先安装：pip install pytest-html
pytest sousuo_pytest_param.py --html=report.html
```

#### 并行运行测试（加速）
```bash
# 需要先安装：pip install pytest-xdist
pytest sousuo_pytest_param.py -n 4  # 使用 4 个进程
```

#### 失败时重试
```bash
# 需要先安装：pip install pytest-rerunfailures
pytest sousuo_pytest_param.py --reruns 2  # 失败时重试 2 次
```

---

## 常见问题

### 1. 浏览器驱动问题

**错误：** `selenium.common.exceptions.WebDriverException: Message: 'chromedriver' executable needs to be in PATH`

**解决方案：**
```bash
# 方法 1：安装 webdriver-manager（推荐）
pip install webdriver-manager

# 修改代码
from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))

# 方法 2：手动下载 chromedriver
# 1. 查看 Chrome 版本：chrome://version
# 2. 下载对应版本：https://chromedriver.chromium.org/
# 3. 将 chromedriver.exe 放到 PATH 环境变量中
```

---

### 2. 元素定位失败

**错误：** `NoSuchElementException: Message: no such element`

**解决方案：**
```python
# 添加显式等待
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# 等待元素出现
element = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.ID, "q"))
)
element.send_keys("市长")
```

---

### 3. 窗口切换失败

**错误：** `NoSuchWindowException: Message: no such window`

**解决方案：**
```python
# 确保等待新窗口打开
old_handles = driver.window_handles
# 触发打开新窗口的操作
button.click()
# 等待新窗口
WebDriverWait(driver, 10).until(EC.new_window_is_opened(old_handles))
# 切换到新窗口
driver.switch_to.window(driver.window_handles[-1])
```

---

### 4. 截图保存失败

**错误：** `FileNotFoundError: [Errno 2] No such file or directory`

**解决方案：**
```python
# 确保创建目录
import os
save_dir = "screenshots"
os.makedirs(save_dir, exist_ok=True)  # exist_ok=True 防止目录已存在时报错
```

---

### 5. pytest 找不到测试

**问题：** 运行 pytest 没有发现测试

**检查：**
1. 文件名是否符合规范：`test_*.py` 或 `*_test.py`
2. 类名是否以 `Test` 开头
3. 方法名是否以 `test_` 开头
4. 是否在正确的目录运行

---

## 进阶技巧

### 1. 使用 conftest.py 共享 Fixture

创建 `conftest.py`（与测试文件同目录）：
```python
import pytest
from selenium import webdriver

@pytest.fixture(scope="function")
def driver():
    driver = webdriver.Chrome()
    driver.maximize_window()
    yield driver
    driver.quit()
```

然后在测试文件中直接使用：
```python
def test_search(driver):  # 不需要在类中定义 fixture
    driver.get("https://www.xianyang.gov.cn/")
    # ...
```

---

### 2. 参数化读取外部数据

从 CSV 文件读取测试数据：
```python
import csv
import pytest

def load_test_data():
    with open('test_data.csv', 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)  # 跳过表头
        return list(reader)

@pytest.mark.parametrize("keyword,expected", load_test_data())
def test_search(driver, keyword, expected):
    # ...
```

`test_data.csv`：
```csv
keyword,expected
市长,市长
政府,政府
公告,公告
新闻,新闻
```

---

### 3. 添加测试标记

```python
@pytest.mark.smoke  # 冒烟测试
@pytest.mark.parametrize("keyword,expected", [("市长", "市长")])
def test_search_smoke(self, driver, keyword, expected):
    # ...

@pytest.mark.regression  # 回归测试
@pytest.mark.parametrize("keyword,expected", [
    ("政府", "政府"),
    ("公告", "公告"),
])
def test_search_regression(self, driver, keyword, expected):
    # ...
```

运行特定标记的测试：
```bash
pytest -m smoke  # 只运行 smoke 测试
pytest -m "not regression"  # 不运行 regression 测试
```

---

### 4. 失败时自动截图

```python
import pytest
from selenium import webdriver

@pytest.fixture(scope="function")
def driver(request):
    driver = webdriver.Chrome()
    yield driver
    
    # 如果测试失败，自动截图
    if request.node.rep_call.failed:
        screenshot_dir = "screenshots/failures"
        os.makedirs(screenshot_dir, exist_ok=True)
        screenshot_path = f"{screenshot_dir}/{request.node.name}.png"
        driver.save_screenshot(screenshot_path)
        print(f"\n失败截图：{screenshot_path}")
    
    driver.quit()

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
```

---

### 5. 生成 Allure 测试报告

```bash
# 安装
pip install allure-pytest

# 运行测试并生成报告数据
pytest sousuo_pytest_param.py --alluredir=allure-results

# 生成并打开报告
allure serve allure-results
```

在代码中添加描述：
```python
import allure

@allure.feature("搜索功能")
@allure.story("关键词搜索")
@pytest.mark.parametrize("keyword,expected", [("市长", "市长")])
def test_search(self, driver, keyword, expected):
    with allure.step("输入搜索关键词"):
        driver.find_element(By.ID, "q").send_keys(keyword)
    
    with allure.step("点击搜索按钮"):
        button.click()
    
    with allure.step("验证搜索结果"):
        assert expected in driver.page_source
```

---

## 依赖安装

```bash
# 基础依赖
pip install pytest selenium

# 自动管理浏览器驱动
pip install webdriver-manager

# 测试报告
pip install pytest-html

# 并行运行
pip install pytest-xdist

# 失败重试
pip install pytest-rerunfailures

# Allure 报告
pip install allure-pytest
```

创建 `requirements.txt`：
```txt
pytest==7.4.3
selenium==4.15.2
webdriver-manager==4.0.1
pytest-html==4.1.1
pytest-xdist==3.5.0
pytest-rerunfailures==12.0
allure-pytest==2.13.2
```

安装：
```bash
pip install -r requirements.txt
```

---

## 总结

### ✅ 本项目实现的功能

1. **参数化测试** - 一套代码测试多组数据
2. **自动化管理** - Fixture 自动处理浏览器生命周期
3. **智能等待** - 使用显式等待确保元素加载
4. **窗口切换** - 正确处理新窗口跳转
5. **结果验证** - 使用断言验证搜索结果
6. **截图保存** - 自动保存带时间戳的截图

### 🎯 关键知识点

- **Pytest Fixture**：资源管理和代码复用
- **参数化测试**：提高测试覆盖率
- **显式等待**：提高测试稳定性
- **窗口切换**：处理多窗口场景
- **断言验证**：确保测试可靠性

### 📚 学习资源

- [Selenium 官方文档](https://www.selenium.dev/documentation/)
- [Pytest 官方文档](https://docs.pytest.org/)
- [Selenium Python 文档](https://selenium-python.readthedocs.io/)

---

**创建时间：** 2025-11-03  
**作者：** AI Assistant  
**版本：** 1.0

