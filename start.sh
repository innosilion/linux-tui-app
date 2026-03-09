#!/bin/bash
# Linux TUI 应用启动脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🦊 Linux TUI 管理系统"
echo "===================="
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误：未找到 Python3"
    echo "请安装：sudo apt install python3 python3-pip"
    exit 1
fi

# 检查依赖
if ! python3 -c "import textual" 2>/dev/null; then
    echo "📦 安装依赖..."
    pip3 install -r requirements.txt
fi

# 启动应用
echo "🚀 启动应用..."
python3 app.py
