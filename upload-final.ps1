# 完整的 GitHub 上传脚本
$ErrorActionPreference = "Continue"

Write-Host "🦊 GitHub 上传脚本" -ForegroundColor Green
Write-Host "================" -ForegroundColor Green

# 配置
$username = "innosilion"
$token = "YOUR_GITHUB_TOKEN_HERE"
$repo = "linux-tui-app"
$repoUrl = "https://github.com/${username}/${repo}.git"

# 1. 检查认证
Write-Host "`n[1/5] 检查 GitHub 认证..." -ForegroundColor Cyan
try {
    $user = Invoke-RestMethod -Uri "https://api.github.com/user" -Headers @{Authorization="token $token"}
    Write-Host "✅ 认证成功：$($user.login)" -ForegroundColor Green
} catch {
    Write-Host "❌ 认证失败：$($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# 2. 检查/创建仓库
Write-Host "`n[2/5] 检查仓库..." -ForegroundColor Cyan
try {
    $repoInfo = Invoke-RestMethod -Uri "https://api.github.com/repos/${username}/${repo}" -Headers @{Authorization="token $token"}
    Write-Host "✅ 仓库已存在：$($repoInfo.html_url)" -ForegroundColor Green
    Write-Host "   私有：$($repoInfo.private)" -ForegroundColor Gray
    Write-Host "   默认分支：$($repoInfo.default_branch)" -ForegroundColor Gray
} catch {
    Write-Host "🔨 创建新仓库..." -ForegroundColor Yellow
    $body = @{name=$repo; description="Linux TUI 管理系统"; private=$true; auto_init=$false} | ConvertTo-Json
    $newRepo = Invoke-RestMethod -Uri "https://api.github.com/user/repos" -Headers @{Authorization="token $token"} -Method Post -Body $body -ContentType "application/json"
    Write-Host "✅ 仓库创建成功：$($newRepo.html_url)" -ForegroundColor Green
}

# 3. 配置 Git
Write-Host "`n[3/5] 配置 Git..." -ForegroundColor Cyan
git config user.name "innosilion"
git config user.email "innosilion@users.noreply.github.com"
Write-Host "✅ Git 用户信息已设置" -ForegroundColor Green

# 4. 设置远程仓库
Write-Host "`n[4/5] 设置远程仓库..." -ForegroundColor Cyan
git remote remove origin 2>$null
git remote add origin $repoUrl
Write-Host "✅ 远程仓库：$repoUrl" -ForegroundColor Green

# 5. 推送
Write-Host "`n[5/5] 推送代码..." -ForegroundColor Cyan
git branch -M main 2>$null

Write-Host "执行：git push -u origin main" -ForegroundColor Gray
$pushOutput = git push -u origin main 2>&1

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✅✅✅ 推送成功！" -ForegroundColor Green
    Write-Host "`n📍 仓库地址：https://github.com/${username}/${repo}" -ForegroundColor Cyan
    Write-Host "`n推送详情:" -ForegroundColor Gray
    $pushOutput | ForEach-Object { Write-Host "  $_" -ForegroundColor Gray }
} else {
    Write-Host "`n❌ 推送失败" -ForegroundColor Red
    Write-Host "错误信息:" -ForegroundColor Yellow
    $pushOutput | ForEach-Object { Write-Host "  $_" -ForegroundColor Yellow }
    
    # 尝试使用 gh CLI
    Write-Host "`n尝试使用 gh CLI..." -ForegroundColor Yellow
    if (Get-Command gh -ErrorAction SilentlyContinue) {
        gh auth login --with-token 2>$null
        $ghResult = gh repo sync $username/$repo 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✅ 使用 gh CLI 同步成功" -ForegroundColor Green
        } else {
            Write-Host "❌ gh CLI 也失败：$ghResult" -ForegroundColor Red
        }
    } else {
        Write-Host "⚠️  未安装 gh CLI" -ForegroundColor Yellow
    }
}
