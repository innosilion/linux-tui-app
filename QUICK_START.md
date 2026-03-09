# 🚀 快速接入指南

您的 7 个 Python 项目已接入 TUI 框架！

## 📋 第一步：修改项目路径

打开 `modules/template_module.py`，找到顶部的配置区：

```python
# 第 15 行左右
PROJECTS_ROOT = "/opt/myprojects"  # ← 改为您的项目根目录

# 第 18-45 行，修改每个项目的配置
PROJECT_CONFIGS = {
    "autodump": {
        "path": os.path.join(PROJECTS_ROOT, "autodump"),  # ← 您的 Autodump 项目路径
        "entry": "main.py",  # ← 入口文件名（main.py / run.py / __main__.py）
        "venv": "venv/bin/python",  # ← 虚拟环境路径，如无则改 "python3"
    },
    # ... 其他 6 个项目同理
}
```

## 📋 第二步：确认参数格式

每个模块的 `execute()` 方法中，需要确认命令行参数格式是否与您的项目匹配：

```python
# 示例：Autodump 模块
args = [
    "--output", params['output_path'],
    "--format", params['format'],
    "--compress", params['compress'],
]
```

**如果您的项目使用不同参数名，修改这里：**

```python
# 比如您的项目用 -o 而不是 --output
args = [
    "-o", params['output_path'],
    "-f", params['format'],
    "-c", params['compress'],
]
```

## 📋 第三步：部署到 Linux 服务器

```bash
# 1. 上传项目
scp -r linux-tui-app user@your-server:/opt/

# 2. 登录服务器
ssh user@your-server

# 3. 安装 TUI 框架依赖
cd /opt/linux-tui-app
pip3 install -r requirements.txt

# 4. 编辑配置，指向您的项目
nano modules/template_module.py
# 修改 PROJECTS_ROOT 和 PROJECT_CONFIGS

# 5. 运行
python3 app.py
```

## 📋 第四步：测试

1. 启动应用后，按对应快捷键打开模块：
   - `A` - Autodump
   - `T` - RunTools
   - `G` - Generate
   - `D` - Download
   - `U` - Upload
   - `I` - Init
   - `X` - Delete

2. 输入参数，按 `E` 执行

3. 查看日志输出，确认您的项目被正确调用

## 🔧 常见问题

### 问题 1：找不到 Python 项目

**错误：** `FileNotFoundError: [Errno 2] No such file or directory`

**解决：** 检查 `PROJECT_CONFIGS` 中的路径是否正确：

```python
# 确认路径存在
ls -la /opt/myprojects/autodump/
ls -la /opt/myprojects/autodump/main.py
```

### 问题 2：虚拟环境问题

**错误：** `Permission denied` 或 `command not found`

**解决：** 

选项 A - 使用系统 Python：
```python
"venv": "python3"  # 不用虚拟环境
```

选项 B - 修复虚拟环境权限：
```bash
chmod +x /opt/myprojects/autodump/venv/bin/python
```

### 问题 3：参数格式不匹配

**错误：** 您的项目报错 `unrecognized arguments`

**解决：** 修改 `execute()` 中的 `args` 列表，匹配您项目的实际参数：

```python
# 您的项目可能期望这样：
args = ["--config", "config.yaml", "--verbose"]

# 或者这样：
args = ["-c", "config.yaml", "-v"]
```

### 问题 4：需要环境变量

**解决：** 在 `run_python_project()` 函数中添加：

```python
env = os.environ.copy()
env["MY_API_KEY"] = "your_key"
env["DEBUG"] = "1"

result = subprocess.run(
    cmd,
    capture_output=True,
    text=True,
    timeout=timeout,
    cwd=cwd or config["path"],
    env=env  # ← 添加自定义环境变量
)
```

## 📊 完整调用流程

```
用户操作 TUI 界面
    ↓
输入参数 → 点击执行
    ↓
TUI 模块构建命令行参数
    ↓
subprocess.run() 调用您的 Python 项目
    ↓
您的项目执行 (stdout/stderr 实时捕获)
    ↓
结果返回 TUI → 显示在日志区
```

## 🎯 参数传递示例

假设您的 Autodump 项目这样接收参数：

```python
# /opt/myprojects/autodump/main.py
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--output", "-o", required=True)
parser.add_argument("--format", "-f", default="json")
parser.add_argument("--compress", "-c", action="store_true")

args = parser.parse_args()
# 执行转储逻辑...
```

TUI 模块会这样调用：

```bash
python3 /opt/myprojects/autodump/main.py \
    --output /tmp/data \
    --format json \
    --compress
```

## 💡 提示

1. **先手动测试** - 在命令行直接运行您的项目，确认参数格式
2. **逐步对接** - 一次对接一个模块，测试通过再继续
3. **查看日志** - TUI 的日志区会显示完整的命令行和输出
4. **超时设置** - 耗时操作（下载、初始化）增加 timeout 值

## 📞 需要帮助？

告诉我：
1. 您的 7 个项目在服务器上的实际路径
2. 每个项目的入口文件名
3. 每个项目期望的命令行参数格式

我可以直接帮您完成配置！
