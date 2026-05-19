import os
import cv2
import numpy as np
from PIL import Image
from tqdm import tqdm

from .io_utils import ensure_dir
from .image_ops import (
    resize_keep_aspect,
    crop_by_alpha,
    sharpen_image,
    put_on_canvas
)
from .rembg_engine import remove_background

from .video_tools_report import (
    get_video_info,
    estimate_extract_frames,
    print_video_report,
    print_process_report,
    start_timer,
    print_time_report
)

from .alignment_ops import stabilize_images


def extract_person_frames(
    video_path,
    frames_dir,
    step=2,
    height=512,
    width=None,
    start=0,
    end=None,
    remove_bg=True,
    rembg_model="u2net",
    alpha_matting=False,
    alpha_matting_foreground_threshold=240,
    alpha_matting_background_threshold=10,
    alpha_matting_erode_size=10,
    crop=True,
    padding=20,
    sharpen=1,
    canvas_width=None,
    canvas_height=None,
    max_frames=None,
    png_compress_level=1
):
    """
    从视频中提取人物 PNG 序列帧。

    核心流程：
    1. 读取视频帧
    2. 可选 rembg 抠图
    3. 可选缩放、裁剪、锐化
    4. 先把所有帧放入 images 列表
    5. 统一执行锚点对齐，减少人物抖动
    6. 最后统一保存 PNG
    """

    ensure_dir(frames_dir)

    # ============================================================
    # 1. 开始计时 + 打印视频报告
    # ============================================================

    timer = start_timer()

    video_info = get_video_info(video_path)

    estimated_frames = estimate_extract_frames(
        video_info=video_info,
        start=start,
        end=end,
        step=step,
        max_frames=max_frames
    )

    print_video_report(video_info)

    print_process_report(
        start=start,
        end=end,
        step=step,
        height=height,
        width=width,
        remove_bg=remove_bg,
        rembg_model=rembg_model,
        crop=crop,
        padding=padding,
        sharpen=sharpen,
        max_frames=max_frames,
        estimated_frames=estimated_frames
    )

    # ============================================================
    # 2. 打开视频
    # ============================================================

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        raise RuntimeError(f"无法打开视频：{video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if fps <= 0:
        raise RuntimeError("无法读取视频 FPS，视频文件可能有问题。")

    start_frame = int(start * fps)
    end_frame = total_frames if end is None else min(int(end * fps), total_frames)

    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)

    images = []
    current_frame = start_frame
    saved_count = 0

    print()
    print("========== 视频信息 ==========")
    print(f"视频路径：{video_path}")
    print(f"FPS：{fps:.2f}")
    print(f"总帧数：{total_frames}")
    print(f"开始帧：{start_frame}")
    print(f"结束帧：{end_frame}")
    print(f"step：{step}")
    print(f"height：{height}")
    print(f"remove_bg：{remove_bg}")
    print(f"rembg_model：{rembg_model}")
    print("==============================")

    total_to_process = max(1, (end_frame - start_frame) // step)

    # ============================================================
    # 3. 提取帧，但暂时不保存 PNG
    # ============================================================

    with tqdm(total=total_to_process, desc="正在提取人物帧") as bar:
        while current_frame < end_frame:
            success, frame = cap.read()

            if not success:
                break

            if (current_frame - start_frame) % step == 0:
                # ------------------------------------------------
                # 1. OpenCV BGR 转 RGB
                # ------------------------------------------------
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                # ------------------------------------------------
                # 2. 转为 PIL RGBA
                # ------------------------------------------------
                img = Image.fromarray(rgb).convert("RGBA")

                # ------------------------------------------------
                # 3. 可选 rembg 抠图
                # ------------------------------------------------
                if remove_bg:
                    img = remove_background(
                        img,
                        model_name=rembg_model,
                        alpha_matting=alpha_matting,
                        alpha_matting_foreground_threshold=alpha_matting_foreground_threshold,
                        alpha_matting_background_threshold=alpha_matting_background_threshold,
                        alpha_matting_erode_size=alpha_matting_erode_size
                    )

                # ------------------------------------------------
                # 4. 抠图后再缩放
                # ------------------------------------------------
                if height is not None or width is not None:
                    img_np = cv2.cvtColor(np.array(img), cv2.COLOR_RGBA2BGRA)

                    img_np = resize_keep_aspect(
                        img_np,
                        height=height,
                        width=width
                    )

                    img = Image.fromarray(
                        cv2.cvtColor(img_np, cv2.COLOR_BGRA2RGBA)
                    ).convert("RGBA")

                # ------------------------------------------------
                # 5. 可选透明区域裁剪
                # ------------------------------------------------
                if remove_bg and crop:
                    img = crop_by_alpha(
                        img,
                        padding=padding
                    )

                # ------------------------------------------------
                # 6. 可选锐化
                # ------------------------------------------------
                img = sharpen_image(
                    img,
                    times=sharpen
                )

                # ------------------------------------------------
                # 7. 可选固定画布
                # ------------------------------------------------
                # 注意：
                # 如果你想使用自动锚点对齐，建议先保持：
                # CANVAS_WIDTH = None
                # CANVAS_HEIGHT = None
                #
                # 因为固定画布和自动对齐都在处理位置，
                # 两者同时开，可能效果不直观。
                img = put_on_canvas(
                    img,
                    canvas_width=canvas_width,
                    canvas_height=canvas_height
                )

                # ------------------------------------------------
                # 8. 暂时只放进列表，不立刻保存
                # ------------------------------------------------
                images.append(img)

                saved_count += 1
                bar.update(1)

                if max_frames is not None and saved_count >= max_frames:
                    break

            current_frame += 1

    cap.release()

    # ============================================================
    # 4. 统一锚点对齐，减少人物抖动
    # ============================================================

    if remove_bg and images:
        print()
        print("正在执行人物锚点对齐，减少帧间抖动...")

        images = stabilize_images(
            images,
            padding=padding,
            alpha_threshold=10,
            anchor_mode="bottom_center",
            ref_strategy="median"
        )

        print("人物锚点对齐完成。")

    # ============================================================
    # 5. 统一保存 PNG
    # ============================================================

    print()
    print("正在保存 PNG 序列帧...")

    for index, img in enumerate(images):
        filename = f"frame_{index:04d}.png"
        save_path = os.path.join(frames_dir, filename)

        img.save(
            save_path,
            compress_level=png_compress_level
        )

    print(f"已保存 {len(images)} 张 PNG。")

    # ============================================================
    # 6. 打印耗时报告
    # ============================================================

    print_time_report(
        start_time=timer,
        processed_frames=len(images)
    )

    return images