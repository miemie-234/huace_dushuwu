@echo off
REM Selenium 参数化搜索测试 - 运行示例脚本（Windows）
REM 确保已安装依赖：pip install selenium webdriver-manager

echo ========================================
echo Selenium 参数化搜索测试工具
echo ========================================
echo.

REM 示例 1：使用默认配置
echo [示例 1] 使用默认配置运行
echo python sousuo_selenium_param.py
echo.
pause

REM 示例 2：指定关键词
echo.
echo [示例 2] 指定多个关键词
echo python sousuo_selenium_param.py -k "市长" -k "政府" -k "公告"
echo.
pause

REM 示例 3：从 TXT 文件加载
echo.
echo [示例 3] 从 TXT 文件加载关键词
python sousuo_selenium_param.py --keywords-file keywords.txt
pause

REM 示例 4：从 CSV 文件加载（无头模式）
echo.
echo [示例 4] 从 CSV 文件加载（无头模式）
echo python sousuo_selenium_param.py --headless --keywords-file keywords.csv
echo.
pause

REM 示例 5：自定义配置
echo.
echo [示例 5] 自定义配置
echo python sousuo_selenium_param.py --outdir my_screenshots --prefix test_ --timeout 15 -k "市长"
echo.
pause

echo.
echo 测试完成！
pause

