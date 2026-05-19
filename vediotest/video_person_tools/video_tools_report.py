"""
video_tools_report.py

视频信息与处理报告模块。

这个模块不负责抠图、不负责缩放、不负责保存图片。
它只负责：
1. 读取视频基础信息
2. 打印处理参数
3. 估算提取帧数
4. 统计处理耗时
"""

import time
import cv2


def get_video_info(video_path):
    """
    读取视频基础信息。

    返回一个字典，包含：
    width: 视频宽度
    height: 视频高度
    fps: 视频帧率
    total_frames: 视频总帧数
    duration: 视频时长，单位秒
    """

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        raise RuntimeError(f"无法打开视频：{video_path}")

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    duration = total_frames / fps if fps > 0 else 0

    cap.release()

    return {
        "video_path": video_path,
        "width": width,
        "height": height,
        "fps": fps,
        "total_frames": total_frames,
        "duration": duration
    }


def estimate_extract_frames(video_info, start=0, end=None, step=1, max_frames=None):
    """
    估算本次会提取多少帧。

    start:
        开始时间，单位秒。

    end:
        结束时间，单位秒。
        None 表示到视频结尾。

    step:
        每隔几帧提取一帧。

    max_frames:
        最多提取多少帧。
    """

    fps = video_info["fps"]
    total_frames = video_info["total_frames"]

    if fps <= 0:
        return 0

    start_frame = int(start * fps)

    if end is None:
        end_frame = total_frames
    else:
        end_frame = min(int(end * fps), total_frames)

    frame_range = max(0, end_frame - start_frame)

    estimated = frame_range // step

    if frame_range % step != 0:
        estimated += 1

    if max_frames is not None:
        estimated = min(estimated, max_frames)

    return estimated


def print_video_report(video_info):
    """
    打印视频基础信息。
    """

    print()
    print("========== 视频基础信息 ==========")
    print(f"视频路径：{video_info['video_path']}")
    print(f"视频真实分辨率：{video_info['width']} x {video_info['height']}")
    print(f"视频 FPS：{video_info['fps']:.2f}")
    print(f"视频总帧数：{video_info['total_frames']}")
    print(f"视频时长：{video_info['duration']:.2f} 秒")
    print("==================================")


def print_process_report(
    start=0,
    end=None,
    step=1,
    height=None,
    width=None,
    remove_bg=True,
    rembg_model="u2net",
    crop=True,
    padding=20,
    sharpen=0,
    max_frames=None,
    estimated_frames=None
):
    """
    打印本次处理参数。
    """

    print()
    print("========== 本次处理参数 ==========")
    print(f"开始时间 START：{start}")
    print(f"结束时间 END：{end}")
    print(f"提取间隔 STEP：{step}")
    print(f"目标整帧高度 HEIGHT：{height}")
    print(f"目标整帧宽度 WIDTH：{width}")
    print(f"是否抠图 REMOVE_BG：{remove_bg}")
    print(f"抠图模型 REMBG_MODEL：{rembg_model}")
    print(f"是否裁剪 CROP：{crop}")
    print(f"裁剪边距 PADDING：{padding}")
    print(f"锐化次数 SHARPEN：{sharpen}")
    print(f"最大提取帧 MAX_FRAMES：{max_frames}")

    if estimated_frames is not None:
        print(f"预计提取帧数：{estimated_frames}")

    print("==================================")


def start_timer():
    """
    开始计时。
    """
    return time.perf_counter()


def print_time_report(start_time, processed_frames=None):
    """
    打印耗时报告。

    processed_frames:
        实际处理帧数。
    """

    elapsed = time.perf_counter() - start_time

    print()
    print("========== 处理耗时报告 ==========")
    print(f"总耗时：{elapsed:.2f} 秒")

    if processed_frames is not None and processed_frames > 0:
        print(f"实际处理帧数：{processed_frames}")
        print(f"平均每帧耗时：{elapsed / processed_frames:.2f} 秒")
        print(f"平均处理速度：{processed_frames / elapsed:.2f} 帧/秒")

    print("==================================")