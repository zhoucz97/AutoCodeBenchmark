# AutoCodeBench + OpenHands 集成指南

本文档详细介绍如何将 AutoCodeBench (ACB) 与 OpenHands 进行集成，以实现与 Terminal-Bench 框架下 ACB 接入 OpenHands 的效果对齐。

## 概述

使用OpenHands + DeepSeek-V3.1做效果对齐

|  | ACB+OH+DeepSeek-V3.1 | ACB+TB+OH+DeepSeek-V3.1 |
|---------|---------------------------|---------------------|
| 第一次   | 31.5%                     | 32.5%               |
| 第二次   | 30.5%                     | 29.5%               |
| 第三次   | 34.5%                     | 31.5%               |
| **平均**  | **32.2%±2.1%**           | **31.2%±1.5%**     |


- Openhands轨迹日志：`oh_sessions.zip`
- 数据集结果：`acb_results.zip`
- 沙盒执行结果：`exec_results.zip`

---

整个集成流程包含以下主要步骤：
1. 数据集准备
2. Docker 镜像下载与容器启动
3. 环境配置
4. 文件准备
5. OpenHands 执行
6. 沙盒验证


## 1. 数据集准备

首先解压 `autocodebench-lite200.zip` 文件以获取 `autocodebench-lite200` 数据集。该数据集包含 200 个任务，从 AutoCodeBench-Lite 中每种编程语言选取前 10 个任务构成。

```bash
unzip autocodebench-lite200.zip
```

> **注意**：您也可以使用完整的 AutoCodeBench-Lite 数据集（共 1,586 条任务），可通过以下链接获取：
> `https://huggingface.co/datasets/tencent/AutoCodeBenchmark/blob/main/autocodebench_lite.jsonl`


然后为每个任务生成 prompt.txt 文件：

```bash
python3 read_instructions.py
```

## 2. Docker 镜像下载与容器启动

下载 AutoCodeBench 在 Terminal-Bench 配置下的专用镜像：

```bash
docker pull jasonchou97/sandbox:tb6
```

使用后台模式启动容器并将本地目录挂载至容器的 `/mnt` 文件夹，方便后续操作：

```bash
docker run -d --name openhands -v your_local_dir_path:/mnt jasonchou97/sandbox:tb6 sleep 1000h
```

进入容器：

```bash
docker exec -it openhands /bin/bash
```

## 3. 环境配置

为确保结果的可复现性，使用与 Terminal-Bench 相同的环境配置。

### 参考配置

- [OpenHands 安装脚本](https://github.com/laude-institute/terminal-bench/blob/main/terminal_bench/agents/installed_agents/openhands/openhands-setup.sh.j2)
- [OpenHands 环境变量](https://github.com/laude-institute/terminal-bench/blob/main/terminal_bench/agents/installed_agents/openhands/openhands_agent.py#L25)

### 安装依赖和配置环境

在容器内执行以下命令：

```bash
cd /app

# 更新软件包并安装依赖
apt-get update
apt-get install -y curl git
curl -LsSf https://astral.sh/uv/install.sh | sh

# 配置 Python 环境
source $HOME/.local/bin/env
uv python install 3.13
OPENHANDS_VENV="/opt/openhands-venv"
mkdir -p /opt
uv venv $OPENHANDS_VENV --python 3.13
source $OPENHANDS_VENV/bin/activate

# 安装 OpenHands
uv pip install openhands-ai
uv pip install deprecated

# 配置环境变量
export LLM_BASE_URL=https://xxxx.com  # 例如：https://api.deepseek.com
export LLM_API_KEY=your_api_key
export LLM_MODEL=model_name  # 例如：deepseek/deepseek-chat
export AGENT_ENABLE_PROMPT_EXTENSIONS=False
export AGENT_ENABLE_BROWSING=False
export ENABLE_BROWSER=False
export SANDBOX_ENABLE_AUTO_LINT=True
export SKIP_DEPENDENCY_CHECK=1
export RUN_AS_OPENHANDS=False
export RUNTIME=local
```

## 4. 文件准备

将以下文件移动到与容器 `/mnt` 目录链接的本地文件夹中：
- `autocodebench-lite200` 数据集文件夹
- `run.sh` 执行脚本
- `autotest_runner.py` 沙盒验证脚本

> **安全提示**：OpenHands 在 `/app` 目录下工作，而 ACB-lite200 放置在 `/mnt` 目录。虽然答案泄露的风险极小，但建议删除 `autocodebench-lite200` 各任务目录下的 `/tests`、`run-tests.sh` 和 `solution.sh` 文件以确保测试的公平性。


## 5. OpenHands 执行

执行以下命令开始 OpenHands 评估：

```bash
cd /app
bash /mnt/run.sh
```

> **性能提示**：该过程耗时较长（超过 5 小时），建议耐心等待。

## 6. 沙盒验证

### 安装沙盒环境

所有任务执行完毕后，安装沙盒验证环境：

```bash
cd /app
uv init
uv add pytest==8.4.1
uv add /data/sandbox_local_package/dist/sandbox_local-1.0.0-py3-none-any.whl
```

### 执行验证

运行沙盒验证以获取任务通过率：

```bash
cd /app
python /mnt/autotest_runner.py
```

> **性能提示**：沙盒验证速度较快，通常在 10 分钟内完成。

## 故障排除

如果在设置或执行过程中遇到问题，请检查以下事项：

1. 确保所有环境变量已正确设置
2. 验证 Docker 容器具有足够的资源
3. 检查所有必需文件是否已正确挂载到 `/mnt` 目录
4. 确认在运行命令前已激活 OpenHands 虚拟环境

如需更多支持，请参考 [OpenHands 官方文档](https://github.com/All-Hands-AI/OpenHands)， [Terminal-Bench 代码库](https://github.com/laude-institute/terminal-bench)， 或 [AutoCodeBench 代码库](https://github.com/Tencent-Hunyuan/AutoCodeBenchmark)。