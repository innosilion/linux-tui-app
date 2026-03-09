#!/usr/bin/env python3
"""
任务管理模块
展示如何扩展新功能
"""

from textual.app import ComposeResult
from textual.screen import Screen
from textual.containers import Container, Vertical
from textual.widgets import Header, Footer, DataTable, Button, Static, Input
from textual.binding import Binding
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional


@dataclass
class Task:
    """任务数据类"""
    id: int
    name: str
    status: str  # pending, running, completed, failed
    created_at: datetime
    progress: int = 0


class TaskManagerScreen(Screen):
    """任务管理界面"""
    
    BINDINGS = [
        Binding("escape", "back", "返回"),
        Binding("a", "add_task", "添加任务"),
        Binding("d", "delete_task", "删除任务"),
        Binding("r", "run_task", "运行任务"),
    ]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.tasks: List[Task] = []
        self.task_counter = 0
    
    def compose(self) -> ComposeResult:
        yield Header()
        
        with Vertical(id="task-container"):
            yield Static("📋 任务管理", id="task-title")
            
            # 任务列表
            yield DataTable(id="task-table")
            
            # 操作按钮
            with Container(id="task-actions"):
                yield Button("➕ 添加任务", id="btn-add-task")
                yield Button("▶️ 运行", id="btn-run-task")
                yield Button("⏹️ 停止", id="btn-stop-task")
                yield Button("🗑️ 删除", id="btn-delete-task")
            
            # 任务详情
            yield Static("📝 任务详情", id="detail-title")
            yield Static("选择一个任务查看详情", id="task-detail", classes="detail-box")
        
        yield Footer()
    
    CSS = """
    #task-container {
        padding: 1 2;
        height: 100%;
    }
    
    #task-title {
        text-style: bold;
        margin: 0 0 1 0;
    }
    
    #task-table {
        height: 15;
        border: solid $primary;
    }
    
    #task-actions {
        align: center middle;
        margin: 1 0;
    }
    
    #task-actions Button {
        margin: 0 1;
    }
    
    #detail-title {
        text-style: bold;
        margin: 1 0;
    }
    
    .detail-box {
        background: $panel;
        padding: 1;
        border: solid $primary;
        min-height: 5;
    }
    """
    
    def on_mount(self) -> None:
        """初始化任务表格"""
        table = self.query_one("#task-table", DataTable)
        table.add_columns("ID", "任务名称", "状态", "进度", "创建时间")
        
        # 添加示例任务
        self._add_sample_tasks()
    
    def _add_sample_tasks(self) -> None:
        """添加示例任务"""
        sample_tasks = [
            ("系统备份", "completed", 100),
            ("日志清理", "running", 45),
            ("数据同步", "pending", 0),
            ("服务监控", "running", 78),
        ]
        
        for name, status, progress in sample_tasks:
            self.task_counter += 1
            task = Task(
                id=self.task_counter,
                name=name,
                status=status,
                created_at=datetime.now(),
                progress=progress
            )
            self.tasks.append(task)
            self._add_task_to_table(task)
    
    def _add_task_to_table(self, task: Task) -> None:
        """添加任务到表格"""
        table = self.query_one("#task-table", DataTable)
        status_icons = {
            "pending": "⏳",
            "running": "▶️",
            "completed": "✅",
            "failed": "❌"
        }
        icon = status_icons.get(task.status, "❓")
        
        table.add_row(
            task.id,
            task.name,
            f"{icon} {task.status}",
            f"{task.progress}%",
            task.created_at.strftime("%H:%M:%S")
        )
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """处理按钮点击"""
        button_id = event.button.id
        
        if button_id == "btn-add-task":
            self.action_add_task()
        elif button_id == "btn-run-task":
            self.action_run_task()
        elif button_id == "btn-stop-task":
            self.notify("⏹️ 任务已停止")
        elif button_id == "btn-delete-task":
            self.action_delete_task()
    
    def action_add_task(self) -> None:
        """添加新任务"""
        self.notify("➕ 打开添加任务对话框")
        # 实际使用时可以弹出对话框
    
    def action_run_task(self) -> None:
        """运行选中任务"""
        table = self.query_one("#task-table", DataTable)
        if table.cursor_row is not None:
            row_data = table.get_row_at(table.cursor_row)
            self.notify(f"▶️ 运行任务：{row_data[1]}")
        else:
            self.notify("⚠️ 请先选择一个任务")
    
    def action_delete_task(self) -> None:
        """删除选中任务"""
        table = self.query_one("#task-table", DataTable)
        if table.cursor_row is not None:
            self.notify("🗑️ 确认删除？(需要用户确认)")
        else:
            self.notify("⚠️ 请先选择一个任务")
    
    def action_back(self) -> None:
        """返回主界面"""
        self.app.pop_screen()


# 模块导出
def get_module_info():
    return {
        "name": "任务管理",
        "version": "1.0.0",
        "description": "管理系统任务的模块",
        "screen_class": TaskManagerScreen
    }
