# 🚀 GitHub 上传指南

## ✅ 本地仓库已准备好

Git 仓库已初始化，代码已提交。现在需要上传到 GitHub。

---

## 📋 方式一：使用 Personal Access Token（推荐）

### 第 1 步：创建 GitHub Token

1. 访问 https://github.com/settings/tokens
2. 点击 **Generate new token (classic)**
3. 填写：
   - **Note**: `LinuxTUI Upload`
   - **Expiration**: 选择 90 天或更长
   - **Scopes**: 勾选 `repo`（完整仓库权限）
4. 点击 **Generate token**
5. **复制 Token**（只显示一次！）类似：`ghp_xxxxxxxxxxxxxxxxxxxx`

### 第 2 步：在 GitHub 创建仓库

1. 访问 https://github.com/new
2. 填写：
   - **Repository name**: `linux-tui-app`（或您喜欢的名字）
   - **Description**: `基于 Textual 的 Linux 命令行 UI 管理系统`
   - **Public/Private**: 根据需要选择
   - **不要勾选** "Add a README file"
3. 点击 **Create repository**

### 第 3 步：推送代码

在您的 Linux 服务器上执行：

```bash
cd /opt/linux-tui-app

# 设置 Git 用户信息（如果没有设置过）
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# 添加远程仓库（替换为您的 GitHub 用户名和仓库名）
git remote add origin https://YOUR_USERNAME:YOUR_TOKEN@github.com/YOUR_USERNAME/linux-tui-app.git

# 推送代码
git branch -M main
git push -u origin main
```

**示例：**
```bash
git remote add origin https://zhaosan:ghp_abc123xyz456@github.com/zhaosan/linux-tui-app.git
git push -u origin main
```

---

## 📋 方式二：使用 SSH Key

### 第 1 步：生成 SSH Key

```bash
# 生成 SSH Key
ssh-keygen -t ed25519 -C "your.email@example.com"

# 按提示操作（直接回车使用默认路径）
```

### 第 2 步：添加 SSH Key 到 GitHub

1. 查看公钥内容：
   ```bash
   cat ~/.ssh/id_ed25519.pub
   ```
2. 复制输出内容（以 `ssh-ed25519` 开头）
3. 访问 https://github.com/settings/keys
4. 点击 **New SSH key**
5. 填写：
   - **Title**: `Linux Server`
   - **Key type**: Authentication Key
   - **Key**: 粘贴公钥内容
6. 点击 **Add SSH key**

### 第 3 步：创建仓库并推送

```bash
cd /opt/linux-tui-app

# 添加远程仓库（SSH 方式）
git remote add origin git@github.com:YOUR_USERNAME/linux-tui-app.git

# 推送
git branch -M main
git push -u origin main
```

---

## 📋 方式三：使用浏览器插件（最简单）

如果您使用 Chrome/Edge 浏览器：

1. 安装 **GitHub CLI** 或 **GitKraken** 等工具
2. 在 GitHub 创建空仓库
3. 使用工具的图形界面推送

---

## 🔍 验证上传

推送成功后，访问您的 GitHub 仓库页面，应该能看到所有文件：

```
linux-tui-app/
├── app.py
├── config.yaml
├── requirements.txt
├── README.md
├── QUICK_START.md
├── PARAMS_GUIDE.md
├── INTEGRATION_GUIDE.md
├── .gitignore
└── modules/
    ├── __init__.py
    ├── base_module.py
    ├── config_loader.py
    └── template_module.py
```

---

## 📝 后续更新代码

修改代码后，推送更新：

```bash
cd /opt/linux-tui-app

# 查看修改
git status

# 添加修改
git add -A

# 提交
git commit -m "添加新功能：xxx"

# 推送
git push
```

---

## ⚠️ 注意事项

### 1. 敏感信息

**不要提交到 GitHub：**
- API Key
- 密码
- Token
- 私人配置文件

如果 `config.yaml` 包含敏感信息：

```bash
# 1. 创建示例文件
cp config.yaml config.yaml.example

# 2. 编辑 config.yaml.example，删除敏感信息
nano config.yaml.example

# 3. 提交示例文件
git add config.yaml.example
git commit -m "添加配置示例"

# 4. 确保 config.yaml 在 .gitignore 中
```

### 4. 使用环境变量

在代码中使用环境变量而不是硬编码：

```python
# 好 ✅
api_key = os.environ.get("API_KEY")

# 不好 ❌
api_key = "sk-1234567890abcdef"
```

---

## 🎯 快速命令总结

```bash
# 首次设置
git init
git add -A
git commit -m "Initial commit"
git branch -M main
git remote add origin https://TOKEN@github.com/USER/REPO.git
git push -u origin main

# 日常更新
git add -A
git commit -m "更新说明"
git push
```

---

## 📞 需要帮助？

告诉我：
1. 您的 GitHub 用户名
2. 希望仓库公开还是私有
3. 选择哪种认证方式（Token/SSH）

我可以直接帮您生成完整的命令！
