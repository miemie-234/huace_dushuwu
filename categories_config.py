"""
分类配置文件
用于配置 ML_ZC_FWDZ 参数的不同取值

使用说明：
1. 每个分类是一个字典，包含 name（显示名称）和 value（实际值）
2. value 为 None 表示"全部分类"（不传递 ML_ZC_FWDZ 参数）
3. 可以随意添加、删除、修改分类
4. 保存后直接运行 data_link.py 即可
"""

# ========== 分类配置 ==========
CATEGORIES = [
    {
        "name": "全部",
        "value": None,  # None 表示不传递 ML_ZC_FWDZ，获取所有分类
        "description": "所有文件类型"
    },
    {
        "name": "政府令",
        "value": "政府令",
        "description": "政府令"
    },
    {
        "name": "桂政办发",
        "value": "桂政办发",
        "description": "广西壮族自治区人民政府办公厅文件"
    },
    {
        "name": "桂政函",
        "value": "桂政函",
        "description": "广西壮族自治区人民政府函件"
    },
    {
        "name": "桂政办函",
        "value": "桂政办函",
        "description": "广西壮族自治区人民政府办公厅函件"
    },
    {
        "name": "桂政电",
        "value": "桂政电",
        "description": "桂政电"
    },
    {
        "name": "桂政办电",
        "value": "桂政办电",
        "description": "桂政办电"
    },
    {
        "name": "桂政复字",
        "value": "桂政复字",
        "description": "桂政复字"
    },
    {
        "name": "桂政发",
        "value": "桂政发",
        "description": "桂政发"
    },
    {
        "name": "其他",
        "value": "其他",
        "description": "其他"
    },
    # 可以继续添加更多分类
    # {
    #     "name": "示例分类",
    #     "value": "示例值",
    #     "description": "这是一个示例"
    # },
]


# ========== 高级配置 ==========
# 可以根据不同需求定义多组配置

# 配置组 1：常用分类（默认）
COMMON_CATEGORIES = [
    {"name": "全部", "value": None},
    {"name": "桂政发", "value": "桂政发"},
    {"name": "桂政办发", "value": "桂政办发"},
]

# 配置组 2：完整分类
FULL_CATEGORIES = [
    {"name": "全部", "value": None},
    {"name": "桂政发", "value": "桂政发"},
    {"name": "桂政办发", "value": "桂政办发"},
    {"name": "桂政函", "value": "桂政函"},
    {"name": "桂政办函", "value": "桂政办函"},
    {"name": "桂政规", "value": "桂政规"},
    {"name": "桂政办规", "value": "桂政办规"},
]

# 配置组 3：只抓取特定分类（快速测试）
TEST_CATEGORIES = [
    {"name": "桂政发", "value": "桂政发"},
    {"name": "桂政办发", "value": "桂政办发"},
]


# ========== 使用说明 ==========
"""
在 data_link.py 中使用：

方法 1：使用默认配置（CATEGORIES）
    from categories_config import CATEGORIES

方法 2：使用特定配置组
    from categories_config import COMMON_CATEGORIES as CATEGORIES
    from categories_config import FULL_CATEGORIES as CATEGORIES
    from categories_config import TEST_CATEGORIES as CATEGORIES

方法 3：动态选择
    from categories_config import COMMON_CATEGORIES, FULL_CATEGORIES
    
    # 根据需求选择
    use_full = True  # 或 False
    categories = FULL_CATEGORIES if use_full else COMMON_CATEGORIES
"""


# ========== 辅助函数 ==========
def print_categories():
    """打印所有配置的分类"""
    print("=" * 80)
    print("配置的分类列表")
    print("=" * 80)
    for i, cat in enumerate(CATEGORIES, 1):
        print(f"{i}. 【{cat['name']}】")
        print(f"   值: {cat['value'] if cat['value'] else '(空)'}")
        if 'description' in cat:
            print(f"   说明: {cat['description']}")
        print()
    print(f"总计：{len(CATEGORIES)} 个分类")
    print("=" * 80)


def get_category_by_name(name):
    """根据名称获取分类配置"""
    for cat in CATEGORIES:
        if cat['name'] == name:
            return cat
    return None


def get_category_by_value(value):
    """根据值获取分类配置"""
    for cat in CATEGORIES:
        if cat['value'] == value:
            return cat
    return None


if __name__ == "__main__":
    # 直接运行此文件可以查看配置
    print_categories()
    
    print("\n可用的配置组：")
    print(f"  - CATEGORIES (默认): {len(CATEGORIES)} 个")
    print(f"  - COMMON_CATEGORIES (常用): {len(COMMON_CATEGORIES)} 个")
    print(f"  - FULL_CATEGORIES (完整): {len(FULL_CATEGORIES)} 个")
    print(f"  - TEST_CATEGORIES (测试): {len(TEST_CATEGORIES)} 个")
