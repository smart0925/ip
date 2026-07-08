@echo off
chcp 65001 >nul
echo ============================================
echo    IP截图工具 - 一键打包脚本
echo ============================================
echo.

echo [1/3] 检查依赖...
pip install Pillow requests pyinstaller >nul 2>&1

echo [2/3] 开始打包（可能需要1-2分钟）...
pyinstaller --noconfirm --onefile --windowed --name "IP截图工具" main.py

if exist "dist\IP截图工具.exe" (
    echo.
    echo [3/3] 打包成功！
    echo.
    echo     输出文件: dist\IP截图工具.exe
    echo     双击即可运行，可拷贝到任意 Windows 电脑使用。
    echo.
    start explorer "dist"
) else (
    echo.
    echo [错误] 打包失败，请检查上方日志。
)
pause
