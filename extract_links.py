"""
从 results.csv 中提取所有链接
每行一个链接保存到 links.txt
"""

import csv

def extract_links_from_csv(input_file="results.csv", output_file="links.txt", dedupe=True):
    """
    从 CSV 文件中提取链接
    
    Args:
        input_file: 输入的 CSV 文件路径
        output_file: 输出的链接文件路径
        dedupe: 是否去重（保持顺序）
    """
    all_links = []
    empty_count = 0
    
    print(f"正在读取 {input_file}...")
    
    try:
        with open(input_file, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            
            # 检查是否有 '链接' 列
            if '链接' not in reader.fieldnames:
                print(f"[ERROR] 错误：CSV 文件中没有找到 '链接' 列")
                print(f"   可用的列：{reader.fieldnames}")
                return
            
            for row in reader:
                link = row.get('链接', '').strip()
                if link:
                    all_links.append(link)
                else:
                    empty_count += 1
        
        print(f"[OK] 读取完成：")
        print(f"   - 总链接数：{len(all_links)} 条")
        print(f"   - 空链接数：{empty_count} 条")
        
        # 去重（可选）
        if dedupe:
            seen = set()
            unique_links = []
            for link in all_links:
                if link not in seen:
                    seen.add(link)
                    unique_links.append(link)
            
            duplicate_count = len(all_links) - len(unique_links)
            print(f"   - 重复链接：{duplicate_count} 条")
            print(f"   - 去重后：{len(unique_links)} 条")
            
            links_to_save = unique_links
        else:
            links_to_save = all_links
        
        # 保存到文件
        with open(output_file, "w", encoding="utf-8") as f:
            for link in links_to_save:
                f.write(link + "\n")
        
        print(f"\n[OK] 链接已保存到 {output_file}")
        print(f"   共 {len(links_to_save)} 条链接")
        
    except FileNotFoundError:
        print(f"[ERROR] 错误：找不到文件 {input_file}")
    except Exception as e:
        print(f"[ERROR] 错误：{e}")


def extract_links_by_category(input_file="results.csv", output_file="links_by_category.txt"):
    """
    从 CSV 中提取链接并按分类分组保存
    """
    from collections import defaultdict
    
    category_links = defaultdict(list)
    
    print(f"正在读取 {input_file}（按分类）...")
    
    try:
        with open(input_file, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            
            if '分类' not in reader.fieldnames or '链接' not in reader.fieldnames:
                print(f"[ERROR] 错误：CSV 文件中没有找到 '分类' 或 '链接' 列")
                return
            
            for row in reader:
                category = row.get('分类', '未分类').strip()
                link = row.get('链接', '').strip()
                if link:
                    category_links[category].append(link)
        
        # 保存到文件
        with open(output_file, "w", encoding="utf-8") as f:
            for category, links in category_links.items():
                f.write(f"# {category}（共 {len(links)} 条）\n")
                f.write("=" * 80 + "\n\n")
                for link in links:
                    f.write(link + "\n")
                f.write("\n\n")
        
        print(f"\n[OK] 链接已保存到 {output_file}")
        for category, links in category_links.items():
            print(f"   - {category}: {len(links)} 条")
        
    except FileNotFoundError:
        print(f"[ERROR] 错误：找不到文件 {input_file}")
    except Exception as e:
        print(f"[ERROR] 错误：{e}")


def main():
    print("=" * 80)
    print("从 CSV 中提取链接")
    print("=" * 80)
    print()
    
    # 1. 提取所有链接（去重）
    extract_links_from_csv(
        input_file="results.csv",
        output_file="links.txt",
        dedupe=True  # 去重
    )
    
    print()
    print("-" * 80)
    print()
    
    # 2. 按分类提取链接
    extract_links_by_category(
        input_file="results.csv",
        output_file="links_by_category.txt"
    )
    
    print()
    print("=" * 80)
    print("完成！")
    print("=" * 80)
    print()
    print("生成的文件：")
    print("  - links.txt               所有链接（已去重）")
    print("  - links_by_category.txt   按分类分组的链接")


if __name__ == "__main__":
    main()

