# Selenium 参数化搜索测试工具

## 📖 简介

这是一个功能强大、高度可配置的 Web 搜索自动化测试工具，基于 Selenium 开发。支持参数化测试、批量关键词搜索、自动截图等功能。

## ✨ 功能特性

- ✅ **参数化配置** - 通过命令行参数灵活配置
- ✅ **批量测试** - 支持从命令行、TXT、CSV 文件加载关键词
- ✅ **智能元素定位** - 自动识别 ID/CSS/XPath 选择器
- ✅ **自动截图** - 带时间戳和关键词的截图保存
- ✅ **无头模式** - 支持后台运行（无界面）
- ✅ **详细日志** - 完整的执行日志记录
- ✅ **错误恢复** - 自动重试和错误处理
- ✅ **统计报告** - 测试结束后显示成功/失败统计

## 📦 依赖安装

```bash
# 基础依赖
pip install selenium

# 可选：自动管理浏览器驱动（推荐）
pip install webdriver-manager
```

或使用 requirements.txt：
```bash
pip install -r requirements.txt
```

## 🚀 快速开始

### 1. 基本使用（默认配置）

```bash
python sousuo_selenium_param.py
```

默认会搜索关键词：市长、政府、公告、新闻

### 2. 指定关键词

```bash
# 单个关键词
python sousuo_selenium_param.py -k "市长"

# 多个关键词
python sousuo_selenium_param.py -k "市长" -k "政府" -k "公告"
```

### 3. 从文件加载关键词

```bash
# 从 TXT 文件加载
python sousuo_selenium_param.py --keywords-file keywords.txt

# 从 CSV 文件加载
python sousuo_selenium_param.py --keywords-file keywords.csv
```

### 4. 无头模式运行

```bash
python sousuo_selenium_param.py --headless -k "市长" -k "政府"
```

## 📝 文件格式说明

### TXT 格式（keywords.txt）

```txt
# 这是注释行
市长
政府
公告
新闻
```

- 每行一个关键词
- `#` 开头的行为注释
- 空行会被忽略

### CSV 格式（keywords.csv）

```csv
keyword,category,priority
市长,人物,高
政府,机构,高
公告,文档,中
```

- 第一行为表头
- 支持 `keyword` 列名，或使用第一列作为关键词
- 可以包含其他列（category、priority 等），会被忽略

## ⚙️ 命令行参数

### 基础配置

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--url` | 首页 URL | https://www.xianyang.gov.cn/ |
| `--q-selector` | 搜索输入框选择器 | q |
| `--button-selector` | 搜索按钮选择器 | .xy-search button |
| `--url-contains` | 结果页 URL 应包含的字符串 | qt= |
| `--same-window` | 结果在同窗口打开 | False |

### 关键词配置

| 参数 | 说明 | 示例 |
|------|------|------|
| `-k`, `--keyword` | 指定关键词（可多次使用） | `-k "市长" -k "政府"` |
| `--keywords-file` | 从文件加载关键词 | `--keywords-file keywords.txt` |

### 运行配置

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--outdir` | 截图输出目录 | screenshots |
| `--prefix` | 截图文件名前缀 | search_result |
| `--timeout` | 显式等待超时（秒） | 10 |
| `--post-wait` | 结果页额外等待（秒） | 2.0 |
| `--delay` | 两次搜索间隔（秒） | 1.0 |
| `--page-load-timeout` | 页面加载超时（秒） | 30 |
| `--headless` | 无头模式运行 | False |
| `--no-wdm` | 禁用 webdriver-manager | False |

## 📚 使用示例

### 示例 1：基本搜索

```bash
python sousuo_selenium_param.py -k "市长信箱"
```

### 示例 2：批量搜索并保存到自定义目录

```bash
python sousuo_selenium_param.py \
  --keywords-file keywords.txt \
  --outdir my_screenshots \
  --prefix test_
```

### 示例 3：无头模式运行（适合服务器）

```bash
python sousuo_selenium_param.py \
  --headless \
  --keywords-file keywords.csv \
  --timeout 15 \
  --post-wait 3
```

### 示例 4：测试其他网站

```bash
python sousuo_selenium_param.py \
  --url "https://www.example.com" \
  --q-selector "#search-input" \
  --button-selector "button.search-btn" \
  --url-contains "search" \
  -k "关键词1" -k "关键词2"
```

### 示例 5：同窗口打开结果（不弹出新窗口）

```bash
python sousuo_selenium_param.py \
  --same-window \
  -k "公告" -k "新闻"
```

## 🔍 元素选择器说明

工具支持智能识别三种选择器类型：

### 1. ID 选择器
```bash
--q-selector "q"                    # 自动识别为 By.ID
--q-selector "search-input"         # 自动识别为 By.ID
```

### 2. CSS 选择器
```bash
--button-selector ".search-button"  # CSS class
--button-selector "#submit-btn"     # CSS ID
--button-selector "div.search > button"  # CSS 组合
```

### 3. XPath 选择器
```bash
--q-selector "//input[@id='q']"     # 以 // 开头
--button-selector "//button[@class='search']"
```

## 📸 截图命名规则

格式：`{prefix}_{关键词}_{时间戳}.png`

示例：
```
screenshots/
├── search_result_市长_20251103_143025.png
├── search_result_政府_20251103_143030.png
└── search_result_公告_20251103_143035.png
```

## 📊 输出日志示例

```
==================================================
参数配置
==================================================
  url: https://www.xianyang.gov.cn/
  q_selector: q
  button_selector: .xy-search button
  ...
==================================================
共 3 个关键词：['市长', '政府', '公告']
==================================================

==================================================
[1/3] 测试关键词：'市长'
==================================================
▶ 开始搜索关键词：'市长'
已访问首页：https://www.xianyang.gov.cn/
已输入关键词：市长
已点击搜索按钮
等待新窗口打开...
已切换到新窗口
等待 URL 包含：qt=
当前 URL：https://...
等待页面加载完全（2.0秒）...
✅ 截图已保存：C:\...\screenshots\search_result_市长_20251103_143025.png
✅ 关键词 '市长' 搜索完成

==================================================
测试总结
==================================================
总计：3 个关键词
✅ 成功：3 个
❌ 失败：0 个
==================================================
```

## 🐛 常见问题

### 1. 浏览器驱动问题

**问题：** `selenium.common.exceptions.WebDriverException: Message: 'chromedriver' executable needs to be in PATH`

**解决方案：**
```bash
# 方法 1：安装 webdriver-manager（推荐）
pip install webdriver-manager

# 方法 2：手动下载 chromedriver
# 1. 查看 Chrome 版本：chrome://version
# 2. 下载对应版本：https://chromedriver.chromium.org/
# 3. 将 chromedriver.exe 添加到系统 PATH
```

### 2. 元素定位失败

**问题：** `NoSuchElementException: Message: no such element`

**解决方案：**
```bash
# 1. 检查选择器是否正确
# 2. 增加等待时间
python sousuo_selenium_param.py --timeout 15 --post-wait 3

# 3. 使用不同的选择器类型
--q-selector "//input[@id='q']"  # 尝试 XPath
```

### 3. 页面加载超时

**问题：** `TimeoutException`

**解决方案：**
```bash
# 增加超时时间
python sousuo_selenium_param.py --page-load-timeout 60 --timeout 20
```

### 4. 无头模式截图为空

**问题：** 无头模式下截图全黑或全白

**解决方案：**
```bash
# 增加等待时间
python sousuo_selenium_param.py --headless --post-wait 5
```

## 🔧 高级配置

### 1. 自定义 Chrome 选项

修改 `setup_driver()` 函数中的 `chrome_opts`：

```python
chrome_opts.add_argument("--user-agent=Mozilla/5.0...")
chrome_opts.add_argument("--proxy-server=http://...")
```

### 2. 添加失败重试

在 `run_once()` 函数外添加装饰器：

```python
from tenacity import retry, stop_after_attempt, wait_fixed

@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
def run_once(driver, args, keyword: str):
    # 原有代码
```

### 3. 保存 HTML 源码

在 `save_screenshot()` 后添加：

```python
# 保存 HTML
html_path = path.replace('.png', '.html')
with open(html_path, 'w', encoding='utf-8') as f:
    f.write(driver.page_source)
```

## 📖 代码结构

```
sousuo_selenium_param.py
├── 工具函数
│   ├── ts()                    # 生成时间戳
│   ├── safe_mkdir()            # 创建目录
│   ├── sanitize()              # 清理文件名
│   ├── find_one()              # 智能元素定位
│   └── save_screenshot()       # 保存截图
├── 核心流程
│   └── run_once()              # 执行一次搜索
├── 初始化/销毁
│   ├── setup_driver()          # 初始化浏览器
│   └── teardown_driver()       # 关闭浏览器
├── 参数处理
│   ├── parse_args()            # 解析命令行参数
│   └── load_keywords()         # 加载关键词
└── 主函数
    └── main()                  # 主流程控制
```

## 📄 许可证

本工具仅供学习和测试使用，请确保在获得授权的情况下使用。

## 👨‍💻 作者

AI Assistant

## 📅 更新日期

2025-11-03

---

**注意事项：**
1. 请确保已安装 Chrome 浏览器
2. 测试前请确认已获得目标网站的测试授权
3. 建议使用虚拟环境运行此工具
4. 大批量测试时建议添加适当的延迟（`--delay`）

