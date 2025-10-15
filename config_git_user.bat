@echo off
REM 配置Git用户信息的批处理脚本

echo Git用户信息配置
echo ================================================

REM 显示当前配置
echo 当前Git配置信息:
echo ------------------------------
git config --global user.name 2>nul
if %errorlevel% neq 0 (
    echo 用户名: 未设置
) else (
    echo 用户名: 
    git config --global user.name
)

git config --global user.email 2>nul
if %errorlevel% neq 0 (
    echo 邮箱: 未设置
) else (
    echo 邮箱: 
    git config --global user.email
)
echo ------------------------------
echo.

REM 获取用户输入
echo 请输入Git配置信息:
set /p username="用户名 (GitHub用户名): "
set /p email="邮箱地址 (GitHub邮箱): "

REM 检查输入是否为空
if "%username%"=="" (
    echo 错误: 用户名不能为空！
    pause
    exit /b 1
)

if "%email%"=="" (
    echo 错误: 邮箱不能为空！
    pause
    exit /b 1
)

echo.
echo 将配置以下信息:
echo 用户名: %username%
echo 邮箱: %email%
echo.

set /p confirm="确认配置吗？(y/n): "
if /i not "%confirm%"=="y" (
    echo 配置已取消
    pause
    exit /b 0
)

echo.
echo 开始配置Git用户信息...
echo ------------------------------

REM 配置用户名
echo 正在配置用户名...
git config --global user.name "%username%"
if %errorlevel% neq 0 (
    echo 配置用户名失败！
    pause
    exit /b 1
)

REM 配置邮箱
echo 正在配置邮箱...
git config --global user.email "%email%"
if %errorlevel% neq 0 (
    echo 配置邮箱失败！
    pause
    exit /b 1
)

echo.
echo ================================================
echo Git用户信息配置完成！
echo.
echo 配置后的信息:
echo ------------------------------
echo 用户名: 
git config --global user.name
echo 邮箱: 
git config --global user.email
echo ------------------------------
echo.
echo 现在可以开始推送代码到GitHub了！
echo 运行 git_commands.bat 来推送代码
echo ================================================
pause
