@echo off
REM 推送代码到GitHub仓库的批处理脚本
REM 仓库地址: https://github.com/wanp8895-oss/ISPT.git

echo 开始推送代码到GitHub仓库...
echo 仓库地址: https://github.com/wanp8895-oss/ISPT.git
echo.

REM 初始化git仓库
echo 正在初始化git仓库...
git init
if %errorlevel% neq 0 (
    echo 初始化git仓库失败！
    pause
    exit /b 1
)

REM 添加所有文件到暂存区
echo 正在添加所有文件到暂存区...
git add .
if %errorlevel% neq 0 (
    echo 添加文件到暂存区失败！
    pause
    exit /b 1
)

REM 提交更改
echo 正在提交更改...
git commit -m "Initial commit: ISPT project setup"
if %errorlevel% neq 0 (
    echo 提交更改失败！
    pause
    exit /b 1
)

REM 设置主分支为main
echo 正在设置主分支为main...
git branch -M main
if %errorlevel% neq 0 (
    echo 设置主分支失败！
    pause
    exit /b 1
)

REM 添加远程仓库
echo 正在添加远程仓库...
git remote add origin https://github.com/wanp8895-oss/ISPT.git
if %errorlevel% neq 0 (
    echo 添加远程仓库失败！可能是已经存在远程仓库
)

REM 推送到远程仓库
echo 正在推送到远程仓库...
git push -u origin main
if %errorlevel% neq 0 (
    echo 推送到远程仓库失败！
    pause
    exit /b 1
)

echo.
echo ================================================
echo 所有操作完成！代码已成功推送到GitHub仓库
echo 仓库地址: https://github.com/wanp8895-oss/ISPT.git
echo ================================================
pause
