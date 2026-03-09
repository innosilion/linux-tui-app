# 推送到 GitHub 脚本
$ErrorActionPreference = "Stop"

$username = "innosilion"
$token = "YOUR_GITHUB_TOKEN_HERE"
$repo = "linux-tui-app"
$repoUrl = "https://${username}:${token}@github.com/${username}/${repo}.git"

Write-Host "📦 推送到 GitHub: ${username}/${repo}" -ForegroundColor Green

# 检查远程仓库
Write-Host "`n1️⃣ 检查远程仓库..." -ForegroundColor Cyan
try {
    $headers = @{
        "Authorization" = "token $token"
        "Accept" = "application/vnd.github.v3+json"
    }
    
    # 尝试获取仓库信息
    $repoInfo = Invoke-RestMethod -Uri "https://api.github.com/repos/${username}/${repo}" -Headers $headers -Method Get
    Write-Host "✅ 仓库已存在：$($repoInfo.html_url)" -ForegroundColor Green
} catch {
    Write-Host "⚠️  仓库不存在，正在创建..." -ForegroundColor Yellow
    
    # 创建私有仓库
    $body = @{
        name = $repo
        description = "基于 Textual 的 Linux 命令行 UI 管理系统"
        private = $true
        auto_init = $false
    } | ConvertTo-Json
    
    $newRepo = Invoke-RestMethod `
        -Uri "https://api.github.com/user/repos" `
        -Headers $headers `
        -Method Post `
        -Body $body `
        -ContentType "application/json"
    
    Write-Host "✅ 仓库创建成功：$($newRepo.html_url)" -ForegroundColor Green
}

# 设置 Git 配置
Write-Host "`n2️⃣ 配置 Git..." -ForegroundColor Cyan
git config user.name "innosilion" 2>$null
git config user.email "innosilion@users.noreply.github.com" 2>$null

# 设置远程仓库
Write-Host "`n3️⃣ 设置远程仓库..." -ForegroundColor Cyan
git remote remove origin 2>$null
git remote add origin $repoUrl
Write-Host "✅ 远程仓库已设置" -ForegroundColor Green

# 推送
Write-Host "`n4️⃣ 推送代码..." -ForegroundColor Cyan
git branch -M main 2>$null
$pushResult = git push -u origin main 2>&1

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✅ 推送成功！" -ForegroundColor Green
    Write-Host "📍 访问：https://github.com/${username}/${repo}" -ForegroundColor Cyan
} else {
    Write-Host "`n❌ 推送失败：" -ForegroundColor Red
    Write-Host $pushResult -ForegroundColor Red
}
