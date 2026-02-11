import time
import os

def play_video_in_comment(text_dir, output_file="viewer.py", fps=30):
    """
    按帧率将文本帧覆写到 viewer.py 的 docstring 以进行展示。
    """
    frame_files = sorted([f for f in os.listdir(text_dir) if f.endswith('.txt')], key=lambda x: int(os.path.splitext(x)[0]))
    
    frame_duration = 1.0 / fps
    
    print(f"Playing video from {text_dir} to {output_file} at {fps} FPS...")
    
    try:
        start_time = time.time()
        for i, frame_file in enumerate(frame_files):
            frame_path = os.path.join(text_dir, frame_file)
            
            with open(frame_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            # 构造包含 docstring 的 Python 文件内容
            py_content = f'''def fibonacci(n):
    """
{content}
    """
    if n <= 0:
        return []
    elif n == 1:
        return [0]
    elif n == 2:
        return [0, 1]
    else:
        fib = [0, 1]
        for i in range(2, n):
            fib.append(fib[-1] + fib[-2])
        return fib

if __name__ == "__main__":
    print(fibonacci(10))
'''
                
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(py_content)
                
            # 控制帧率
            target_time = start_time + (i + 1) * frame_duration
            current_time = time.time()
            sleep_time = target_time - current_time
            
            if sleep_time > 0:
                time.sleep(sleep_time)
                
    except KeyboardInterrupt:
        print("\nPlayback stopped by user.")

if __name__ == "__main__":
    text_dir = "temp/text"
    output_file = "viewer.py"
    fps = 30 # 假设原始视频是 30 FPS，可以根据实际情况调整
    
    if not os.path.exists(text_dir):
         print(f"Error: Text directory {text_dir} does not exist.")
    else:
        play_video_in_comment(text_dir, output_file, fps)
