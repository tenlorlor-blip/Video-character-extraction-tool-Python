import numpy as np
from PIL import Image


def get_alpha_bbox(pil_img, alpha_threshold=10):
    """
    读取图片透明通道，返回人物的 bbox。

    返回：
        (left, top, right, bottom)

    注意：
        right 和 bottom 是“开区间风格”，便于直接计算宽高。
    """
    if pil_img.mode != "RGBA":
        pil_img = pil_img.convert("RGBA")

    alpha = np.array(pil_img.getchannel("A"))
    ys, xs = np.where(alpha > alpha_threshold)

    if len(xs) == 0 or len(ys) == 0:
        return None

    left = int(xs.min())
    right = int(xs.max()) + 1
    top = int(ys.min())
    bottom = int(ys.max()) + 1

    return left, top, right, bottom


def get_anchor_from_bbox(bbox, mode="bottom_center"):
    """
    根据 bbox 计算锚点。

    mode 可选：
        "bottom_center"  -> 底部中心（推荐）
        "center"         -> 中心点
    """
    left, top, right, bottom = bbox

    if mode == "center":
        x = (left + right) / 2
        y = (top + bottom) / 2
        return x, y

    # 默认：底部中心
    x = (left + right) / 2
    y = bottom
    return x, y


def stabilize_images(
    images,
    padding=40,
    alpha_threshold=10,
    anchor_mode="bottom_center",
    ref_strategy="median"
):
    """
    对一组 RGBA 图片进行“锚点对齐”，减少人物抖动。

    参数：
        images:
            PIL 图片列表

        padding:
            统一画布四周额外留白

        alpha_threshold:
            alpha 判定阈值

        anchor_mode:
            "bottom_center" 或 "center"

        ref_strategy:
            "median" 或 "mean"
            推荐 median，更稳，抗异常帧

    返回：
        stabilized_images:
            对齐后的 PIL 图片列表
    """
    if not images:
        return []

    # 1. 计算每一帧 bbox 和 anchor
    frame_data = []

    for img in images:
        if img.mode != "RGBA":
            img = img.convert("RGBA")

        bbox = get_alpha_bbox(img, alpha_threshold=alpha_threshold)

        if bbox is None:
            frame_data.append({
                "image": img,
                "bbox": None,
                "anchor": None
            })
            continue

        anchor = get_anchor_from_bbox(bbox, mode=anchor_mode)

        frame_data.append({
            "image": img,
            "bbox": bbox,
            "anchor": anchor
        })

    valid_items = [item for item in frame_data if item["bbox"] is not None]

    if not valid_items:
        return images

    # 2. 计算全局参考锚点
    anchor_xs = np.array([item["anchor"][0] for item in valid_items], dtype=float)
    anchor_ys = np.array([item["anchor"][1] for item in valid_items], dtype=float)

    if ref_strategy == "mean":
        ref_x = float(anchor_xs.mean())
        ref_y = float(anchor_ys.mean())
    else:
        # 推荐 median
        ref_x = float(np.median(anchor_xs))
        ref_y = float(np.median(anchor_ys))

    # 3. 计算全局画布需要多大
    #    要保证每一帧在“锚点对齐”后都能完整放下
    max_left_extent = 0
    max_right_extent = 0
    max_top_extent = 0
    max_bottom_extent = 0

    for item in valid_items:
        left, top, right, bottom = item["bbox"]
        anchor_x, anchor_y = item["anchor"]

        left_extent = anchor_x - left
        right_extent = right - anchor_x
        top_extent = anchor_y - top
        bottom_extent = bottom - anchor_y

        max_left_extent = max(max_left_extent, left_extent)
        max_right_extent = max(max_right_extent, right_extent)
        max_top_extent = max(max_top_extent, top_extent)
        max_bottom_extent = max(max_bottom_extent, bottom_extent)

    canvas_w = int(np.ceil(max_left_extent + max_right_extent + padding * 2))
    canvas_h = int(np.ceil(max_top_extent + max_bottom_extent + padding * 2))

    # 统一参考锚点在画布中的位置
    canvas_anchor_x = int(np.ceil(max_left_extent + padding))
    canvas_anchor_y = int(np.ceil(max_top_extent + padding))

    # 4. 把每一帧贴到统一画布上
    stabilized_images = []

    for item in frame_data:
        img = item["image"]

        canvas = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))

        if item["bbox"] is None:
            stabilized_images.append(canvas)
            continue

        anchor_x, anchor_y = item["anchor"]

        paste_x = int(round(canvas_anchor_x - anchor_x))
        paste_y = int(round(canvas_anchor_y - anchor_y))

        canvas.paste(img, (paste_x, paste_y), img)
        stabilized_images.append(canvas)

    return stabilized_images