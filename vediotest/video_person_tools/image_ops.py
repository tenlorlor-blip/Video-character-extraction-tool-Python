import cv2
import numpy as np
from PIL import Image, ImageFilter


def resize_keep_aspect(frame, height=None, width=None):
    """
    保持比例缩放视频帧。

    放大：
        使用 INTER_CUBIC，画质较好。

    缩小：
        使用 INTER_AREA，抗锯齿较好。
    """
    h, w = frame.shape[:2]

    if height is None and width is None:
        return frame

    if height is not None:
        scale = height / h
        new_w = int(w * scale)

        method = cv2.INTER_CUBIC if scale > 1 else cv2.INTER_AREA

        return cv2.resize(
            frame,
            (new_w, height),
            interpolation=method
        )

    if width is not None:
        scale = width / w
        new_h = int(h * scale)

        method = cv2.INTER_CUBIC if scale > 1 else cv2.INTER_AREA

        return cv2.resize(
            frame,
            (width, new_h),
            interpolation=method
        )


def crop_by_alpha(pil_img, padding=20):
    """
    根据透明通道裁剪人物区域。

    只有抠图后才有意义。
    """
    if pil_img.mode != "RGBA":
        pil_img = pil_img.convert("RGBA")

    alpha = np.array(pil_img.getchannel("A"))

    ys, xs = np.where(alpha > 10)

    if len(xs) == 0 or len(ys) == 0:
        return pil_img

    left = max(xs.min() - padding, 0)
    right = min(xs.max() + padding, pil_img.width)
    top = max(ys.min() - padding, 0)
    bottom = min(ys.max() + padding, pil_img.height)

    return pil_img.crop((left, top, right, bottom))


def sharpen_image(pil_img, times=1):
    """
    图片锐化。

    times = 0:
        不锐化。

    times = 1:
        轻微锐化，推荐。

    times = 2:
        更锐，但边缘可能发假。
    """
    if times <= 0:
        return pil_img

    for _ in range(times):
        pil_img = pil_img.filter(ImageFilter.SHARPEN)

    return pil_img


def put_on_canvas(pil_img, canvas_width=None, canvas_height=None):
    """
    把人物图片放到统一透明画布上。

    作用：
        保证每一帧尺寸一致。
        游戏动画不会上下乱跳。

    对齐方式：
        水平居中。
        底部对齐。
    """
    if canvas_width is None or canvas_height is None:
        return pil_img

    if pil_img.mode != "RGBA":
        pil_img = pil_img.convert("RGBA")

    canvas = Image.new(
        "RGBA",
        (canvas_width, canvas_height),
        (0, 0, 0, 0)
    )

    x = (canvas_width - pil_img.width) // 2
    y = canvas_height - pil_img.height

    x = max(x, 0)
    y = max(y, 0)

    canvas.paste(pil_img, (x, y), pil_img)

    return canvas


def pad_to_same_size(images):
    """
    把所有图片补成同样大小。

    用于：
        1. GIF
        2. 精灵图
    """
    if not images:
        return []

    max_w = max(img.width for img in images)
    max_h = max(img.height for img in images)

    result = []

    for img in images:
        if img.mode != "RGBA":
            img = img.convert("RGBA")

        canvas = Image.new(
            "RGBA",
            (max_w, max_h),
            (0, 0, 0, 0)
        )

        x = (max_w - img.width) // 2
        y = max_h - img.height

        canvas.paste(img, (x, y), img)

        result.append(canvas)

    return result