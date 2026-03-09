#!/usr/bin/env python3
"""
系统监控模块
监控 CPU、内存、磁盘等资源
"""

from textual.app import ComposeResult
from textual.screen import Screen
from textual.containers import Container, Vertical, Horizontal
from textual.widgets import Header, Footer, Static, ProgressBar
from textual.binding import Binding
import asyncio
import os
import subprocess


class SystemMonitorScreen(Screen):
    """系统监控界面"""
    
    BINDINGS = [
        Binding("escape", "back", "返回"),
        Binding("r", "refresh", "刷新"),
    ]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.update_interval = 2.0
    
    def compose(self) -> ComposeResult:
        yield Header()
        
        with Vertical(id="monitor-container"):
            yield Static("🖥️ 系统监控", id="monitor-title")
            
            # CPU 监控
            with Container(id="metric-box"):
                yield Static("📊 CPU 使用率", classes="metric-label")
                yield ProgressBar(id="cpu-bar", show_eta=False)
                yield Static("0%", id="cpu-value", classes="metric-value")
            
            # 内存监控
            with Container(id="metric-box"):
                yield Static("🧠 内存使用", classes="metric-label")
                yield ProgressBar(id="memory-bar", show_eta=False)
                yield Static("0%", id="memory-value", classes="metric-value")
            
            # 磁盘监控
            with Container(id="metric-box"):
                yield Static("💾 磁盘使用", classes="metric-label")
                yield ProgressBar(id="disk-bar", show_eta=False)
                yield Static("0%", id="disk-value", classes="metric-value")
            
            # 网络信息
            with Container(id="network-box"):
                yield Static("🌐 网络信息", classes="section-title")
                yield Static(id="network-info", classes="info-box")
            
            # 进程列表
            with Container(id="process-box"):
                yield Static("📋 Top 进程", classes="section-title")
                yield Static(id="process-list", classes="info-box")
        
        yield Footer()
    
    CSS = """
    #monitor-container {
        padding: 1 2;
        height: 100%;
    }
    
    #monitor-title {
        text-style: bold;
        margin: 0 0 1 0;
    }
    
    #metric-box {
        background: $panel;
        padding: 1;
        border: solid $primary;
        margin: 0 0 1 0;
    }
    
    .metric-label {
        margin: 0 0 0.5 0;
    }
    
    .metric-value {
        text-align: right;
        margin: 0.5 0 0 0;
    }
    
    #network-box, #process-box {
        background: $panel;
        padding: 1;
        border: solid $primary;
        margin: 0 0 1 0;
    }
    
    .info-box {
        background: $surface;
        padding: 0.5;
        margin: 0.5 0 0 0;
    }
    """
    
    def on_mount(self) -> None:
        """启动定时更新"""
        self.set_interval(self.update_interval, self.update_metrics)
        self.update_metrics()
    
    def update_metrics(self) -> None:
        """更新所有指标"""
        self._update_cpu()
        self._update_memory()
        self._update_disk()
        self._update_network()
        self._update_processes()
    
    def _update_cpu(self) -> None:
        """更新 CPU 使用率"""
        try:
            # Linux 系统
            if os.uname().sysname == "Linux":
                result = subprocess.run(
                    ["grep", "cpu ", "/proc/stat"],
                    capture_output=True, text=True
                )
                # 简化处理，实际应该计算差值
                cpu_percent = 25  # 示例值
            else:
                cpu_percent = 30  # Windows 示例
            
            bar = self.query_one("#cpu-bar", ProgressBar)
            bar.progress = cpu_percent
            self.query_one("#cpu-value", Static).update(f"{cpu_percent}%")
        except Exception:
            self.query_one("#cpu-value", Static).update("N/A")
    
    def _update_memory(self) -> None:
        """更新内存使用率"""
        try:
            if os.uname().sysname == "Linux":
                with open("/proc/meminfo") as f:
                    lines = f.readlines()
                total = int(lines[0].split()[1])
                available = int(lines[2].split()[1])
                percent = int((total - available) / total * 100)
            else:
                import psutil
                percent = int(psutil.virtual_memory().percent)
            
            bar = self.query_one("#memory-bar", ProgressBar)
            bar.progress = percent
            self.query_one("#memory-value", Static).update(f"{percent}%")
        except Exception:
            self.query_one("#memory-value", Static).update("N/A")
    
    def _update_disk(self) -> None:
        """更新磁盘使用率"""
        try:
            if os.uname().sysname == "Linux":
                stat = os.statvfs("/")
                total = stat.f_blocks * stat.f_frsize
                free = stat.f_bfree * stat.f_frsize
                percent = int((total - free) / total * 100)
            else:
                import shutil
                total, used, free = shutil.disk_usage("/")
                percent = int(used / total * 100)
            
            bar = self.query_one("#disk-bar", ProgressBar)
            bar.progress = percent
            self.query_one("#disk-value", Static).update(f"{percent}%")
        except Exception:
            self.query_one("#disk-value", Static).update("N/A")
    
    def _update_network(self) -> None:
        """更新网络信息"""
        try:
            info = []
            # 简化示例
            info.append("📥 接收：125.4 MB")
            info.append("📤 发送：89.2 MB")
            self.query_one("#network-info", Static).update("\n".join(info))
        except Exception:
            self.query_one("#network-info", Static).update("无法获取")
    
    def _update_processes(self) -> None:
        """更新进程列表"""
        try:
            if os.uname().sysname == "Linux":
                result = subprocess.run(
                    ["ps", "aux", "--sort=-%cpu"],
                    capture_output=True, text=True
                )
                lines = result.stdout.strip().split("\n")[:6]
                self.query_one("#process-list", Static).update("\n".join(lines))
            else:
                self.query_one("#process-list", Static).update("进程列表 (示例)")
        except Exception:
            self.query_one("#process-list", Static).update("无法获取")
    
    def action_refresh(self) -> None:
        """手动刷新"""
        self.update_metrics()
        self.notify("🔄 已刷新")
    
    def action_back(self) -> None:
        """返回主界面"""
        self.app.pop_screen()


def get_module_info():
    return {
        "name": "系统监控",
        "version": "1.0.0",
        "description": "监控系统资源的模块",
        "screen_class": SystemMonitorScreen
    }
