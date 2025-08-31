#!/usr/bin/env python3
"""
Script to read and print instructions from all task.yaml files in autocodebench tasks.
"""

import os
import yaml
from pathlib import Path
from tqdm import tqdm


def read_task_instructions(base_dir):
    base_path = Path(base_dir)

    # Get all subdirectories that contain task.yaml files
    task_dirs = []
    for item in base_path.iterdir():
        if item.is_dir():
            task_yaml = item / "task.yaml"
            if task_yaml.exists():
                task_dirs.append(item)
    
    for task_dir in tqdm(task_dirs):
        task_yaml_path = task_dir / "task.yaml"
        prompt_path = task_dir / "prompt.txt"
        with open(task_yaml_path, 'r', encoding='utf-8') as f:
            task_data = yaml.safe_load(f)
        
        question = task_data.get('instruction', 'No instruction found')
        prompt = question

        # 然后写入prompt.txt
        with open(prompt_path, "w", encoding="utf-8") as f:
            f.write(prompt)
            


def main():
    # Specify the autocodebench directory
    autocodebench_dir = "autocodebench-lite200"
    read_task_instructions(autocodebench_dir)


if __name__ == "__main__":
    main()
