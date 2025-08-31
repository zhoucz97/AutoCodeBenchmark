#!/usr/bin/env python3
"""
自动化测试脚本
功能：
1. 读取autocodebench下的每个task
2. 将solution.txt复制到/app/solution.txt（如果solution.txt不存在，直接标记为失败）
3. 执行uv run pytest test_outputs.py -rA
4. 判断测试结果是否通过
5. 测试完成后删除/app/solution.txt
6. 记录到execute.log并计算通过率
"""

import os
import shutil
import subprocess
import re
from pathlib import Path
from datetime import datetime


class AutoTestRunner:
    def __init__(self, base_dir):
        self.base_dir = Path(base_dir)
        self.autocodebench_dir = self.base_dir / "autocodebench"
        self.log_file = self.base_dir / "execute.log"
        self.results = []
        
    def get_all_tasks(self):
        """获取所有task目录"""
        tasks = []
        if not self.autocodebench_dir.exists():
            print(f"错误: autocodebench目录不存在: {self.autocodebench_dir}")
            return tasks
            
        for task_dir in sorted(self.autocodebench_dir.iterdir()):
            # 获取所有task目录，不管是否有solution.txt（没有solution.txt的会被标记为失败）
            if task_dir.is_dir() and not task_dir.name.startswith('.'):
                tasks.append(task_dir)
        return tasks
    
    def copy_solution_to_app(self, task_dir):
        """复制solution.txt到/app/solution.txt"""
        solution_file = task_dir / "solution.txt"
        target_file = Path("/app/solution.txt")
        
        try:
            if solution_file.exists():
                # 确保/app目录存在
                os.makedirs("/app", exist_ok=True)
                shutil.copy2(solution_file, target_file)
                return True
            else:
                return False
        except Exception as e:
            print(f"错误: 复制solution.txt失败 {task_dir}: {e}")
            return False
    
    def run_tests(self, task_dir):
        """运行测试并返回结果"""
        test_dir = task_dir / "tests"
        test_file = test_dir / "test_outputs.py"
        
        if not test_file.exists():
            return False, f"测试文件不存在: {test_file}"
        
        try:
            # 切换到task目录运行测试
            original_dir = os.getcwd()
            os.chdir(task_dir)
            
            # 运行测试命令
            cmd = ["uv", "run", "pytest", "tests/test_outputs.py", "-rA"]
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                timeout=300  # 5分钟超时
            )
            
            # 恢复原目录
            os.chdir(original_dir)
            
            # 分析测试结果
            success = self.analyze_test_output(result.stdout, result.stderr, result.returncode)
            output = f"STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}\nReturn code: {result.returncode}"
            
            return success, output
            
        except subprocess.TimeoutExpired:
            os.chdir(original_dir)
            return False, "测试超时"
        except Exception as e:
            os.chdir(original_dir)
            return False, f"运行测试时出错: {e}"
    
    def analyze_test_output(self, stdout, stderr, return_code):
        """分析测试输出判断是否通过"""
        # 如果返回码为0，通常表示测试通过
        if return_code == 0:
            return True
            
        # 检查输出中的关键词
        output_text = stdout + stderr
        
        # 查找pytest的结果摘要
        if "FAILED" in output_text or "ERROR" in output_text:
            return False
        
        # 查找通过的测试
        if re.search(r'(\d+) passed', output_text):
            # 检查是否有失败的测试
            if re.search(r'(\d+) failed', output_text) or re.search(r'(\d+) error', output_text):
                return False
            return True
            
        return False
    
    def cleanup_solution_file(self):
        """删除/app/solution.txt文件"""
        try:
            solution_file = Path("/app/solution.txt")
            if solution_file.exists():
                solution_file.unlink()
        except Exception as e:
            print(f"警告: 删除/app/solution.txt失败: {e}")
    
    def write_log(self, task_name, success, output):
        """写入日志文件"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        status = "PASS" if success else "FAIL"
        
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(f"\n{'='*80}\n")
            f.write(f"时间: {timestamp}\n")
            f.write(f"任务: {task_name}\n")
            f.write(f"结果: {status}\n")
            f.write(f"详细输出:\n{output}\n")
    
    def run_all_tests(self):
        """运行所有测试"""
        print("开始自动化测试...")
        
        # 清空日志文件
        with open(self.log_file, "w", encoding="utf-8") as f:
            f.write(f"自动化测试日志 - 开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        tasks = self.get_all_tasks()

        # tasks = tasks[:5]

        print(f"找到 {len(tasks)} 个测试任务")
        
        total_tasks = len(tasks)
        passed_tasks = 0
        
        for i, task_dir in enumerate(tasks, 1):
            task_name = task_dir.name
            print(f"\n[{i}/{total_tasks}] 测试任务: {task_name}")
            
            # 复制solution.txt到/app
            if not self.copy_solution_to_app(task_dir):
                self.results.append((task_name, False))
                error_msg = f"solution.txt不存在于 {task_dir}"
                self.write_log(task_name, False, error_msg)
                print(f"  ✗ {error_msg}")
                # 确保清理任何可能残留的文件
                self.cleanup_solution_file()
                continue
            
            print(f"  ✓ 已复制 solution.txt 到 /app/")
            
            # 运行测试
            print(f"  正在运行测试...")
            success, output = self.run_tests(task_dir)
            
            if success:
                passed_tasks += 1
                print(f"  ✓ 测试通过")
            else:
                print(f"  ✗ 测试失败")
            
            # 记录结果
            self.results.append((task_name, success))
            self.write_log(task_name, success, output)
            
            # 测试完成后删除/app/solution.txt
            self.cleanup_solution_file()
        
        # 计算并显示通过率
        pass_rate = (passed_tasks / total_tasks) * 100 if total_tasks > 0 else 0
        
        print(f"\n{'='*60}")
        print(f"测试完成!")
        print(f"总任务数: {total_tasks}")
        print(f"通过任务: {passed_tasks}")
        print(f"失败任务: {total_tasks - passed_tasks}")
        print(f"通过率: {pass_rate:.2f}%")
        print(f"详细日志已保存到: {self.log_file}")
        
        # 将最终统计写入日志
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(f"\n{'='*80}\n")
            f.write(f"最终统计 - 结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"总任务数: {total_tasks}\n")
            f.write(f"通过任务: {passed_tasks}\n")
            f.write(f"失败任务: {total_tasks - passed_tasks}\n")
            f.write(f"通过率: {pass_rate:.2f}%\n")
            f.write(f"\n通过的任务:\n")
            for task_name, success in self.results:
                if success:
                    f.write(f"  ✓ {task_name}\n")
            f.write(f"\n失败的任务:\n")
            for task_name, success in self.results:
                if not success:
                    f.write(f"  ✗ {task_name}\n")
        
        # 最终清理
        self.cleanup_solution_file()
        print(f"已清理 /app/solution.txt")


def main():
    # 获取脚本所在目录
    script_dir = Path(__file__).parent
    
    # 创建测试运行器
    runner = AutoTestRunner(script_dir)
    
    # 运行所有测试
    runner.run_all_tests()


if __name__ == "__main__":
    main()
