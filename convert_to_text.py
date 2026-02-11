import cv2
import os
import string
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import multiprocessing
from functools import partial


def get_char_brightness(char, font_path="Arial.ttf", font_size=20):
    """
    计算字符的亮度（灰度值）。
    """
    # 创建一个空白图像
    image = Image.new("L", (font_size, font_size), color=0)
    draw = ImageDraw.Draw(image)

    # 加载字体
    try:
        font = ImageFont.truetype(font_path, font_size)
    except IOError:
        font = ImageFont.load_default()

    # 绘制字符
    # 使用 getbbox 获取边界框以居中，这里简化处理，直接画
    draw.text((0, 0), char, font=font, fill=255)

    # 计算平均像素值
    np_image = np.array(image)
    return np.mean(np_image)


def create_char_map(chars, font_path="Arial.ttf", font_size=20):
    """
    创建一个字符映射表，将亮度映射到字符。
    """
    char_brightness = []
    for char in chars:
        brightness = get_char_brightness(char, font_path, font_size)
        char_brightness.append((brightness, char))

    # 按亮度排序
    char_brightness.sort(key=lambda x: x[0])

    # 归一化亮度到 0-255
    min_b = char_brightness[0][0]
    max_b = char_brightness[-1][0]

    if max_b == min_b:
        return [char_brightness[0][1] for _ in range(256)]

    mapping = []
    # 简单的映射：将 0-255 范围均匀分配给排序后的字符
    # 或者，根据字符的实际亮度进行更精确的映射
    # 这里使用简单的均匀映射策略
    return [c[1] for c in char_brightness]


def map_pixel_to_char(pixel_value, sorted_chars):
    """
    将像素值映射到字符。
    """
    # 像素值是 0-255
    # 字符列表长度为 N
    # 索引 = pixel_value / 255 * (N - 1)
    num_chars = len(sorted_chars)
    index = int(pixel_value / 255 * (num_chars - 1))
    return sorted_chars[index]


def process_frame(frame_file, frames_dir, output_dir, sorted_chars, width, height):
    """
    Worker function to process a single frame.
    """
    frame_path = os.path.join(frames_dir, frame_file)
    img = cv2.imread(frame_path, cv2.IMREAD_GRAYSCALE)

    if img is None:
        return frame_file, False

    # 调整大小
    h, w = img.shape
    # height is pre-calculated or None
    if height is None:
        # 保持纵横比，但在终端中字符通常比像素高，所以高度需要适当压缩
        # 假设字符高宽比为 2:1，则高度缩放因子应为 0.5 * (width / w)
        aspect_ratio = h / w
        height = int(width * aspect_ratio * 0.5)

    resized_img = cv2.resize(img, (width, height))

    # 转换为文本
    text_lines = []
    for row in resized_img:
        line = "".join([map_pixel_to_char(pixel, sorted_chars) for pixel in row])
        text_lines.append(line)

    output_text = "\n".join(text_lines)

    # 写入文件
    frame_name = os.path.splitext(frame_file)[0]
    output_path = os.path.join(output_dir, f"{frame_name}.txt")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(output_text)

    return frame_file, True


def frames_to_text(frames_dir, output_dir, chars, width=80, height=None):
    """
    将帧转换为文本（使用多进程）。
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 生成字符亮度映射
    sorted_chars = create_char_map(chars)
    # print(f"Sorted chars by brightness: {''.join(sorted_chars)}")

    frame_files = sorted(
        [f for f in os.listdir(frames_dir) if f.endswith(".png")],
        key=lambda x: int(os.path.splitext(x)[0]),
    )

    print(
        f"Processing {len(frame_files)} frames with {multiprocessing.cpu_count()} processes..."
    )

    # Calculate height once if it's None, based on the first frame
    if height is None and frame_files:
        first_frame_path = os.path.join(frames_dir, frame_files[0])
        img = cv2.imread(first_frame_path, cv2.IMREAD_GRAYSCALE)
        if img is not None:
            h, w = img.shape
            aspect_ratio = h / w
            height = int(width * aspect_ratio * 0.5)

    # Use multiprocessing Pool
    pool = multiprocessing.Pool()

    # Partial function with fixed arguments
    worker = partial(
        process_frame,
        frames_dir=frames_dir,
        output_dir=output_dir,
        sorted_chars=sorted_chars,
        width=width,
        height=height,
    )

    # Map the worker function to the frame files
    # Using imap_unordered for potentially better responsiveness/performance if order doesn't matter for processing
    # but we want to track progress.
    total_frames = len(frame_files)
    processed_count = 0

    for _ in pool.imap_unordered(worker, frame_files):
        processed_count += 1
        if processed_count % 100 == 0:
            print(f"Processed {processed_count}/{total_frames} frames...")

    pool.close()
    pool.join()

    print(f"Done! Text frames saved to {output_dir}")


if __name__ == "__main__":
    # 预设字符集
    chars = string.ascii_letters + string.digits + string.punctuation

    frames_dir = "temp/frames"
    output_dir = "temp/text"

    # 检查帧目录是否存在
    if not os.path.exists(frames_dir):
        print(f"Error: Frames directory {frames_dir} does not exist.")
    else:
        # Protect entry point for multiprocessing
        multiprocessing.freeze_support()
        frames_to_text(frames_dir, output_dir, chars, width=80)
