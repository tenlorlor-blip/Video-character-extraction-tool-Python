"""
project_paths.py

项目路径管理模块。

这个文件专门负责：
1. 自动识别项目根目录
2. 管理 input 文件夹
3. 管理 output 总文件夹
4. 自动创建 output/output1、output/output2、output/output3...
"""

import os

from video_person_tools import ensure_dir


# ============================================================
# 1. 项目根目录
# ============================================================

# 当前项目根目录
# 例如：
# C:\Users\28761\Desktop\vediotest
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# ============================================================
# 2. 输入输出目录
# ============================================================

# 输入视频文件夹
# 视频统一放这里：
# vediotest/input/
INPUT_DIR = os.path.join(BASE_DIR, "input")


# 输出总文件夹
# 所有 output1、output2、output3 都放这里：
# vediotest/output/
OUTPUT_ROOT_DIR = os.path.join(BASE_DIR, "output")


# ============================================================
# 3. 创建基础目录
# ============================================================

def prepare_project_dirs():
    """
    创建项目所需的基础文件夹。

    会确保以下文件夹存在：
    1. input
    2. output
    """
    ensure_dir(INPUT_DIR)
    ensure_dir(OUTPUT_ROOT_DIR)


# ============================================================
# 4. 自动创建 output/output1、output/output2...
# ============================================================

def get_next_output_dir():
    """
    自动创建下一个输出文件夹。

    输出规则：
        第一次运行 -> output/output1
        第二次运行 -> output/output2
        第三次运行 -> output/output3

    注意：
        这里的 output1、output2 不再和 main.py 平级，
        而是统一放在 output 文件夹里面。
    """

    ensure_dir(OUTPUT_ROOT_DIR)

    index = 1

    while True:
        output_dir = os.path.join(OUTPUT_ROOT_DIR, f"output{index}")

        if not os.path.exists(output_dir):
            ensure_dir(output_dir)
            return output_dir

        index += 1