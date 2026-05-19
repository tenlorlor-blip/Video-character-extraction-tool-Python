import os
import numpy as np
from PIL import Image

from .image_ops import pad_to_same_size


def make_gif(images, gif_path, duration=80):
    """
    生成 GIF 预览动画。

    注意：
        GIF 画质天生较差。
        正式游戏素材不建议使用 GIF。
    """
    if not images:
        print("没有图片，无法生成 GIF。")
        return

    images = pad_to_same_size(images)

    images[0].save(
        gif_path,
        save_all=True,
        append_images=images[1:],
        duration=duration,
        loop=0,
        disposal=2
    )

    print(f"GIF 已生成：{gif_path}")


def make_sprite_sheet(images, sprite_path, columns=8):
    """
    生成精灵图。
    """
    if not images:
        print("没有图片，无法生成精灵图。")
        return

    images = pad_to_same_size(images)

    frame_w = images[0].width
    frame_h = images[0].height

    rows = int(np.ceil(len(images) / columns))

    sheet = Image.new(
        "RGBA",
        (frame_w * columns, frame_h * rows),
        (0, 0, 0, 0)
    )

    for index, img in enumerate(images):
        row = index // columns
        col = index % columns

        x = col * frame_w
        y = row * frame_h

        sheet.paste(img, (x, y), img)

    sheet.save(
        sprite_path,
        compress_level=1
    )

    print(f"精灵图已生成：{sprite_path}")
    print(f"单帧尺寸：{frame_w} x {frame_h}")
    print(f"总帧数：{len(images)}")
    print(f"列数：{columns}")
    print(f"行数：{rows}")