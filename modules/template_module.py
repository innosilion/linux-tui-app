#!/usr/bin/env python3
"""
自定义模块模板 - 集成独立 Python 项目（支持配置文件参数）
复制此文件，修改项目路径和参数即可接入您的功能
"""

from .base_module import BaseModuleScreen
from .config_loader import get_config_loader
from textual.widgets import Input, Label
from textual.binding import Binding
from typing import Dict, Any
import subprocess
import sys
import os
import json

# 获取全局配置加载器
config_loader = get_config_loader()

# ============== 辅助函数 ==============

def run_python_project(project_name: str, args: list, cwd: str = None, timeout: int = 300) -> tuple:
    """
    运行独立的 Python 项目
    
    Args:
        project_name: 项目名称
        args: 命令行参数列表
        cwd: 工作目录（可选）
        timeout: 超时秒数
    
    Returns:
        (returncode, stdout, stderr)
    """
    # 从配置获取项目路径
    project_path = config_loader.get_project_path(project_name)
    if not project_path:
        raise Exception(f"项目未找到：{project_name}（请检查 config.yaml）")
    
    # 获取模块配置
    module_config = config_loader.get_module_config(project_name) or {}
    entry = module_config.get('entry', 'main.py')
    venv = module_config.get('venv', 'venv/bin/python')
    
    # 构建 Python 解释器路径
    python_bin = os.path.join(project_path, venv)
    if not os.path.exists(python_bin):
        python_bin = "python3"  # 回退到系统 Python
    
    # 构建入口脚本路径
    entry_script = os.path.join(project_path, entry)
    
    # 构建完整命令
    cmd = [python_bin, entry_script] + args
    
    # 执行
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=timeout,
        cwd=cwd or project_path,
        env=os.environ.copy()
    )
    
    return result.returncode, result.stdout, result.stderr


# ============== 模块 1: Autodump ==============
class AutodumpModule(BaseModuleScreen):
    """自动转储模块"""
    
    MODULE_NAME = "Autodump"
    MODULE_VERSION = "1.0.0"
    MODULE_DESCRIPTION = "自动数据转储功能"
    MODULE_ICON = "📤"
    
    BINDINGS = [
        *BaseModuleScreen.BINDINGS,
        Binding("d", "set_default_path", "默认路径"),
        Binding("s", "show_config", "显示配置"),
    ]
    
    def create_params_inputs(self):
        """创建参数输入"""
        yield Label("输出路径:")
        yield Input(placeholder="/path/to/output", id="param-output-path")
        
        yield Label("文件格式:")
        yield Input(placeholder="json/csv/sql", id="param-format")
        
        yield Label("压缩选项:")
        yield Input(placeholder="gzip/none", id="param-compress")
        
        # 额外参数（可选）
        yield Label("额外参数 (可选):")
        yield Input(placeholder="--custom-arg value", id="param-extra")
    
    def get_params(self) -> Dict[str, Any]:
        """获取参数值"""
        return {
            "output_path": self.query_one("#param-output-path", Input).value,
            "format": self.query_one("#param-format", Input).value,
            "compress": self.query_one("#param-compress", Input).value,
            "extra": self.query_one("#param-extra", Input).value,
        }
    
    def execute(self, params: Dict[str, Any]) -> str:
        """
        核心执行逻辑 - 调用 Autodump Python 项目（使用配置文件参数）
        """
        self.log("正在调用 Autodump 项目...")
        self.log(f"用户参数：{params}")
        
        # 从配置文件获取完整参数列表
        args = config_loader.get_module_args("autodump", params)
        
        # 添加额外参数（用户手动输入的）
        if params.get('extra'):
            args.extend(params['extra'].split())
        
        # 获取超时设置
        timeout = config_loader.get_timeout("autodump", default=600)
        
        self.log(f"完整命令行参数：{args}")
        
        # 调用 Python 项目
        returncode, stdout, stderr = run_python_project("autodump", args, timeout=timeout)
        
        # 记录输出
        if stdout:
            self.log("输出:")
            for line in stdout.strip().split("\n"):
                self.log(f"  {line}")
        
        # 检查错误
        if returncode != 0:
            raise Exception(f"Autodump 执行失败 (退出码 {returncode}):\n{stderr}")
        
        if stderr:
            self.log("警告:")
            for line in stderr.strip().split("\n"):
                self.log(f"  {line}")
        
        return f"Autodump 完成 (退出码：{returncode})"
    
    def action_set_default_path(self) -> None:
        """设置默认路径"""
        self.query_one("#param-output-path", Input).value = "/tmp/autodump"
        self.notify("已设置默认路径")
    
    def action_show_config(self) -> None:
        """显示当前模块配置"""
        config = config_loader.get_module_config("autodump")
        if config:
            self.notify(f"配置已加载：{config.get('project_path')}")
            self.log(f"模块配置：{config}")
        else:
            self.notify("⚠️ 未找到模块配置")


# ============== 模块 2: RunTools ==============
class RunToolsModule(BaseModuleScreen):
    """工具运行模块"""
    
    MODULE_NAME = "RunTools"
    MODULE_VERSION = "1.0.0"
    MODULE_DESCRIPTION = "运行系统工具"
    MODULE_ICON = "🔧"
    
    def create_params_inputs(self):
        yield Label("工具名称:")
        yield Input(placeholder="tool_name", id="param-tool-name")
        
        yield Label("工具参数:")
        yield Input(placeholder="--arg1 value1 --arg2 value2", id="param-tool-args")
        
        yield Label("超时 (秒):")
        yield Input(placeholder="30", id="param-timeout")
    
    def get_params(self) -> Dict[str, Any]:
        return {
            "tool_name": self.query_one("#param-tool-name", Input).value,
            "tool_args": self.query_one("#param-tool-args", Input).value,
            "timeout": int(self.query_one("#param-timeout", Input).value or "30"),
        }
    
    def execute(self, params: Dict[str, Any]) -> str:
        """调用 RunTools Python 项目（配置驱动）"""
        self.log(f"运行工具：{params['tool_name']}")
        self.log(f"工具参数：{params['tool_args']}")
        
        # 从配置获取参数
        args = config_loader.get_module_args("runtools", params)
        
        # 添加工具的额外参数
        if params.get('tool_args'):
            args.extend(params['tool_args'].split())
        
        timeout = config_loader.get_timeout("runtools", default=params.get('timeout', 300))
        self.log(f"完整参数：{args}")
        
        returncode, stdout, stderr = run_python_project("runtools", args, timeout=timeout)
        
        if stdout:
            self.log("工具输出:")
            for line in stdout.strip().split("\n"):
                self.log(f"  {line}")
        
        if returncode != 0:
            raise Exception(f"RunTools 执行失败 (退出码 {returncode}):\n{stderr}")
        
        return f"工具执行完成 (退出码：{returncode})"


# ============== 模块 3: Generate ==============
class GenerateModule(BaseModuleScreen):
    """生成模块"""
    
    MODULE_NAME = "Generate"
    MODULE_VERSION = "1.0.0"
    MODULE_DESCRIPTION = "内容生成功能"
    MODULE_ICON = "✨"
    
    def create_params_inputs(self):
        yield Label("生成类型:")
        yield Input(placeholder="code/text/config", id="param-type")
        
        yield Label("模板:")
        yield Input(placeholder="template_name", id="param-template")
        
        yield Label("输出数量:")
        yield Input(placeholder="1", id="param-count")
        
        yield Label("输出目录:")
        yield Input(placeholder="/path/to/output", id="param-output-dir")
    
    def get_params(self) -> Dict[str, Any]:
        return {
            "type": self.query_one("#param-type", Input).value,
            "template": self.query_one("#param-template", Input).value,
            "count": int(self.query_one("#param-count", Input).value or "1"),
            "output_dir": self.query_one("#param-output-dir", Input).value,
        }
    
    def execute(self, params: Dict[str, Any]) -> str:
        """调用 Generate Python 项目（配置驱动）"""
        self.log(f"生成类型：{params['type']}, 模板：{params['template']}, 数量：{params['count']}")
        
        args = config_loader.get_module_args("generate", params)
        timeout = config_loader.get_timeout("generate", default=300)
        
        self.log(f"完整参数：{args}")
        
        returncode, stdout, stderr = run_python_project("generate", args, timeout=timeout)
        
        if stdout:
            self.log("生成结果:")
            for line in stdout.strip().split("\n"):
                self.log(f"  {line}")
        
        if returncode != 0:
            raise Exception(f"Generate 执行失败 (退出码 {returncode}):\n{stderr}")
        
        return f"生成完成 (退出码：{returncode})"


# ============== 模块 4: Download ==============
class DownloadModule(BaseModuleScreen):
    """下载模块"""
    
    MODULE_NAME = "Download"
    MODULE_VERSION = "1.0.0"
    MODULE_DESCRIPTION = "文件下载功能"
    MODULE_ICON = "⬇️"
    
    def create_params_inputs(self):
        yield Label("URL:")
        yield Input(placeholder="https://example.com/file.zip", id="param-url")
        
        yield Label("保存路径:")
        yield Input(placeholder="/path/to/save", id="param-dest")
        
        yield Label("并发数:")
        yield Input(placeholder="4", id="param-threads")
    
    def get_params(self) -> Dict[str, Any]:
        return {
            "url": self.query_one("#param-url", Input).value,
            "destination": self.query_one("#param-dest", Input).value,
            "threads": int(self.query_one("#param-threads", Input).value or "4"),
        }
    
    def execute(self, params: Dict[str, Any]) -> str:
        """调用 Download Python 项目（配置驱动）"""
        self.log(f"下载 URL: {params['url']}, 保存到：{params['destination']}")
        
        args = config_loader.get_module_args("download", params)
        timeout = config_loader.get_timeout("download", default=7200)
        
        self.log(f"完整参数：{args}")
        
        returncode, stdout, stderr = run_python_project("download", args, timeout=timeout)
        
        if stdout:
            self.log("下载进度:")
            for line in stdout.strip().split("\n"):
                self.log(f"  {line}")
        
        if returncode != 0:
            raise Exception(f"Download 执行失败 (退出码 {returncode}):\n{stderr}")
        
        return f"下载完成 (退出码：{returncode})"


# ============== 模块 5: Upload ==============
class UploadModule(BaseModuleScreen):
    """上传模块"""
    
    MODULE_NAME = "Upload"
    MODULE_VERSION = "1.0.0"
    MODULE_DESCRIPTION = "文件上传功能"
    MODULE_ICON = "⬆️"
    
    def create_params_inputs(self):
        yield Label("文件路径:")
        yield Input(placeholder="/path/to/file", id="param-file")
        
        yield Label("目标 URL:")
        yield Input(placeholder="https://api.example.com/upload", id="param-url")
        
        yield Label("认证 Token:")
        yield Input(placeholder="your_token", id="param-token", password=True)
    
    def get_params(self) -> Dict[str, Any]:
        return {
            "file_path": self.query_one("#param-file", Input).value,
            "url": self.query_one("#param-url", Input).value,
            "token": self.query_one("#param-token", Input).value,
        }
    
    def execute(self, params: Dict[str, Any]) -> str:
        """调用 Upload Python 项目（配置驱动）"""
        self.log(f"上传文件：{params['file_path']}, 目标：{params['url']}")
        
        args = config_loader.get_module_args("upload", params)
        timeout = config_loader.get_timeout("upload", default=600)
        
        self.log(f"完整参数：{args}")
        
        returncode, stdout, stderr = run_python_project("upload", args, timeout=timeout)
        
        if stdout:
            self.log("上传响应:")
            for line in stdout.strip().split("\n"):
                self.log(f"  {line}")
        
        if returncode != 0:
            raise Exception(f"Upload 执行失败 (退出码 {returncode}):\n{stderr}")
        
        return f"上传成功 (退出码：{returncode})"


# ============== 模块 6: Init ==============
class InitModule(BaseModuleScreen):
    """初始化模块"""
    
    MODULE_NAME = "Init"
    MODULE_VERSION = "1.0.0"
    MODULE_DESCRIPTION = "系统初始化功能"
    MODULE_ICON = "🚀"
    
    BINDINGS = [
        *BaseModuleScreen.BINDINGS,
        Binding("y", "confirm_init", "确认初始化"),
    ]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.init_confirmed = False
    
    def create_params_inputs(self):
        yield Label("初始化类型:")
        yield Input(placeholder="full/quick/custom", id="param-type")
        
        yield Label("配置文件:")
        yield Input(placeholder="config.yaml", id="param-config")
        
        yield Label("跳过选项 (逗号分隔):")
        yield Input(placeholder="backup,check", id="param-skip")
        
        yield Label("确认口令:")
        yield Input(placeholder="输入 INIT 确认", id="param-confirm")
    
    def get_params(self) -> Dict[str, Any]:
        return {
            "type": self.query_one("#param-type", Input).value,
            "config": self.query_one("#param-config", Input).value,
            "skip": [s.strip() for s in self.query_one("#param-skip", Input).value.split(",") if s.strip()],
            "confirm": self.query_one("#param-confirm", Input).value,
        }
    
    def execute(self, params: Dict[str, Any]) -> str:
        """调用 Init Python 项目（配置驱动）"""
        # 安全检查
        safety = config_loader.get_safety_config("init")
        if safety.get('require_confirm') and params['confirm'] != safety.get('confirm_keyword', 'INIT'):
            raise Exception(f"❌ 确认口令错误，请输入 '{safety.get('confirm_keyword', 'INIT')}'")
        
        self.log(f"初始化类型：{params['type']}, 配置：{params['config']}")
        
        args = config_loader.get_module_args("init", params)
        timeout = config_loader.get_timeout("init", default=600)
        
        self.log(f"完整参数：{args}")
        self.log("⚠️ 开始初始化...")
        
        returncode, stdout, stderr = run_python_project("init", args, timeout=timeout)
        
        if stdout:
            self.log("初始化日志:")
            for line in stdout.strip().split("\n"):
                self.log(f"  {line}")
        
        if returncode != 0:
            raise Exception(f"Init 执行失败 (退出码 {returncode}):\n{stderr}")
        
        return f"初始化完成 (退出码：{returncode})"
    
    def action_confirm_init(self) -> None:
        """确认初始化"""
        self.init_confirmed = True
        self.notify("⚠️ 已确认，请输入 INIT 口令并执行")


# ============== 模块 7: Delete ==============
class DeleteModule(BaseModuleScreen):
    """删除模块"""
    
    MODULE_NAME = "Delete"
    MODULE_VERSION = "1.0.0"
    MODULE_DESCRIPTION = "文件/数据删除功能"
    MODULE_ICON = "🗑️"
    
    BINDINGS = [
        *BaseModuleScreen.BINDINGS,
        Binding("y", "confirm_delete", "确认删除"),
    ]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.delete_confirmed = False
    
    def create_params_inputs(self):
        yield Label("目标路径:")
        yield Input(placeholder="/path/to/delete", id="param-path")
        
        yield Label("删除类型:")
        yield Input(placeholder="file/folder/database", id="param-type")
        
        yield Label("递归删除:")
        yield Input(placeholder="true/false", id="param-recursive")
        
        yield Label("确认口令:")
        yield Input(placeholder="输入 DELETE 确认", id="param-confirm")
    
    def get_params(self) -> Dict[str, Any]:
        return {
            "path": self.query_one("#param-path", Input).value,
            "type": self.query_one("#param-type", Input).value,
            "recursive": self.query_one("#param-recursive", Input).value.lower() == "true",
            "confirm": self.query_one("#param-confirm", Input).value,
        }
    
    def execute(self, params: Dict[str, Any]) -> str:
        """调用 Delete Python 项目（配置驱动）"""
        # 安全检查
        safety = config_loader.get_safety_config("delete")
        confirm_keyword = safety.get('confirm_keyword', 'DELETE')
        
        if safety.get('require_confirm') and params['confirm'] != confirm_keyword:
            raise Exception(f"❌ 确认口令错误，请输入 '{confirm_keyword}'")
        
        # 路径长度检查
        max_len = safety.get('max_path_length', 500)
        if len(params['path']) > max_len:
            raise Exception(f"❌ 路径过长（{len(params['path'])} > {max_len}），可能存在风险")
        
        self.log(f"删除目标：{params['path']}, 类型：{params['type']}")
        self.log("⚠️ 执行删除操作...")
        
        args = config_loader.get_module_args("delete", params)
        timeout = config_loader.get_timeout("delete", default=120)
        
        self.log(f"完整参数：{args}")
        
        returncode, stdout, stderr = run_python_project("delete", args, timeout=timeout)
        
        if stdout:
            self.log("删除日志:")
            for line in stdout.strip().split("\n"):
                self.log(f"  {line}")
        
        if returncode != 0:
            raise Exception(f"Delete 执行失败 (退出码 {returncode}):\n{stderr}")
        
        return f"删除完成 (退出码：{returncode})"
    
    def action_confirm_delete(self) -> None:
        """确认删除"""
        self.delete_confirmed = True
        self.notify("⚠️ 已确认，请输入 DELETE 口令并执行")


# ============== 模块注册表 ==============
# 所有模块在此注册，方便主应用加载

MODULE_REGISTRY = {
    "autodump": {
        "class": AutodumpModule,
        "info": AutodumpModule.get_module_info(),
        "binding": "a",
        "binding_desc": "Autodump",
    },
    "runtools": {
        "class": RunToolsModule,
        "info": RunToolsModule.get_module_info(),
        "binding": "t",
        "binding_desc": "RunTools",
    },
    "generate": {
        "class": GenerateModule,
        "info": GenerateModule.get_module_info(),
        "binding": "g",
        "binding_desc": "Generate",
    },
    "download": {
        "class": DownloadModule,
        "info": DownloadModule.get_module_info(),
        "binding": "d",
        "binding_desc": "Download",
    },
    "upload": {
        "class": UploadModule,
        "info": UploadModule.get_module_info(),
        "binding": "u",
        "binding_desc": "Upload",
    },
    "init": {
        "class": InitModule,
        "info": InitModule.get_module_info(),
        "binding": "i",
        "binding_desc": "Init",
    },
    "delete": {
        "class": DeleteModule,
        "info": DeleteModule.get_module_info(),
        "binding": "x",
        "binding_desc": "Delete",
    },
}


def get_all_modules():
    """获取所有可用模块"""
    return MODULE_REGISTRY


def get_module(name: str):
    """获取指定模块"""
    return MODULE_REGISTRY.get(name.lower())
