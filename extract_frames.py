import cv2
import os
import threading
import queue

def writer_worker(q):
    while True:
        item = q.get()
        if item is None:
            break
        output_file, frame = item
        cv2.imwrite(output_file, frame)
        q.task_done()

def extract_frames(video_path: str, output_dir: str, num_threads=4):
    """
    Extract frames from a video file and save them as images using multiple threads.
    
    Args:
        video_path (str): Path to the source video file.
        output_dir (str): Directory to save the extracted frames.
        num_threads (int): Number of writer threads to use.
    """
    # 确保输出目录存在
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Created directory: {output_dir}")
        
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print(f"Error: Could not open video file {video_path}")
        return

    # Create a queue for frames to be written
    # Limit the queue size to avoid consuming too much memory if writing is slow
    frame_queue = queue.Queue(maxsize=100)
    threads = []

    # Start worker threads
    for _ in range(num_threads):
        t = threading.Thread(target=writer_worker, args=(frame_queue,))
        t.start()
        threads.append(t)

    frame_count = 1
    print(f"Starting frame extraction with {num_threads} writer threads...")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        output_file = os.path.join(output_dir, f"{frame_count}.png")
        
        # Put the frame into the queue. This might block if the queue is full.
        frame_queue.put((output_file, frame))
        
        if frame_count % 100 == 0:
            print(f"Read {frame_count} frames...")
            
        frame_count += 1
        
    cap.release()
    print("Finished reading frames. Waiting for writers to finish...")

    # Signal threads to stop
    for _ in range(num_threads):
        frame_queue.put(None)

    # Wait for all threads to finish
    for t in threads:
        t.join()

    print(f"Done! Extracted {frame_count - 1} frames to {output_dir}")

if __name__ == "__main__":
    video_path = "assets/bad_apple.mp4"
    output_dir = "temp/frames"
    extract_frames(video_path, output_dir)
