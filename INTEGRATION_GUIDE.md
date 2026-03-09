# 🔌 模块接入指南

您的 7 个功能模块已接入框架！

## 📁 文件位置

```
linux-tui-app/
├── app.py                          # 主应用（已更新）
├── modules/
│   ├── base_module.py              # 模块基类（通用功能）
│   └── template_module.py          # 您的 7 个模块模板
│       ├── AutodumpModule
│       ├── RunToolsModule
│       ├── GenerateModule
│       ├── DownloadModule
│       ├── UploadModule
│       ├── InitModule
│       └── DeleteModule
```

## 🎯 接入步骤

### 方式一：直接替换（推荐）

如果您已有 Python 代码：

1. 打开 `modules/template_module.py`
2. 找到对应模块的 `execute()` 方法
3. 删除示例代码，调用您的现有函数

```python
def execute(self, params: Dict[str, Any]) -> str:
    # 导入您已有的代码
    from your_existing_module import autodump_function
    
    # 调用并返回结果
    result = autodump_function(
        output_path=params['output_path'],
        format=params['format'],
        compress=params['compress']
    )
    return f"完成：{result}"
```

### 方式二：命令行工具

如果您的功能是命令行工具：

```python
def execute(self, params: Dict[str, Any]) -> str:
    import subprocess
    
    # 运行您的命令行工具
    cmd = [
        "your-tool",
        "--output", params['output_path'],
        "--format", params['format'],
    ]
    
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=params.get('timeout', 30)
    )
    
    if result.returncode != 0:
        raise Exception(f"工具执行失败：{result.stderr}")
    
    return result.stdout
```

### 方式三：Shell 脚本

```python
def execute(self, params: Dict[str, Any]) -> str:
    import subprocess
    
    # 运行您的脚本
    script_path = "/path/to/your/script.sh"
    cmd = ["bash", script_path, params['arg1'], params['arg2']]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout
```

## ⌨️ 快捷键

| 按键 | 模块 | 功能 |
|------|------|------|
| `A` | Autodump | 自动转储 |
| `T` | RunTools | 运行工具 |
| `G` | Generate | 内容生成 |
| `D` | Download | 文件下载 |
| `U` | Upload | 文件上传 |
| `I` | Init | 系统初始化 |
| `X` | Delete | 删除操作 |
| `Esc` | - | 返回主界面 |
| `E` | - | 执行当前模块 |
| `C` | - | 清空日志 |

## 📝 参数配置

每个模块都有独立的参数输入区，支持：

- **文本输入** - 路径、URL、名称等
- **密码输入** - Token、密钥（自动隐藏）
- **数字输入** - 超时、数量、线程数等
- **下拉选择** - 选项类参数

## 🔐 安全特性

### 删除操作确认

`DeleteModule` 已内置双重确认：

1. 按 `Y` 确认删除意图
2. 输入口令 "DELETE" 才能执行

```python
# 修改确认口令
if params['confirm'] != "DELETE":
    raise Exception("❌ 确认口令错误，删除已取消")
```

### 危险操作日志

所有操作都会记录到日志：
- 执行时间
- 参数详情
- 执行结果
- 错误堆栈

## 🧪 测试模块

运行测试：

```bash
cd linux-tui-app
python app.py
```

然后按对应快捷键打开模块，输入参数，按 `E` 执行。

## 🛠️ 添加新模块

复制模板，修改类名和元数据：

```python
class MyNewModule(BaseModuleScreen):
    MODULE_NAME = "MyModule"
    MODULE_ICON = "🆕"
    MODULE_DESCRIPTION = "新功能描述"
    
    def create_params_inputs(self):
        yield Label("参数 1:")
        yield Input(placeholder="值", id="param-1")
    
    def get_params(self) -> Dict[str, Any]:
        return {
            "param1": self.query_one("#param-1", Input).value,
        }
    
    def execute(self, params: Dict[str, Any]) -> str:
        # 你的代码
        return "完成"
```

然后在 `MODULE_REGISTRY` 中注册：

```python
MODULE_REGISTRY["mymodule"] = {
    "class": MyNewModule,
    "info": MyNewModule.get_module_info(),
    "binding": "m",
    "binding_desc": "MyModule",
}
```

## 📊 日志输出

执行日志自动显示在模块界面底部：

```
[20:30:15] 开始执行
参数：{'output_path': '/tmp/data', 'format': 'json'}
正在初始化...
处理中 (45%)...
[20:30:18] 执行成功
结果：完成，文件数：15
```

日志自动滚动，保留最近 50 条。

## 🎨 自定义 UI

如果需要特殊 UI 布局，重写 `compose()` 方法：

```python
def compose(self) -> ComposeResult:
    yield Header()
    
    with Vertical():
        yield Static("自定义布局")
        yield DataTable(id="my-table")
        yield Button("特殊按钮")
    
    yield Footer()
```

## 📞 需要帮助？

如果您告诉我：
1. 您的 7 个功能是用什么语言/形式写的
2. 每个功能的输入参数是什么
3. 每个功能的输出/返回值是什么

我可以帮您直接完成代码对接！
