import os


def ensure_dir(path):
    """
    如果文件夹不存在，就自动创建。
    """
    if not os.path.exists(path):
        os.makedirs(path)


def find_mp4_files(input_dir):
    """
    在 input 文件夹中寻找所有 MP4 文件。

    优点：
        不用 glob 同时搜 *.mp4 和 *.MP4。
        避免 Windows 下重复匹配。
    """
    ensure_dir(input_dir)

    mp4_files = []

    for filename in os.listdir(input_dir):
        if filename.lower().endswith(".mp4"):
            full_path = os.path.join(input_dir, filename)
            mp4_files.append(full_path)

    mp4_files.sort()

    return mp4_files