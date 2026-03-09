# GitHub 上传脚本 (PowerShell 版本)
# 使用方法：.\upload-to-github.ps1

$ErrorActionPreference = "Stop"

Write-Host "🦊 Linux TUI - GitHub 上传助手" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Green
Write-Host ""

# ============== 配置区（请修改以下变量）==============
$GITHUB_USERNAME = "innosilion"         # GitHub 用户名
$GITHUB_TOKEN = "YOUR_GITHUB_TOKEN_HERE"
$REPO_NAME = "linux-tui-app"            # 仓库名
$REPO_DESCRIPTION = "基于 Textual 的 Linux 命令行 UI 管理系统"
$IS_PRIVATE = $true                     # $true = 私有仓库，$false = 公开仓库
# ==================================================

$SCRIPT_DIR = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $SCRIPT_DIR

Write-Host "📁 当前目录：$SCRIPT_DIR" -ForegroundColor Cyan
Write-Host ""

# 检查 Git
try {
    $null = Get-Command git -ErrorAction Stop
} catch {
    Write-Host "❌ 错误：未找到 Git" -ForegroundColor Red
    Write-Host "请安装 Git: https://git-scm.com/download/win" -ForegroundColor Yellow
    exit 1
}

# 检查配置
if ($GITHUB_USERNAME -eq "YOUR_USERNAME") {
    Write-Host "❌ 错误：请编辑脚本，设置 GITHUB_USERNAME" -ForegroundColor Red
    exit 1
}

if ($GITHUB_TOKEN -eq "YOUR_TOKEN") {
    Write-Host "❌ 错误：请编辑脚本，设置 GITHUB_TOKEN" -ForegroundColor Red
    Write-Host "   获取 Token: https://github.com/settings/tokens" -ForegroundColor Yellow
    exit 1
}

# 检查是否已有远程仓库
$existingRemote = git remote -v 2>$null | Select-String "origin"
if ($existingRemote) {
    Write-Host "⚠️  已存在远程仓库配置：" -ForegroundColor Yellow
    git remote -v
    Write-Host ""
    $confirm = Read-Host "是否删除现有配置并重新设置？(y/N)"
    if ($confirm -eq "y" -or $confirm -eq "Y") {
        git remote remove origin
        Write-Host "✅ 已删除远程配置" -ForegroundColor Green
    } else {
        Write-Host "⏭️  跳过远程仓库设置" -ForegroundColor Yellow
    }
}

# 创建 GitHub 仓库（使用 API）
Write-Host ""
Write-Host "📦 检查/创建 GitHub 仓库..." -ForegroundColor Cyan

$repoCheckUrl = "https://api.github.com/repos/${GITHUB_USERNAME}/${REPO_NAME}"
$headers = @{
    "Authorization" = "token $GITHUB_TOKEN"
    "Accept" = "application/vnd.github.v3+json"
}

# 检查仓库是否已存在
try {
    $checkResponse = Invoke-RestMethod -Uri $repoCheckUrl -Headers $headers -Method Get -ErrorAction SilentlyContinue
    Write-Host "✅ 仓库已存在：${GITHUB_USERNAME}/${REPO_NAME}" -ForegroundColor Green
} catch {
    # 仓库不存在，创建新仓库
    Write-Host "🔨 创建新仓库..." -ForegroundColor Yellow
    
    $createBody = @{
        name = $REPO_NAME
        description = $REPO_DESCRIPTION
        private = $IS_PRIVATE
        auto_init = $false
    } | ConvertTo-Json
    
    try {
        $createResponse = Invoke-RestMethod `
            -Uri "https://api.github.com/user/repos" `
            -Headers $headers `
            -Method Post `
            -Body $createBody `
            -ContentType "application/json"
        
        Write-Host "✅ 仓库创建成功：${GITHUB_USERNAME}/${REPO_NAME}" -ForegroundColor Green
        if ($IS_PRIVATE) {
            Write-Host "🔒 仓库类型：私有 (Private)" -ForegroundColor Cyan
        } else {
            Write-Host "🌍 仓库类型：公开 (Public)" -ForegroundColor Cyan
        }
    } catch {
        Write-Host "❌ 仓库创建失败：" -ForegroundColor Red
        Write-Host $_.Exception.Message -ForegroundColor Red
        exit 1
    }
}

# 设置远程仓库
Write-Host ""
Write-Host "🔗 设置远程仓库..." -ForegroundColor Cyan
$remoteUrl = "https://${GITHUB_USERNAME}:${GITHUB_TOKEN}@github.com/${GITHUB_USERNAME}/${REPO_NAME}.git"
git remote add origin $remoteUrl
Write-Host "✅ 远程仓库已设置" -ForegroundColor Green

# 设置默认分支
Write-Host ""
Write-Host "🌿 设置默认分支..." -ForegroundColor Cyan
git branch -M main 2>$null
Write-Host "✅ 默认分支：main" -ForegroundColor Green

# 推送代码
Write-Host ""
Write-Host "🚀 推送代码到 GitHub..." -ForegroundColor Cyan
git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "================================" -ForegroundColor Green
    Write-Host "✅ 上传成功！" -ForegroundColor Green
    Write-Host ""
    Write-Host "📍 仓库地址：" -ForegroundColor Cyan
    Write-Host "   https://github.com/${GITHUB_USERNAME}/${REPO_NAME}" -ForegroundColor White
    Write-Host ""
    Write-Host "📋 后续更新代码：" -ForegroundColor Cyan
    Write-Host "   git add -A" -ForegroundColor White
    Write-Host "   git commit -m `"更新说明`"" -ForegroundColor White
    Write-Host "   git push" -ForegroundColor White
    Write-Host ""
    Write-Host "🔒 安全提示：" -ForegroundColor Yellow
    Write-Host "   建议删除脚本中的 Token，或设置权限：" -ForegroundColor Gray
    Write-Host "   icacls upload-to-github.ps1 /grant:r `$($env:USERNAME):R" -ForegroundColor Gray
    Write-Host ""
} else {
    Write-Host ""
    Write-Host "❌ 推送失败，请检查：" -ForegroundColor Red
    Write-Host "   1. Token 是否有效" -ForegroundColor Yellow
    Write-Host "   2. 网络连接" -ForegroundColor Yellow
    Write-Host "   3. 仓库权限" -ForegroundColor Yellow
    exit 1
}
