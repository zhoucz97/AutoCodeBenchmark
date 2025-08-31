cd /app

# 遍历/mnt/autocodebench-lite200下的每个任务，读取prompt.txt，逐条运行openhands
for dir in /mnt/autocodebench-lite200/*; do
    if [ -d "$dir" ]; then
		# 启动Openhands执行任务
        # 对齐TB的启动命令。max-iterations设为4，该值越大效果越好，也运行越慢
        SANDBOX_VOLUMES=${PWD}:/workspace:rw /opt/openhands-venv/bin/python -m openhands.core.main -f $dir/prompt.txt --max-iterations 4

        # 执行完毕后，将/app/solution.txt移到task文件夹下暂存
        if [ -f "/app/solution.txt" ]; then
            mv /app/solution.txt $dir/solution.txt
        fi

        # 删掉oh运行产生的文件和文件夹
        rm -rf $(ls /app | grep -v '^\.' | grep -v 'pyproject.toml' | grep -v 'README.md' | grep -v 'uv.lock')
        rm -rf .openhands

    fi
done