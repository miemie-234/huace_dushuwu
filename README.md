# 数据采集工具

基于 Python + Requests 的政府网站数据采集工具，支持多分类循环抓取、死链检测、多格式输出。

## 📚 目录

- [功能特性](#功能特性)
- [快速开始](#快速开始)
- [文件说明](#文件说明)
- [配置分类](#配置分类)
- [使用示例](#使用示例)
- [输出文件](#输出文件)

---

## ✨ 功能特性

- ✅ **多分类支持** - 循环抓取不同 `ML_ZC_FWDZ` 值的数据
- ✅ **自动重试** - 连接超时自动重试 3 次
- ✅ **死链检测** - 可选的链接有效性检测
- ✅ **多格式输出** - JSON、CSV、TXT 三种格式
- ✅ **智能翻页** - 自动检测重复数据，避免无限循环
- ✅ **配置灵活** - 独立配置文件，易于维护
- ✅ **进度显示** - 实时显示抓取进度和统计

---

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install requests urllib3
```

### 2. 配置分类

编辑 `categories_config.py`，添加或修改分类：

```python
CATEGORIES = [
    {"name": "全部", "value": None},
    {"name": "桂政发", "value": "桂政发"},
    {"name": "桂政办发", "value": "桂政办发"},
    # 添加更多分类...
]
```

### 3. 运行程序

```bash
# 方式 1：命令行运行
python data_link.py

# 方式 2：使用快捷脚本（Windows）
快速开始.bat
```

### 4. 查看结果

- `results.json` - JSON 格式
- `results.csv` - CSV 格式（Excel 可打开）
- `results.txt` - 纯文本格式

---

## 📁 文件说明

### 核心文件

| 文件 | 说明 |
|------|------|
| `data_link.py` | 主程序 |
| `categories_config.py` | 分类配置文件 |

### 文档文件

| 文件 | 说明 |
|------|------|
| `README.md` | 本文件 |
| `分类配置使用说明.md` | 详细使用说明 |
| `分类配置示例.csv` | Excel 可打开的配置示例 |

### 辅助文件

| 文件 | 说明 |
|------|------|
| `快速开始.bat` | Windows 快捷脚本 |

### 输出文件

| 文件 | 说明 |
|------|------|
| `results.json` | JSON 格式结果 |
| `results.csv` | CSV 格式结果 |
| `results.txt` | 纯文本格式结果 |
| `dead_links.txt` | 死链检测结果（可选） |

---

## ⚙️ 配置分类

### 基本配置

编辑 `categories_config.py`：

```python
CATEGORIES = [
    {
        "name": "分类名称",        # 显示名称
        "value": "ML_ZC_FWDZ值",  # 实际值（None 表示全部）
        "description": "说明"      # 可选
    },
]
```

### 示例配置

```python
CATEGORIES = [
    {"name": "全部", "value": None, "description": "所有文件类型"},
    {"name": "桂政发", "value": "桂政发", "description": "政府文件"},
    {"name": "桂政办发", "value": "桂政办发", "description": "办公厅文件"},
]
```

### 预定义配置组

`categories_config.py` 提供了多个配置组：

| 配置组 | 说明 | 分类数量 |
|--------|------|---------|
| `CATEGORIES` | 默认配置（完整） | 7 个 |
| `COMMON_CATEGORIES` | 常用分类 | 3 个 |
| `FULL_CATEGORIES` | 完整分类 | 7 个 |
| `TEST_CATEGORIES` | 测试配置 | 2 个 |

**使用方式：**

在 `data_link.py` 中修改导入：

```python
# 使用测试配置
from categories_config import TEST_CATEGORIES as categories

# 使用常用配置
from categories_config import COMMON_CATEGORIES as categories
```

---

## 💡 使用示例

### 示例 1：查看配置

```bash
python categories_config.py
```

输出：
```
================================================================================
配置的分类列表
================================================================================
1. 【全部】
   值: (空)
   说明: 所有文件类型

2. 【桂政发】
   值: 桂政发
   说明: 广西壮族自治区人民政府文件
...
```

### 示例 2：基本运行

```bash
python data_link.py
```

输出：
```
================================================================================
共配置 7 个分类，准备开始抓取
================================================================================

================================================================================
[1/7] 开始抓取分类：【全部】
  ML_ZC_FWDZ = (空，表示全部)
================================================================================
共 650 条记录，约 65 页

=== 第 1 页 ===
广西壮族自治区人民政府关于... http://...
...

✅ 分类【全部】抓取完成，共 650 条记录

⏳ 等待 2 秒后继续下一个分类...
...
```

### 示例 3：自定义配置

创建自己的配置：

```python
# 在 categories_config.py 中添加
MY_CATEGORIES = [
    {"name": "桂政发", "value": "桂政发"},
    {"name": "桂政办发", "value": "桂政办发"},
]
```

在 `data_link.py` 中使用：

```python
from categories_config import MY_CATEGORIES as categories
```

---

## 📊 输出文件

### 1. results.json

JSON 格式，按分类组织：

```json
{
  "全部": [
    {
      "title": "文件标题",
      "url": "http://...",
      "id": "123456"
    }
  ],
  "桂政发": [...]
}
```

**用途：** 程序处理、数据分析

### 2. results.csv

CSV 格式，Excel 可直接打开：

| 分类 | 标题 | 链接 | ID |
|------|------|------|-----|
| 全部 | xxx | http://... | 123 |

**用途：** Excel 查看、数据分析

### 3. results.txt

纯文本格式：

```
================================================================================
分类：全部（共 650 条）
================================================================================

[1] 文件标题1
    http://...

[2] 文件标题2
    http://...
```

**用途：** 直接阅读、打印

---

## 🔧 高级功能

### 1. 死链检测

程序会在抓取完成后询问：

```
是否检查死链？(y/N): y
```

输入 `y` 后会逐个检查链接有效性，结果保存在 `dead_links.txt`。

### 2. 调整参数

在 `data_link.py` 中可以调整：

```python
# 超时时间
timeout=10  # 改为 30 或 60

# 重试次数
for attempt in range(3):  # 改为 5

# 请求延迟
time.sleep(0.3)  # 改为 0.5 或 1

# 分类间延迟
time.sleep(2)  # 改为 3 或 5
```

### 3. 更新 Cookie

如果 Cookie 过期，编辑 `data_link.py`：

```python
COOKIES = {
    "CPS_SESSION": "新的值",
    "JSESSIONID": "新的值",
}
```

**获取方式：**
1. 打开浏览器开发者工具（F12）
2. 访问目标网站
3. 查看 Network 标签中的请求
4. 复制 Cookie 值

---

## 🐛 常见问题

### 1. 连接超时

**问题：**
```
第 X 页连接超时，第 1 次重试...
```

**解决：**
- 增加超时时间（`timeout=30`）
- 增加重试次数
- 检查网络连接
- 使用代理或 VPN

### 2. Cookie 过期

**症状：**
- 返回 401/403 错误
- 无法获取数据

**解决：**
- 从浏览器获取新的 Cookie
- 更新 `COOKIES` 配置

### 3. SSL 警告

**警告：**
```
InsecureRequestWarning: Unverified HTTPS request...
```

**解决：**
代码已自动禁用此警告：
```python
urllib3.disable_warnings(InsecureRequestWarning)
```

### 4. 配置文件未找到

**警告：**
```
⚠️ 未找到 categories_config.py，使用默认配置
```

**解决：**
- 确保 `categories_config.py` 在同一目录
- 检查文件名拼写

---

## 📝 开发说明

### 代码结构

```python
data_link.py
├── fetch_list()          # 抓取单个分类的数据
├── check_dead_links()    # 检查死链
├── save_results()        # 保存结果到文件
└── main()                # 主函数：循环抓取所有分类
```

### 主要流程

```
1. 加载分类配置
2. 循环每个分类：
   ├─ 发送 POST 请求
   ├─ 解析 JSON 响应
   ├─ 翻页获取所有数据
   └─ 检测重复数据防止无限循环
3. 汇总统计信息
4. （可选）检查死链
5. 保存结果到文件
```

### 扩展开发

**添加新功能：**

```python
def save_to_excel(all_results):
    """导出为 Excel 格式"""
    import pandas as pd
    
    data = []
    for name, docs in all_results.items():
        for doc in docs:
            data.append({
                '分类': name,
                '标题': doc.get('title'),
                '链接': doc.get('url'),
                'ID': doc.get('id')
            })
    
    df = pd.DataFrame(data)
    df.to_excel('results.xlsx', index=False)
    print("✅ 结果已保存到 results.xlsx")
```

---

## 📄 许可证

本项目仅供学习和研究使用，请确保在获得授权的情况下使用。

---

## 👨‍💻 作者

AI Assistant

---

## 📅 更新日志

### v1.0 (2025-11-03)

- ✅ 初始版本
- ✅ 支持多分类循环抓取
- ✅ 自动重试机制
- ✅ 死链检测
- ✅ 多格式输出
- ✅ 完善的文档

---

## 🔗 相关文档

- [分类配置使用说明](分类配置使用说明.md) - 详细配置说明
- [分类配置示例.csv](分类配置示例.csv) - Excel 格式示例

---

**提示：** 如需更详细的使用说明，请查看 `分类配置使用说明.md` 文件。

