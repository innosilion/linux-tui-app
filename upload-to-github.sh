#!/bin/bash
# GitHub 上传脚本
# 使用方法：bash upload-to-github.sh

set -e

echo "🦊 Linux TUI - GitHub 上传助手"
echo "================================"
echo ""

# 配置区（请修改以下变量）
GITHUB_USERNAME="YOUR_USERNAME"      # ← 改为您的 GitHub 用户名
GITHUB_TOKEN="YOUR_TOKEN"            # ← 改为您的 Personal Access Token
REPO_NAME="linux-tui-app"            # ← 可以修改为其他仓库名
REPO_DESCRIPTION="基于 Textual 的 Linux 命令行 UI 管理系统"
IS_PRIVATE="true"                    # true = 私有仓库，false = 公开仓库

# ============== 以下代码通常不需要修改 ==============

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "📁 当前目录：$SCRIPT_DIR"
echo ""

# 检查 Git
if ! command -v git &> /dev/null; then
    echo "❌ 错误：未找到 Git"
    echo "请安装：sudo apt install git -y"
    exit 1
fi

# 检查配置
if [ "$GITHUB_USERNAME" = "YOUR_USERNAME" ]; then
    echo "❌ 错误：请编辑脚本，设置 GITHUB_USERNAME"
    exit 1
fi

if [ "$GITHUB_TOKEN" = "YOUR_TOKEN" ]; then
    echo "❌ 错误：请编辑脚本，设置 GITHUB_TOKEN"
    echo "   获取 Token: https://github.com/settings/tokens"
    exit 1
fi

# 检查是否已有远程仓库
if git remote -v | grep -q "origin"; then
    echo "⚠️  已存在远程仓库配置："
    git remote -v
    echo ""
    read -p "是否删除现有配置并重新设置？(y/N): " confirm
    if [[ $confirm =~ ^[Yy]$ ]]; then
        git remote remove origin
        echo "✅ 已删除远程配置"
    else
        echo "⏭️  跳过远程仓库设置"
    fi
fi

# 创建 GitHub 仓库（使用 API）
echo ""
echo "📦 检查/创建 GitHub 仓库..."

REPO_URL="https://api.github.com/user/repos"
REPO_CHECK_URL="https://api.github.com/repos/${GITHUB_USERNAME}/${REPO_NAME}"

# 检查仓库是否已存在
HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" \
    -H "Authorization: token ${GITHUB_TOKEN}" \
    "${REPO_CHECK_URL}")

if [ "$HTTP_STATUS" = "200" ]; then
    echo "✅ 仓库已存在：${GITHUB_USERNAME}/${REPO_NAME}"
else
    echo "🔨 创建新仓库..."
    
    RESPONSE=$(curl -s -X POST \
        -H "Authorization: token ${GITHUB_TOKEN}" \
        -H "Accept: application/vnd.github.v3+json" \
        -d "{
            \"name\": \"${REPO_NAME}\",
            \"description\": \"${REPO_DESCRIPTION}\",
            \"private\": ${IS_PRIVATE},
            \"auto_init\": false
        }" \
        "${REPO_URL}")
    
    # 检查是否创建成功
    if echo "$RESPONSE" | grep -q "\"name\":\"${REPO_NAME}\""; then
        echo "✅ 仓库创建成功：${GITHUB_USERNAME}/${REPO_NAME}"
        if [ "$IS_PRIVATE" = "true" ]; then
            echo "🔒 仓库类型：私有 (Private)"
        else
            echo "🌍 仓库类型：公开 (Public)"
        fi
    else
        echo "❌ 仓库创建失败："
        echo "$RESPONSE"
        exit 1
    fi
fi

# 设置远程仓库
echo ""
echo "🔗 设置远程仓库..."
REMOTE_URL="https://${GITHUB_USERNAME}:${GITHUB_TOKEN}@github.com/${GITHUB_USERNAME}/${REPO_NAME}.git"
git remote add origin "$REMOTE_URL"
echo "✅ 远程仓库已设置"

# 设置默认分支
echo ""
echo "🌿 设置默认分支..."
git branch -M main 2>/dev/null || true
echo "✅ 默认分支：main"

# 推送代码
echo ""
echo "🚀 推送代码到 GitHub..."
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "================================"
    echo "✅ 上传成功！"
    echo ""
    echo "📍 仓库地址："
    echo "   https://github.com/${GITHUB_USERNAME}/${REPO_NAME}"
    echo ""
    echo "📋 后续更新代码："
    echo "   git add -A"
    echo "   git commit -m \"更新说明\""
    echo "   git push"
    echo ""
    echo "🔒 安全提示："
    echo "   建议删除脚本中的 Token，或设置权限："
    echo "   chmod 600 upload-to-github.sh"
    echo ""
else
    echo ""
    echo "❌ 推送失败，请检查："
    echo "   1. Token 是否有效"
    echo "   2. 网络连接"
    echo "   3. 仓库权限"
    exit 1
fi
