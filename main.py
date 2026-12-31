import cv2
import numpy as np

def _make_demo_frame(t: int, w: int = 640, h: int = 480) -> np.ndarray:
    """Generate a rich animated synthetic test scene (no webcam needed)."""
    y, x = np.mgrid[0:h, 0:w]
    bg = np.zeros((h, w, 3), dtype=np.uint8)
    bg[:, :, 0] = np.clip(30 + 60 * np.sin(x * 0.01 + t * 0.05), 0, 255)
    bg[:, :, 1] = np.clip(45 + 70 * np.cos(y * 0.012 - t * 0.03), 0, 255)
    bg[:, :, 2] = np.clip(70 + 80 * np.sin((x + y) * 0.008 + t * 0.04), 0, 255)
    cx = int(w * 0.5 + np.sin(t * 0.12) * 140)
    cy = int(h * 0.5 + np.cos(t * 0.09) * 80)
    cv2.circle(bg, (cx, cy), 65, (25, 220, 255), -1)
    cv2.circle(bg, (cx, cy), 40, (255, 100, 30), -1)
    cv2.rectangle(bg, (60, 80), (190, 210), (40, 200, 40), -1)
    cv2.rectangle(bg, (w - 200, h - 180), (w - 60, h - 60), (220, 50, 180), -1)
    return bg


def _open_source(args):
    import os
    if args.demo:
        return None, None
    if args.input:
        if not os.path.exists(args.input):
            raise FileNotFoundError(f"Input path not found: {args.input}")
        img = cv2.imread(args.input)
        if img is not None:
            return None, img
        cap = cv2.VideoCapture(args.input)
        if not cap.isOpened():
            raise RuntimeError(f"Failed to open video input: {args.input}")
        return cap, None
    cap = cv2.VideoCapture(args.camera)
    return cap, None


def _run_loop(args, title: str, process_fn, key_fn=None):
    cap, static_img = _open_source(args)
    frame_idx = 0
    last_out = None
    is_full = bool(getattr(args, "fullscreen", False))
    if not args.headless:
        cv2.namedWindow(title, cv2.WINDOW_NORMAL)
        if is_full:
            cv2.setWindowProperty(title, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    try:
        while True:
            if static_img is not None:
                frame = static_img.copy()
            elif cap is not None and cap.isOpened():
                ok, frame = cap.read()
                if not ok:
                    break
            else:
                frame = _make_demo_frame(frame_idx)

            out = process_fn(frame, frame_idx)
            last_out = out
            frame_idx += 1

            if args.save_frame and frame_idx >= args.max_frames:
                cv2.imwrite(args.save_frame, out)
                break
            if args.max_frames and frame_idx >= args.max_frames:
                break
            if not args.headless:
                cv2.imshow(title, out)
                key = cv2.waitKey(1 if static_img is None else 30) & 0xFF
                if key in (ord("q"), 27):
                    break
                if key == ord("f"):
                    is_full = not is_full
                    cv2.setWindowProperty(
                        title,
                        cv2.WND_PROP_FULLSCREEN,
                        cv2.WINDOW_FULLSCREEN if is_full else cv2.WINDOW_NORMAL,
                    )
                if key == ord("s"):
                    cv2.imwrite(f"{title.lower().replace(' ', '_')}_{frame_idx}.png", out)
                if key_fn is not None:
                    key_fn(key)
    finally:
        if cap is not None:
            cap.release()
        if not args.headless:
            cv2.destroyAllWindows()
    if args.save_frame and last_out is not None and frame_idx < args.max_frames:
        cv2.imwrite(args.save_frame, last_out)


def _base_parser(desc: str):
    import argparse
    p = argparse.ArgumentParser(description=desc)
    p.add_argument("--camera", type=int, default=0, help="Webcam index")
    p.add_argument("--input", type=str, default=None, help="Path to image or video")
    p.add_argument("--demo", action="store_true", help="Run built-in synthetic demo")
    p.add_argument("--headless", action="store_true", help="Disable GUI window")
    p.add_argument("--max-frames", type=int, default=0, help="Stop after N frames (0=unlimited)")
    p.add_argument("--save-frame", type=str, default=None, help="Save final frame to PNG")
    p.add_argument("--fullscreen", action="store_true", help="Open display window in fullscreen")
    return p


def main():
    args = _base_parser("Tilt-shift miniature toy-world effect").parse_args()
    state = {"center": 0.5}

    def process(frame, idx):
        h, w = frame.shape[:2]
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.38, 0, 255)
        vivid = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
        blur = cv2.GaussianBlur(vivid, (25, 25), 0)
        ys = np.linspace(0, 1, h, dtype=np.float32)[:, None]
        dist = np.abs(ys - state["center"])
        alpha = np.clip((dist - 0.14) / 0.22, 0, 1)[..., None]
        out = (vivid.astype(np.float32) * (1 - alpha) + blur.astype(np.float32) * alpha).astype(np.uint8)
        cv2.putText(out, f"TILT-SHIFT  focus={state['center']:.2f}  [w/s] move",
                    (12, h - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
        return out

    def on_key(k):
        if k == ord("w"):
            state["center"] = max(0.15, state["center"] - 0.05)
        elif k == ord("s"):
            state["center"] = min(0.85, state["center"] + 0.05)

    _run_loop(args, "CV Tilt Shift Miniature", process, on_key)

if __name__ == "__main__":
    main()
