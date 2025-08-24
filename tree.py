#!/usr/bin/env python3
import os
import argparse
import sys
from pathlib import Path


def print_tree(path, prefix="", exclude_dirs=None, file_obj=None, root_path=None):
    """递归打印目录树结构"""
    if exclude_dirs is None:
        exclude_dirs = set()
    
    if root_path is None:
        root_path = Path(path)
    
    def output(text):
        """输出到控制台或文件"""
        if file_obj:
            file_obj.write(text + '\n')
        else:
            print(text)
    
    def is_excluded(entry_path, root):
        """检查路径是否应该被排除"""
        try:
            rel_path = entry_path.relative_to(root)
            rel_path_str = str(rel_path).replace('\\', '/')
            
            # 标准化排除路径列表
            for exclude in exclude_dirs:
                # 先标准化路径分隔符
                clean_exclude = exclude.replace('\\\\', '/').replace('\\', '/')
                
                # 处理相对路径前缀 (./ 或 .\)，但保留单独的点开头的目录名
                if clean_exclude.startswith('./') and len(clean_exclude) > 2:
                    clean_exclude = clean_exclude[2:]
                
                # 移除尾部的斜杠
                clean_exclude = clean_exclude.rstrip('/')
                
                # 移除空路径
                if not clean_exclude:
                    continue
                
                # 检查完整相对路径匹配
                if rel_path_str == clean_exclude:
                    return True
                
                # 检查是否是子路径
                if clean_exclude and rel_path_str.startswith(clean_exclude + '/'):
                    return True
            
            # 检查目录名
            if entry_path.name in exclude_dirs:
                return True
                
        except ValueError:
            pass
        return False
    
    path = Path(path)
    if not path.exists():
        output(f"路径不存在: {path}")
        return
    
    if not path.is_dir():
        output(f"不是目录: {path}")
        return
    
    try:
        entries = list(path.iterdir())
        entries.sort(key=lambda x: (not x.is_dir(), x.name.lower()))
    except PermissionError:
        output(f"{prefix}├── [权限拒绝]")
        return
    
    for i, entry in enumerate(entries):
        if is_excluded(entry, root_path):
            continue
            
        is_last = i == len(entries) - 1
        current_prefix = "└── " if is_last else "├── "
        
        if entry.is_dir():
            output(f"{prefix}{current_prefix}{entry.name}/")
            next_prefix = prefix + ("    " if is_last else "│   ")
            print_tree(entry, next_prefix, exclude_dirs, file_obj, root_path)
        else:
            output(f"{prefix}{current_prefix}{entry.name}")


def main():
    parser = argparse.ArgumentParser(
        description="类似Windows tree命令的目录树打印工具",
        epilog="示例: python tree.py --exclude .git __pycache__ --to output.txt"
    )
    
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="要打印的目录路径 (默认: 当前目录)"
    )
    
    parser.add_argument(
        "--exclude",
        nargs="+",
        default=[],
        help="要排除的目录名称"
    )
    
    parser.add_argument(
        "--to",
        dest="output_file",
        help="输出结果保存到指定文件"
    )
    
    parser.add_argument(
        "--debug",
        action="store_true",
        help="显示调试信息"
    )
    
    args = parser.parse_args()
    
    path = Path(args.path).resolve()
    exclude_dirs = set(args.exclude)
    
    if args.debug:
        print(f"DEBUG: 排除列表原始值: {args.exclude}")
        print(f"DEBUG: 排除列表处理后: {exclude_dirs}")
        print("DEBUG: 处理后的排除路径:")
        for exclude in exclude_dirs:
            clean_exclude = exclude.replace('\\\\', '/').replace('\\', '/')
            if clean_exclude.startswith('./'):
                clean_exclude = clean_exclude[2:]
            elif clean_exclude.startswith('.\\'):
                clean_exclude = clean_exclude[2:]
            clean_exclude = clean_exclude.rstrip('/')
            print(f"  '{exclude}' -> '{clean_exclude}'")
    
    if args.output_file:
        try:
            with open(args.output_file, 'w', encoding='utf-8') as f:
                f.write(f"{path}\n")
                print_tree(path, "", exclude_dirs, f)
            print(f"目录树已保存到: {args.output_file}")
        except IOError as e:
            print(f"无法写入文件 {args.output_file}: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        print(f"{path}")
        print_tree(path, "", exclude_dirs)


if __name__ == "__main__":
    main()