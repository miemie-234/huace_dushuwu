@echo off
chcp 65001 >nul
REM 数据采集工具 - 快速开始脚本

echo.
echo ========================================
echo   数据采集工具 - 快速开始
echo ========================================
echo.

:menu
echo 请选择操作：
echo.
echo   1. 查看当前配置的分类
echo   2. 运行数据采集（使用默认配置）
echo   3. 运行数据采集（仅常用分类）
echo   4. 运行数据采集（测试模式 - 前2个分类）
echo   5. 查看使用说明
echo   6. 退出
echo.
set /p choice=请输入选项（1-6）: 

if "%choice%"=="1" goto show_config
if "%choice%"=="2" goto run_default
if "%choice%"=="3" goto run_common
if "%choice%"=="4" goto run_test
if "%choice%"=="5" goto show_help
if "%choice%"=="6" goto end

echo 无效选项，请重新选择
goto menu

:show_config
echo.
echo ========================================
echo   当前配置的分类
echo ========================================
python categories_config.py
echo.
pause
goto menu

:run_default
echo.
echo ========================================
echo   运行数据采集（默认配置）
echo ========================================
echo.
python data_link.py
echo.
echo ========================================
echo   采集完成！
echo ========================================
echo.
echo 结果文件：
echo   - results.json  （JSON 格式）
echo   - results.csv   （Excel 可打开）
echo   - results.txt   （纯文本）
echo.
pause
goto menu

:run_common
echo.
echo ========================================
echo   运行数据采集（常用分类）
echo ========================================
echo.
echo 提示：请先修改 data_link.py 中的导入语句：
echo   from categories_config import COMMON_CATEGORIES as categories
echo.
pause
python data_link.py
echo.
pause
goto menu

:run_test
echo.
echo ========================================
echo   运行数据采集（测试模式）
echo ========================================
echo.
echo 提示：请先修改 data_link.py 中的导入语句：
echo   from categories_config import TEST_CATEGORIES as categories
echo.
pause
python data_link.py
echo.
pause
goto menu

:show_help
echo.
echo ========================================
echo   使用说明
echo ========================================
echo.
echo 1. 配置分类：
echo    编辑 categories_config.py 文件
echo.
echo 2. 运行采集：
echo    python data_link.py
echo.
echo 3. 查看结果：
echo    - results.json  （JSON 格式）
echo    - results.csv   （Excel 可打开）
echo    - results.txt   （纯文本）
echo.
echo 4. 详细说明：
echo    查看 分类配置使用说明.md
echo.
pause
goto menu

:end
echo.
echo 再见！
exit

