# 🦊 Linux TUI 管理系统

基于 Python Textual 框架的命令行 UI 应用，专为无桌面环境的 Linux 服务器设计。

## ✨ 特性

- **稳定流畅** - 基于异步 asyncio，响应迅速
- **功能强大** - 丰富的 UI 组件和布局系统
- **高度可扩展** - 模块化设计，轻松添加新功能
- **跨平台** - Linux/Unix/macOS/Windows 均可运行
- **美观现代** - 支持 CSS 样式，可自定义主题

## 📦 安装

### 1. 安装依赖

```bash
cd linux-tui-app
pip install -r requirements.txt
```

### 2. 运行应用

```bash
python app.py
```

### 3. 快捷键

| 按键 | 功能 |
|------|------|
| `Ctrl+Q` | 退出应用 |
| `Q` | 退出 |
| `N` | 新建任务 |
| `R` | 刷新 |
| `1-3` | 切换标签页 |
| `Esc` | 返回上一级 |

## 🏗️ 项目结构

```
linux-tui-app/
├── app.py                 # 主应用入口
├── requirements.txt       # Python 依赖
├── README.md             # 说明文档
└── modules/              # 功能模块
    ├── __init__.py
    ├── task_manager.py   # 任务管理模块
    └── system_monitor.py # 系统监控模块
```

## 🔧 扩展指南

### 添加新模块

1. 在 `modules/` 目录创建新文件：

```python
# modules/my_module.py
from textual.screen import Screen
from textual.widgets import Static, Button

class MyModuleScreen(Screen):
    def compose(self):
        yield Static("我的模块")
        yield Button("点击我")

def get_module_info():
    return {
        "name": "我的模块",
        "version": "1.0.0",
        "screen_class": MyModuleScreen
    }
```

2. 在 `app.py` 中注册新模块：

```python
from modules.my_module import MyModuleScreen

# 添加绑定
BINDINGS = [
    Binding("m", "open_my_module", "我的模块"),
]

# 添加方法
def action_open_my_module(self):
    self.push_screen(MyModuleScreen())
```

### 添加 API 接口

在模块中添加 API 调用：

```python
import requests
from textual import work

class APIModule(Screen):
    @work(exclusive=True)
    async def fetch_data(self):
        """异步获取 API 数据"""
        try:
            response = await self.run_worker(
                self._fetch_api
            )
            self.notify(f"获取成功：{response}")
        except Exception as e:
            self.notify(f"错误：{e}")
    
    def _fetch_api(self):
        # 同步 API 调用
        resp = requests.get("https://api.example.com/data")
        return resp.json()
```

### 添加数据库支持

```python
import sqlite3

class DatabaseModule:
    def __init__(self, db_path="data.db"):
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
    
    def create_tables(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                name TEXT,
                status TEXT,
                created_at TIMESTAMP
            )
        """)
        self.conn.commit()
```

## 🎨 自定义样式

Textual 支持 CSS 样式：

```css
/* 在 app.py 的 CSS 变量中定义 */
Screen {
    background: $surface;
}

#my-widget {
    background: $panel;
    border: solid $primary;
    padding: 1;
}
```

## 📊 性能优化

1. **使用异步操作** - 耗时操作使用 `@work` 装饰器
2. **定时更新** - 使用 `set_interval()` 控制刷新频率
3. **懒加载** - 按需加载模块，减少初始启动时间

## 🔐 安全建议

1. 敏感操作添加确认对话框
2. API 密钥使用环境变量存储
3. 日志记录关键操作

## 📝 待办事项

- [ ] 添加配置文件支持
- [ ] 添加日志模块
- [ ] 添加用户认证
- [ ] 添加更多 UI 组件
- [ ] 添加单元测试

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License
