#!/usr/bin/env python3
"""
Linux TUI 主应用
基于 Textual 框架的命令行 UI 应用
"""

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.widgets import Header, Footer, Static, Button, Input, Label, DataTable, Tree
from textual.binding import Binding
from textual.screen import Screen
from textual import work

import asyncio
from datetime import datetime

# 导入自定义模块
from modules.template_module import MODULE_REGISTRY


# ============== 状态栏组件 ==============
class StatusBar(Static):
    """底部状态栏，显示系统信息"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.update_interval = 1.0
    
    def compose(self) -> ComposeResult:
        yield Static(id="status-time")
        yield Static(id="status-system")
    
    def on_mount(self) -> None:
        self.set_interval(self.update_interval, self.update_status)
    
    def update_status(self) -> None:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.query_one("#status-time", Static).update(f"🕐 {now}")
        self.query_one("#status-system", Static).update("🖥️ 系统就绪")


# ============== 主界面 ==============
class MainScreen(Screen):
    """主界面屏幕"""
    
    BINDINGS = [
        Binding("q", "quit", "退出"),
        Binding("n", "new_task", "新任务"),
        Binding("r", "refresh", "刷新"),
        Binding("1", "switch_tab('overview')", "概览"),
        Binding("2", "switch_tab('tasks')", "任务"),
        Binding("3", "switch_tab('logs')", "日志"),
        # 自定义模块快捷键
        Binding("a", "open_module('autodump')", "Autodump"),
        Binding("t", "open_module('runtools')", "RunTools"),
        Binding("g", "open_module('generate')", "Generate"),
        Binding("d", "open_module('download')", "Download"),
        Binding("u", "open_module('upload')", "Upload"),
        Binding("i", "open_module('init')", "Init"),
        Binding("x", "open_module('delete')", "Delete"),
    ]
    
    def compose(self) -> ComposeResult:
        yield Header()
        
        with Container(id="main-container"):
            # 左侧导航
            with Vertical(id="sidebar"):
                yield Static("📋 导航菜单", classes="section-title")
                yield Button("概览", id="btn-overview", variant="primary")
                yield Button("任务管理", id="btn-tasks")
                yield Button("系统日志", id="btn-logs")
                yield Button("设置", id="btn-settings")
                
                yield Static("🔧 功能模块", classes="section-title")
                yield Button("📤 Autodump", id="btn-autodump")
                yield Button("🔧 RunTools", id="btn-runtools")
                yield Button("✨ Generate", id="btn-generate")
                yield Button("⬇️ Download", id="btn-download")
                yield Button("⬆️ Upload", id="btn-upload")
                yield Button("🚀 Init", id="btn-init")
                yield Button("🗑️ Delete", id="btn-delete")
                
                yield Static("⚙️ 快捷操作", classes="section-title")
                yield Button("刷新", id="btn-refresh")
                yield Button("帮助", id="btn-help")
            
            # 右侧内容区
            with ScrollableContainer(id="content-area"):
                yield Static("🏠 系统概览", id="page-title")
                
                with Container(id="stats-grid"):
                    yield Static("📊 运行统计", id="stat-box-1")
                    yield Static("📈 性能监控", id="stat-box-2")
                    yield Static("📉 资源使用", id="stat-box-3")
                    yield Static("📋 待办事项", id="stat-box-4")
                
                with Container(id="quick-actions"):
                    yield Static("⚡ 快速操作", id="quick-title")
                    with Horizontal(id="quick-buttons"):
                        yield Button("启动服务", id="btn-start-service")
                        yield Button("停止服务", id="btn-stop-service")
                        yield Button("重启", id="btn-restart")
        
        yield StatusBar(id="status-bar")
        yield Footer()
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        button_id = event.button.id
        self.notify(f"点击了：{button_id}")
        
        if button_id == "btn-overview":
            self.app.switch_screen(MainScreen())
        elif button_id == "btn-refresh":
            self.action_refresh()
        # 自定义模块按钮
        elif button_id == "btn-autodump":
            self.action_open_module("autodump")
        elif button_id == "btn-runtools":
            self.action_open_module("runtools")
        elif button_id == "btn-generate":
            self.action_open_module("generate")
        elif button_id == "btn-download":
            self.action_open_module("download")
        elif button_id == "btn-upload":
            self.action_open_module("upload")
        elif button_id == "btn-init":
            self.action_open_module("init")
        elif button_id == "btn-delete":
            self.action_open_module("delete")
    
    def action_refresh(self) -> None:
        self.notify("🔄 刷新中...")
    
    def action_new_task(self) -> None:
        self.notify("➕ 创建新任务")
    
    def action_switch_tab(self, tab_name: str) -> None:
        self.notify(f"切换到：{tab_name}")
    
    def action_open_module(self, module_name: str) -> None:
        """打开指定模块"""
        module = MODULE_REGISTRY.get(module_name.lower())
        if module:
            self.notify(f"打开模块：{module['info']['name']}")
            self.app.push_screen(module["class"]())
        else:
            self.notify(f"❌ 模块未找到：{module_name}")


# ============== 主应用类 ==============
class LinuxTUIApp(App):
    """Linux TUI 主应用"""
    
    CSS = """
    Screen {
        background: $surface;
    }
    
    #main-container {
        layout: grid;
        grid-size: 2;
        grid-columns: 1fr 3fr;
        height: 100%;
    }
    
    #sidebar {
        background: $panel;
        padding: 1;
        border-right: solid $primary;
    }
    
    #content-area {
        padding: 1 2;
        background: $surface;
    }
    
    .section-title {
        color: $text-muted;
        margin: 1 0;
        text-style: bold;
    }
    
    #page-title {
        text-style: bold;
        margin: 0 0 1 0;
    }
    
    #stats-grid {
        layout: grid;
        grid-size: 2;
        grid-gutter: 1;
        margin: 1 0;
    }
    
    #stats-grid Static {
        background: $panel;
        padding: 1;
        border: solid $primary;
        min-height: 5;
    }
    
    #quick-actions {
        margin: 2 0;
    }
    
    #quick-title {
        text-style: bold;
        margin: 0 0 1 0;
    }
    
    #quick-buttons {
        align: left middle;
    }
    
    #quick-buttons Button {
        margin-right: 1;
    }
    
    #status-bar {
        dock: bottom;
        height: 3;
        background: $panel;
        border-top: solid $primary;
        padding: 0 1;
        layout: grid;
        grid-size: 2;
    }
    
    #status-bar Static {
        align: left middle;
    }
    
    #status-system {
        align: right middle;
    }
    """
    
    BINDINGS = [
        Binding("ctrl+q", "quit", "退出应用"),
    ]
    
    TITLE = "🦊 Linux TUI 管理系统"
    SUB_TITLE = "基于 Textual 的命令行 UI 框架"
    
    def on_mount(self) -> None:
        self.push_screen(MainScreen())
    
    def action_quit(self) -> None:
        self.exit()


# ============== 程序入口 ==============
def main():
    app = LinuxTUIApp()
    app.run()


if __name__ == "__main__":
    main()
