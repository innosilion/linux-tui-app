# 📝 参数配置指南

现在您的模块支持**灵活的参数配置**了！

## 🎯 三种参数来源

### 1. 配置文件预设（`config.yaml`）

**适合：** 固定参数、敏感信息、默认选项

```yaml
modules:
  autodump:
    # 默认参数（每次执行都会追加）
    default_args:
      --verbose: ""
      --backup: ""
    
    # 隐藏参数（不显示在界面）
    hidden_args:
      --api-key: "${AUTODUMP_API_KEY}"  # 支持环境变量
      --config: "/etc/autodump/config.yaml"
    
    # 参数映射（TUI 参数 → 命令行参数）
    param_mapping:
      output_path: "--output"
      format: "--format"
```

### 2. TUI 界面输入

**适合：** 每次执行可能变化的参数

```
┌─ 参数设置 ─────────────────┐
│ 输出路径：/tmp/data        │
│ 文件格式：json             │
│ 压缩选项：gzip             │
│ 额外参数：--custom value   │
└────────────────────────────┘
```

### 3. 环境变量

**适合：** 密钥、Token、路径等敏感信息

```yaml
hidden_args:
  --api-key: "${AUTODUMP_API_KEY}"
  --token: "${UPLOAD_TOKEN}"
```

在 Linux 服务器上设置：
```bash
export AUTODUMP_API_KEY="your_secret_key"
export UPLOAD_TOKEN="your_upload_token"
```

## 📋 配置详解

### `default_args` - 默认参数

每次执行都会自动追加的参数：

```yaml
default_args:
  --verbose: ""      # 布尔标志（无值）
  --log-level: "info"  # 带值的参数
  --retry: "3"
```

生成的命令行：
```bash
python main.py --verbose --log-level info --retry 3 ...
```

### `hidden_args` - 隐藏参数

不在 TUI 界面显示，但会传给项目：

```yaml
hidden_args:
  --api-key: "${API_KEY}"
  --config: "/etc/app/config.yaml"
  --no-color: ""  # 禁用彩色输出（TUI 自己处理）
```

### `param_mapping` - 参数映射

将 TUI 参数名映射到命令行参数名：

```yaml
param_mapping:
  output_path: "--output"    # TUI 的 output_path → 命令行的 --output
  format: "--format"
  compress: "--compress"
  tool_args: ""              # 空字符串表示直接追加原始参数
```

### `required_params` - 必需参数

提示用户哪些参数是必需的（目前用于文档）：

```yaml
required_params:
  - output_path
  - format
```

### `safety` - 安全配置

危险操作的安全检查：

```yaml
safety:
  require_confirm: true
  confirm_keyword: "DELETE"
  max_path_length: 500  # 防止误删整个文件系统
```

## 🔧 实际示例

### 示例 1：Autodump 模块

**config.yaml:**
```yaml
autodump:
  default_args:
    --verbose: ""
    --backup: ""
  hidden_args:
    --api-key: "${AUTODUMP_API_KEY}"
  param_mapping:
    output_path: "--output"
    format: "--format"
    compress: "--compress"
```

**TUI 界面输入:**
```
输出路径：/tmp/data
文件格式：json
压缩选项：gzip
```

**最终命令行:**
```bash
python /opt/myprojects/autodump/main.py \
    --verbose \
    --backup \
    --output /tmp/data \
    --format json \
    --compress gzip \
    --api-key your_secret_key \
    --no-color
```

### 示例 2：RunTools 模块（带自由参数）

**config.yaml:**
```yaml
runtools:
  default_args:
    --log-level: "info"
  param_mapping:
    tool_name: "--tool"
    tool_args: ""  # 空表示直接追加
    timeout: "--timeout"
```

**TUI 界面输入:**
```
工具名称：backup
工具参数：--full --compress --exclude /tmp
超时：300
```

**最终命令行:**
```bash
python /opt/myprojects/runtools/main.py \
    --log-level info \
    --tool backup \
    --full --compress --exclude /tmp \
    --timeout 300
```

### 示例 3：Upload 模块（带敏感信息）

**config.yaml:**
```yaml
upload:
  default_args:
    --multipart: ""
    --retry: "3"
  hidden_args:
    --user-agent: "LinuxTUI-Uploader/1.0"
  param_mapping:
    file_path: "--file"
    url: "--url"
    token: "--token"
```

**TUI 界面输入:**
```
文件路径：/home/user/data.zip
目标 URL: https://api.example.com/upload
认证 Token: •••••••• (密码输入框)
```

**最终命令行:**
```bash
python /opt/myprojects/upload/main.py \
    --multipart \
    --retry 3 \
    --file /home/user/data.zip \
    --url https://api.example.com/upload \
    --token your_token \
    --user-agent "LinuxTUI-Uploader/1.0"
```

## 🛠️ 修改配置

### 步骤 1：编辑 config.yaml

```bash
nano /opt/linux-tui-app/config.yaml
```

### 步骤 2：调整参数映射

如果您的项目使用不同的参数名：

```yaml
# 您的项目用 -o 而不是 --output
param_mapping:
  output_path: "-o"
  format: "-f"
  compress: "-c"
```

### 步骤 3：添加新参数

```yaml
# 添加新的默认参数
default_args:
  --new-feature: ""
  --config-file: "/etc/myapp/config.yaml"

# 添加新的隐藏参数
hidden_args:
  --license-key: "${MY_LICENSE_KEY}"
```

### 步骤 4：设置环境变量

```bash
# 添加到 ~/.bashrc 或 /etc/environment
echo 'export AUTODUMP_API_KEY="your_key"' >> ~/.bashrc
echo 'export UPLOAD_TOKEN="your_token"' >> ~/.bashrc
source ~/.bashrc
```

## 🧪 测试配置

### 测试 1：查看配置是否加载

启动 TUI 后，在任意模块按 `S` 键（Show Config）：

```
通知：配置已加载：autodump
日志：模块配置：{'project_path': 'autodump', 'entry': 'main.py', ...}
```

### 测试 2：查看完整命令行

在模块日志中会显示：

```
完整命令行参数：['--verbose', '--backup', '--output', '/tmp/data', ...]
```

### 测试 3：手动验证

在命令行手动运行一次，确认参数格式：

```bash
cd /opt/myprojects/autodump
python main.py --help
python main.py --output /tmp/test --format json --verbose
```

## 💡 高级技巧

### 技巧 1：条件参数

根据参数值决定是否追加：

```python
# 在模块的 execute() 中
if params.get('compress') == 'gzip':
    args.append('--gzip-level')
    args.append('9')
```

### 技巧 2：参数验证

在执行前验证参数：

```python
def execute(self, params: Dict[str, Any]) -> str:
    # 验证路径存在
    if not os.path.exists(params['file_path']):
        raise Exception(f"文件不存在：{params['file_path']}")
    
    # 验证 URL 格式
    if not params['url'].startswith('http'):
        raise Exception(f"无效的 URL: {params['url']}")
    
    # 继续执行...
```

### 技巧 3：参数预设模板

在 config.yaml 中定义多套配置：

```yaml
modules:
  download:
    profiles:
      fast:
        --threads: "16"
        --buffer-size: "64M"
      safe:
        --threads: "2"
        --verify-ssl: ""
        --retry: "5"
```

然后在 TUI 界面选择使用哪个配置档。

## 📞 需要帮助？

告诉我：
1. 您的每个项目具体需要哪些参数
2. 哪些参数是固定的，哪些是变化的
3. 是否有敏感信息需要隐藏

我可以直接帮您完善 `config.yaml` 配置！
