import os

import config

from project_paths import INPUT_DIR, get_next_output_dir

from video_person_tools import (
    ensure_dir,
    find_mp4_files,
    extract_person_frames,
    make_gif,
    make_sprite_sheet
)


# ============================================================
# 1. 处理单个视频
# ============================================================

def process_one_video(video_path, output_dir):
    """
    处理一个视频的完整流程：

    1. 创建 frames 文件夹
    2. 提取 PNG 序列帧
    3. 按配置决定是否生成 GIF
    4. 按配置决定是否生成精灵图
    """

    video_name = os.path.splitext(os.path.basename(video_path))[0]

    frames_dir = os.path.join(output_dir, "frames")
    gif_path = os.path.join(output_dir, f"{video_name}_preview.gif")
    sprite_path = os.path.join(output_dir, f"{video_name}_sprite.png")

    ensure_dir(frames_dir)

    print()
    print("======================================")
    print(f"正在处理视频：{video_path}")
    print(f"输出文件夹：{output_dir}")
    print("======================================")

    images = extract_person_frames(
        video_path=video_path,
        frames_dir=frames_dir,

        # 视频提取参数
        step=config.STEP,
        height=config.HEIGHT,
        width=config.WIDTH,
        start=config.START,
        end=config.END,
        max_frames=config.MAX_FRAMES,

        # 抠图参数
        remove_bg=config.REMOVE_BG,
        rembg_model=config.REMBG_MODEL,
        alpha_matting=config.REMBG_ALPHA_MATTING,
        alpha_matting_foreground_threshold=config.ALPHA_MATTING_FOREGROUND_THRESHOLD,
        alpha_matting_background_threshold=config.ALPHA_MATTING_BACKGROUND_THRESHOLD,
        alpha_matting_erode_size=config.ALPHA_MATTING_ERODE_SIZE,

        # 图像处理参数
        crop=config.CROP,
        padding=config.PADDING,
        sharpen=config.SHARPEN,
        canvas_width=config.CANVAS_WIDTH,
        canvas_height=config.CANVAS_HEIGHT,

        # PNG 保存参数
        png_compress_level=config.PNG_COMPRESS_LEVEL
    )

    if config.MAKE_GIF:
        make_gif(
            images=images,
            gif_path=gif_path,
            duration=config.GIF_DURATION
        )

    if config.MAKE_SPRITE:
        make_sprite_sheet(
            images=images,
            sprite_path=sprite_path,
            columns=config.COLUMNS
        )

    print()
    print("单个视频处理完成：")
    print(f"PNG序列帧：{frames_dir}")

    if config.MAKE_GIF:
        print(f"GIF预览：{gif_path}")

    if config.MAKE_SPRITE:
        print(f"精灵图：{sprite_path}")


# ============================================================
# 2. 只处理第一个视频
# ============================================================

def process_first_video_only():
    """
    只处理 input 文件夹中的第一个 MP4 视频。
    适合测试参数、测试抠图质量、测试输出效果。
    """

    ensure_dir(INPUT_DIR)

    mp4_files = find_mp4_files(INPUT_DIR)

    if not mp4_files:
        print("没有找到 MP4 视频。")
        print("请把视频放进这个文件夹：")
        print(INPUT_DIR)
        return

    print("找到以下 MP4 视频：")
    for file in mp4_files:
        print(file)

    print()
    print("本次只处理第一个视频：")
    print(mp4_files[0])

    output_dir = get_next_output_dir()

    process_one_video(
        video_path=mp4_files[0],
        output_dir=output_dir
    )

    print()
    print("本次处理完成。")


# ============================================================
# 3. 批量处理全部视频
# ============================================================

def process_all_videos():
    """
    处理 input 文件夹里的所有 MP4 视频。

    输出规则：
        第一个视频 -> output/output1
        第二个视频 -> output/output2
        第三个视频 -> output/output3
    """

    ensure_dir(INPUT_DIR)

    mp4_files = find_mp4_files(INPUT_DIR)

    if not mp4_files:
        print("没有找到 MP4 视频。")
        print("请把视频放进这个文件夹：")
        print(INPUT_DIR)
        return

    print("找到以下 MP4 视频：")
    for file in mp4_files:
        print(file)

    for video_path in mp4_files:
        output_dir = get_next_output_dir()

        process_one_video(
            video_path=video_path,
            output_dir=output_dir
        )

    print()
    print("全部视频处理完成。")