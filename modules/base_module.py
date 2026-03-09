#!/usr/bin/env python3
"""
模块基类 - 所有自定义功能模块的父类
提供统一的接口和通用功能
"""

from textual.app import ComposeResult
from textual.screen import Screen
from textual.containers import Container, Vertical, Horizontal
from textual.widgets import Header, Footer, Static, Button, Input, Label, DataTable, LoadingIndicator
from textual.binding import Binding
from textual import work
from abc import abstractmethod
from typing import Optional, Any, Dict, List
from datetime import datetime
import traceback


class BaseModuleScreen(Screen):
    """
    所有自定义模块的基类
    
    使用方式：
    1. 继承此类
    2. 实现 execute() 方法（核心业务逻辑）
    3. 实现 get_module_info() 返回模块信息
    4. 可选：重写 compose() 自定义 UI
    """
    
    BINDINGS = [
        Binding("escape", "back", "返回"),
        Binding("e", "execute", "执行"),
        Binding("c", "clear_log", "清日志"),
    ]
    
    # 模块元数据（子类覆盖）
    MODULE_NAME = "未命名模块"
    MODULE_VERSION = "1.0.0"
    MODULE_DESCRIPTION = "模块描述"
    MODULE_ICON = "📦"
    
    def __init__(self, config: Optional[Dict] = None, **kwargs):
        super().__init__(**kwargs)
        self.config = config or {}
        self.execution_log: List[str] = []
        self.current_status = "就绪"
        self.last_execution_time: Optional[datetime] = None
    
    def compose(self) -> ComposeResult:
        """默认 UI 布局 - 可被子类重写"""
        yield Header()
        
        with Vertical(id="module-container"):
            # 标题区
            yield Static(f"{self.MODULE_ICON} {self.MODULE_NAME}", id="module-title")
            yield Static(self.MODULE_DESCRIPTION, id="module-description", classes="text-muted")
            
            # 状态栏
            with Horizontal(id="status-bar"):
                yield Static(f"状态：{self.current_status}", id="status-text")
                yield Static(id="status-time")
            
            # 参数输入区
            yield Static("⚙️ 参数设置", id="params-title")
            with Container(id="params-container"):
                yield from self.create_params_inputs()
            
            # 操作按钮区
            yield Static("🎯 操作", id="actions-title")
            with Horizontal(id="action-buttons"):
                yield Button("▶️ 执行", id="btn-execute", variant="primary")
                yield Button("📋 查看日志", id="btn-logs")
                yield Button("⚙️ 配置", id="btn-config")
            
            # 日志输出区
            yield Static("📝 执行日志", id="log-title")
            with Container(id="log-container"):
                yield Static(id="log-output", classes="log-box")
        
        yield Footer()
    
    CSS = """
    #module-container {
        padding: 1 2;
        height: 100%;
    }
    
    #module-title {
        text-style: bold;
        margin: 0 0 0.5 0;
    }
    
    .text-muted {
        color: $text-muted;
        margin: 0 0 1 0;
    }
    
    #status-bar {
        background: $panel;
        padding: 0.5 1;
        border: solid $primary;
        margin: 0 0 1 0;
        align: center middle;
    }
    
    #status-bar Static {
        margin: 0 1;
    }
    
    #params-title, #actions-title, #log-title {
        text-style: bold;
        margin: 1 0 0.5 0;
    }
    
    #params-container {
        background: $panel;
        padding: 1;
        border: solid $primary;
        margin: 0 0 1 0;
    }
    
    #action-buttons {
        align: left middle;
        margin: 0 0 1 0;
    }
    
    #action-buttons Button {
        margin-right: 1;
    }
    
    #log-container {
        background: $panel;
        padding: 1;
        border: solid $primary;
        height: 1fr;
    }
    
    .log-box {
        background: $surface;
        padding: 0.5;
        height: 100%;
        overflow-y: auto;
        font-family: monospace;
    }
    """
    
    def create_params_inputs(self):
        """
        创建参数输入控件
        子类重写此方法添加自定义参数输入
        返回一个生成器，yield 各种 Input/Select 等控件
        """
        # 默认空实现
        yield Static("无参数")
    
    def get_params(self) -> Dict[str, Any]:
        """
        获取当前参数值
        子类重写此方法从 UI 控件读取参数
        """
        return {}
    
    @abstractmethod
    def execute(self, params: Dict[str, Any]) -> Any:
        """
        核心执行方法 - 必须实现
        
        Args:
            params: 参数字典，从 get_params() 获取
        
        Returns:
            执行结果（任意类型）
        
        Raises:
            Exception: 执行失败时抛出异常
        """
        pass
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """处理按钮点击"""
        button_id = event.button.id
        
        if button_id == "btn-execute":
            self.action_execute()
        elif button_id == "btn-logs":
            self.notify("📋 日志已滚动到底部")
            log_widget = self.query_one("#log-output", Static)
            log_widget.scroll_end(animate=False)
        elif button_id == "btn-config":
            self.action_config()
    
    @work(exclusive=True)
    def action_execute(self) -> None:
        """执行模块功能（异步）"""
        try:
            self.update_status("执行中...")
            self.log(f"[{datetime.now().strftime('%H:%M:%S')}] 开始执行")
            
            # 获取参数
            params = self.get_params()
            self.log(f"参数：{params}")
            
            # 执行核心逻辑
            result = self.execute(params)
            
            # 记录结果
            self.last_execution_time = datetime.now()
            self.log(f"[{datetime.now().strftime('%H:%M:%S')}] 执行成功")
            self.log(f"结果：{result}")
            
            self.update_status("✅ 成功")
            self.notify(f"✅ {self.MODULE_NAME} 执行成功")
            
        except Exception as e:
            error_msg = traceback.format_exc()
            self.log(f"[{datetime.now().strftime('%H:%M:%S')}] ❌ 执行失败")
            self.log(error_msg)
            self.update_status("❌ 失败")
            self.notify(f"❌ {self.MODULE_NAME} 执行失败：{str(e)}")
    
    def update_status(self, status: str) -> None:
        """更新状态栏"""
        self.current_status = status
        try:
            self.query_one("#status-text", Static).update(f"状态：{status}")
            self.query_one("#status-time", Static).update(
                datetime.now().strftime("%H:%M:%S")
            )
        except Exception:
            pass  # UI 可能还未加载
    
    def log(self, message: str) -> None:
        """添加日志"""
        self.execution_log.append(message)
        try:
            log_widget = self.query_one("#log-output", Static)
            log_widget.update("\n".join(self.execution_log[-50:]))  # 保留最近 50 条
            log_widget.scroll_end(animate=False)
        except Exception:
            pass
    
    def action_clear_log(self) -> None:
        """清空日志"""
        self.execution_log.clear()
        try:
            self.query_one("#log-output", Static).update("")
        except Exception:
            pass
        self.notify("📋 日志已清空")
    
    def action_config(self) -> None:
        """打开配置（子类可重写）"""
        self.notify("⚙️ 配置功能（待实现）")
    
    def action_back(self) -> None:
        """返回主界面"""
        self.app.pop_screen()
    
    def on_mount(self) -> None:
        """挂载时初始化"""
        self.log(f"[{datetime.now().strftime('%H:%M:%S')}] 模块已加载")
        self.update_status("就绪")


def get_module_info():
    """模块信息 - 子类必须覆盖"""
    return {
        "name": "基础模块",
        "version": "1.0.0",
        "description": "所有模块的基类",
        "screen_class": BaseModuleScreen
    }
