"""
rembg_engine.py

专门负责 rembg 抠图。
以后 GPU、CPU、模型切换、边缘优化都主要改这里。
"""

REMBG_SESSION = None
REMBG_MODEL_NAME = None


def remove_background(
    pil_img,
    model_name="u2net",
    alpha_matting=False,
    alpha_matting_foreground_threshold=240,
    alpha_matting_background_threshold=10,
    alpha_matting_erode_size=10
):
    """
    使用 rembg 抠图。

    model_name:
        抠图模型名称。

    alpha_matting:
        是否启用边缘融合。
        True 时边缘通常更自然，但速度更慢。

    alpha_matting_foreground_threshold:
        前景阈值。

    alpha_matting_background_threshold:
        背景阈值。

    alpha_matting_erode_size:
        边缘处理范围。
    """

    global REMBG_SESSION
    global REMBG_MODEL_NAME

    from rembg import remove, new_session

    if REMBG_SESSION is None or REMBG_MODEL_NAME != model_name:
        print(f"正在初始化 rembg 模型：{model_name}")
        print("第一次会比较慢，后面会复用模型。")

        REMBG_SESSION = new_session(model_name)
        REMBG_MODEL_NAME = model_name

    result = remove(
        pil_img,
        session=REMBG_SESSION,
        alpha_matting=alpha_matting,
        alpha_matting_foreground_threshold=alpha_matting_foreground_threshold,
        alpha_matting_background_threshold=alpha_matting_background_threshold,
        alpha_matting_erode_size=alpha_matting_erode_size
    )

    return result


def print_rembg_providers(model_name="u2net"):
    """
    检查 rembg 当前使用 CPU 还是 GPU。
    """

    from rembg import new_session

    session = new_session(model_name)

    print("当前 ONNX Runtime Providers：")
    print(session.inner_session.get_providers())