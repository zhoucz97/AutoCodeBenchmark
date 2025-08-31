# AutoCodeBench + OpenHands Integration Guide

This document provides detailed instructions on how to integrate AutoCodeBench (ACB) with OpenHands to achieve performance alignment with ACB under the Terminal-Bench framework.

## Overview

Performance alignment using OpenHands + DeepSeek-V3.1

|  | ACB+OH+DeepSeek-V3.1 | ACB+TB+OH+DeepSeek-V3.1 |
|---------|---------------------------|---------------------|
| Round 1   | 31.5%                     | 32.5%               |
| Round 2   | 30.5%                     | 29.5%               |
| Round 3   | 34.5%                     | 31.5%               |
| **Average**  | **32.2%±2.1%**           | **31.2%±1.5%**     |

- OpenHands trajectory logs: `oh_sessions.zip`
- Dataset results: `acb_results.zip`
- Sandbox execution results: `exec_results.zip`

---

The entire integration process consists of the following main steps:
1. Dataset preparation
2. Docker image download and container startup
3. Environment configuration
4. File preparation
5. OpenHands execution
6. Sandbox validation

## 1. Dataset Preparation

First, extract the `autocodebench-lite200.zip` file to obtain the `autocodebench-lite200` dataset. This dataset contains 200 tasks, consisting of the first 10 tasks from each programming language in AutoCodeBench-Lite.

```bash
unzip autocodebench-lite200.zip
```

> **Note**: You can also use the complete AutoCodeBench-Lite dataset (1,586 tasks in total), available at:
> `https://huggingface.co/datasets/tencent/AutoCodeBenchmark/blob/main/autocodebench_lite.jsonl`

Then generate prompt.txt files for each task:

```bash
python3 read_instructions.py
```

## 2. Docker Image Download and Container Startup

Download the specialized AutoCodeBench image configured for Terminal-Bench:

```bash
docker pull jasonchou97/sandbox:tb6
```

Start the container in detached mode and mount a local directory to the container's `/mnt` folder for convenient subsequent operations:

```bash
docker run -d --name openhands -v your_local_dir_path:/mnt jasonchou97/sandbox:tb6 sleep 1000h
```

Enter the container:

```bash
docker exec -it openhands /bin/bash
```

## 3. Environment Configuration

To ensure reproducibility, use the same environment configuration as Terminal-Bench.

### Reference Configuration

- [OpenHands Installation Script](https://github.com/laude-institute/terminal-bench/blob/main/terminal_bench/agents/installed_agents/openhands/openhands-setup.sh.j2)
- [OpenHands Environment Variables](https://github.com/laude-institute/terminal-bench/blob/main/terminal_bench/agents/installed_agents/openhands/openhands_agent.py#L25)

### Install Dependencies and Configure Environment

Execute the following commands inside the container:

```bash
cd /app

# Update packages and install dependencies
apt-get update
apt-get install -y curl git
curl -LsSf https://astral.sh/uv/install.sh | sh

# Configure Python environment
source $HOME/.local/bin/env
uv python install 3.13
OPENHANDS_VENV="/opt/openhands-venv"
mkdir -p /opt
uv venv $OPENHANDS_VENV --python 3.13
source $OPENHANDS_VENV/bin/activate

# Install OpenHands
uv pip install openhands-ai
uv pip install deprecated

# Configure environment variables
export LLM_BASE_URL=https://xxxx.com  # e.g., https://api.deepseek.com
export LLM_API_KEY=your_api_key
export LLM_MODEL=model_name  # e.g., deepseek/deepseek-chat
export AGENT_ENABLE_PROMPT_EXTENSIONS=False
export AGENT_ENABLE_BROWSING=False
export ENABLE_BROWSER=False
export SANDBOX_ENABLE_AUTO_LINT=True
export SKIP_DEPENDENCY_CHECK=1
export RUN_AS_OPENHANDS=False
export RUNTIME=local
```

## 4. File Preparation

Move the following files to the local folder linked to the container's `/mnt` directory:
- `autocodebench-lite200` dataset folder
- `run.sh` execution script
- `autotest_runner.py` sandbox validation script

> **Security Note**: OpenHands operates in the `/app` directory, while ACB-lite200 is placed in the `/mnt` directory. Although the risk of answer leakage is minimal, it is recommended to delete the `/tests`, `run-tests.sh`, and `solution.sh` files from each task directory in `autocodebench-lite200` to ensure test fairness.

## 5. OpenHands Execution

Execute the following commands to start the OpenHands evaluation:

```bash
cd /app
bash /mnt/run.sh
```

> **Performance Note**: This process takes a long time (over 5 hours). Please be patient.

## 6. Sandbox Validation

### Install Sandbox Environment

After all tasks are completed, install the sandbox validation environment:

```bash
cd /app
uv init
uv add pytest==8.4.1
uv add /data/sandbox_local_package/dist/sandbox_local-1.0.0-py3-none-any.whl
```

### Execute Validation

Run sandbox validation to obtain the task pass rate:

```bash
cd /app
python /mnt/autotest_runner.py
```

> **Performance Note**: Sandbox validation is fast and typically completes within 10 minutes.

## Troubleshooting

If you encounter issues during setup or execution, please check the following:

1. Ensure all environment variables are properly set
2. Verify that the Docker container has sufficient resources
3. Check that all required files are properly mounted to the `/mnt` directory
4. Confirm that the OpenHands virtual environment is activated before running commands

For additional support, please refer to the [OpenHands Official Documentation](https://github.com/All-Hands-AI/OpenHands), [Terminal-Bench Repository](https://github.com/laude-institute/terminal-bench), or [AutoCodeBench Repository](https://github.com/Tencent-Hunyuan/AutoCodeBenchmark).
