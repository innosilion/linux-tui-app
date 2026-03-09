#!/usr/bin/env python3
"""
配置加载器
从 YAML 文件加载模块配置，支持环境变量替换
"""

import os
import re
from pathlib import Path
from typing import Dict, Any, Optional, List

try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False
    # 降级方案：使用简单的键值对解析
    print("⚠️  PyYAML 未安装，使用简化配置模式")


class ConfigLoader:
    """配置加载器"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        初始化配置加载器
        
        Args:
            config_path: 配置文件路径，默认当前目录的 config.yaml
        """
        if config_path is None:
            # 查找配置文件
            possible_paths = [
                Path(__file__).parent.parent / "config.yaml",
                Path(__file__).parent / "config.yaml",
                Path("config.yaml"),
            ]
            for path in possible_paths:
                if path.exists():
                    config_path = str(path)
                    break
        
        self.config_path = config_path
        self.config: Dict[str, Any] = {}
        self.modules_config: Dict[str, Any] = {}
        self.global_config: Dict[str, Any] = {}
        
        if config_path and os.path.exists(config_path):
            self.load()
    
    def load(self) -> None:
        """加载配置文件"""
        if not self.config_path:
            return
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 环境变量替换 ${VAR}
        content = self._replace_env_vars(content)
        
        if YAML_AVAILABLE:
            self.config = yaml.safe_load(content) or {}
        else:
            # 简化解析（仅支持基本结构）
            self.config = self._simple_parse(content)
        
        self.modules_config = self.config.get('modules', {})
        self.global_config = self.config.get('global', {})
    
    def _replace_env_vars(self, content: str) -> str:
        """替换 ${VAR} 为环境变量值"""
        def replace(match):
            var_name = match.group(1)
            return os.environ.get(var_name, match.group(0))
        
        return re.sub(r'\$\{([^}]+)\}', replace, content)
    
    def _simple_parse(self, content: str) -> Dict[str, Any]:
        """简化 YAML 解析（降级方案）"""
        # 这里实现一个简单的键值对解析
        # 完整实现需要更多代码，建议安装 PyYAML
        result = {}
        current_section = None
        current_subsection = None
        
        for line in content.split('\n'):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            if line.startswith('modules:'):
                current_section = 'modules'
                result['modules'] = {}
            elif line.startswith('global:'):
                current_section = 'global'
                result['global'] = {}
            elif current_section and ':' in line:
                key, value = line.split(':', 1)
                key = key.strip().lstrip('- ')
                value = value.strip().strip('"\'')
                
                if current_section == 'global':
                    result['global'][key] = value
                elif current_section == 'modules':
                    if not line.startswith(' ') or line.startswith('  '):
                        # 模块名
                        if not line.startswith(' '):
                            current_subsection = key
                            result['modules'][current_subsection] = {}
                        else:
                            # 模块属性
                            if current_subsection:
                                result['modules'][current_subsection][key] = value
        
        return result
    
    def get_module_config(self, module_name: str) -> Optional[Dict[str, Any]]:
        """获取指定模块的配置"""
        return self.modules_config.get(module_name.lower())
    
    def is_module_enabled(self, module_name: str) -> bool:
        """检查模块是否启用"""
        config = self.get_module_config(module_name)
        if not config:
            return False
        return config.get('enabled', True)
    
    def get_project_path(self, module_name: str) -> Optional[str]:
        """获取项目路径"""
        config = self.get_module_config(module_name)
        if not config:
            return None
        
        projects_root = self.config.get('projects_root', '/opt/myprojects')
        project_path = config.get('project_path', module_name)
        
        return os.path.join(projects_root, project_path)
    
    def get_module_args(self, module_name: str, user_params: Dict[str, Any]) -> List[str]:
        """
        构建模块的完整命令行参数
        
        Args:
            module_name: 模块名称
            user_params: 用户从 TUI 界面输入的参数
        
        Returns:
            完整的命令行参数列表
        """
        config = self.get_module_config(module_name)
        if not config:
            return []
        
        args = []
        
        # 1. 添加默认参数
        default_args = config.get('default_args', {})
        for key, value in default_args.items():
            args.append(key)
            if value:  # 有值才添加
                args.append(str(value))
        
        # 2. 添加用户参数（通过 param_mapping 转换）
        param_mapping = config.get('param_mapping', {})
        for param_name, param_value in user_params.items():
            # 跳过确认类参数（不传给实际项目）
            if param_name in ['confirm']:
                continue
            
            # 跳过空值
            if param_value is None or param_value == '':
                continue
            
            cli_arg = param_mapping.get(param_name, f"--{param_name.replace('_', '-')}")
            
            if cli_arg:  # 空字符串表示直接追加原始参数
                if isinstance(param_value, list):
                    # 列表参数（如 skip）
                    for item in param_value:
                        if item:
                            args.append(cli_arg)
                            args.append(str(item))
                elif isinstance(param_value, bool):
                    # 布尔参数
                    if param_value:
                        args.append(cli_arg)
                else:
                    args.append(cli_arg)
                    args.append(str(param_value))
            else:
                # 直接追加（用于自由参数）
                args.append(str(param_value))
        
        # 3. 添加隐藏参数
        hidden_args = config.get('hidden_args', {})
        for key, value in hidden_args.items():
            args.append(key)
            if value:
                args.append(str(value))
        
        # 4. 添加全局隐藏参数
        common_hidden = self.global_config.get('common_hidden_args', {})
        for key, value in common_hidden.items():
            args.append(key)
            if value:
                args.append(str(value))
        
        return args
    
    def get_timeout(self, module_name: str, default: int = 300) -> int:
        """获取模块超时设置"""
        config = self.get_module_config(module_name)
        if not config:
            return default
        return config.get('timeout', default)
    
    def get_safety_config(self, module_name: str) -> Dict[str, Any]:
        """获取模块的安全配置"""
        config = self.get_module_config(module_name)
        if not config:
            return {}
        return config.get('safety', {})
    
    def get_required_params(self, module_name: str) -> List[str]:
        """获取模块的必需参数列表"""
        config = self.get_module_config(module_name)
        if not config:
            return []
        return config.get('required_params', [])
    
    def get_all_module_names(self) -> List[str]:
        """获取所有配置的模块名称"""
        return list(self.modules_config.keys())


# 全局配置实例
_config_loader: Optional[ConfigLoader] = None

def get_config_loader() -> ConfigLoader:
    """获取全局配置加载器实例"""
    global _config_loader
    if _config_loader is None:
        _config_loader = ConfigLoader()
    return _config_loader
