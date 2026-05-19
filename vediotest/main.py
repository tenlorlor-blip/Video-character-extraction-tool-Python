from project_paths import prepare_project_dirs
from batch_processor import process_first_video_only, process_all_videos


def main():
    """
    程序入口。

    运行流程：
    1. 创建 input 文件夹和 output 文件夹
    2. 选择处理模式
    3. 调用 batch_processor.py 执行具体处理
    """

    # 确保 input 和 output 文件夹存在
    prepare_project_dirs()

    # ============================================================
    # 处理模式选择
    # ============================================================

    # 模式 1：只处理 input 文件夹里的第一个 MP4
    # 适合测试参数、测试抠图质量、测试速度
    process_first_video_only()

    # 模式 2：处理 input 文件夹里的全部 MP4
    # 如果要批量处理，把上面一行注释掉，打开下面这一行
    # process_all_videos()


if __name__ == "__main__":
    main()