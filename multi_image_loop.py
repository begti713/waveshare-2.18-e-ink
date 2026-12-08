import time
import random
import framebuf
import epaper213v4

DST_W = 250
DST_H = 122
DISPLAY_SECONDS = 10
FULL_CLEAR_EVERY = 15  # Full init + Clear every N frames to reduce ghosting

IMAGE_FILES = [
    "image001.pbm",
    "image002.pbm",
    "image003.pbm",
    "image004.pbm",
    "image005.pbm",
    "image006.pbm",
    "image007.pbm",
    "image008.pbm",
    "image009.pbm",
    "image010.pbm",
]


def load_stretched_fb(filename, flip_v=False, invert=True):
    with open(filename, "rb") as f:
        header = f.readline().strip()
        assert header == b"P4", "{0} is not a P4 PBM".format(filename)
        line = f.readline()
        while line.startswith(b"#"):
            line = f.readline()
        w_str, h_str = line.strip().split()
        src_w = int(w_str)
        src_h = int(h_str)
        src_data = bytearray(f.read())

    if invert:
        src_data = bytearray(~b & 0xFF for b in src_data)

    src_stride = (src_w + 7) // 8
    out_buf = bytearray(((DST_W + 7) // 8) * DST_H)
    out_fb = framebuf.FrameBuffer(out_buf, DST_W, DST_H, framebuf.MONO_HLSB)

    for y in range(DST_H):
        src_y = (DST_H - 1 - y) if flip_v else y
        sy = (src_y * src_h) // DST_H
        row_offset = sy * src_stride
        for x in range(DST_W):
            sx = (x * src_w) // DST_W
            byte_val = src_data[row_offset + (sx >> 3)]
            bit_mask = 0x80 >> (sx & 7)
            color = 1 if (byte_val & bit_mask) else 0
            out_fb.pixel(x, y, color)

    # Keep a reference to out_buf alongside out_fb so GC doesn't free it
    return out_fb, out_buf


epd = epaper213v4.EPD_2in13_V4_Landscape()
epd.init()
epd.Clear()

# Pre-load & stretch all 10 frames once before starting the loop
frames = []
for fname in IMAGE_FILES:
    try:
        frames.append(load_stretched_fb(fname, flip_v=False, invert=True))
    except OSError:
        print("Missing file, skipping:", fname)

if not frames:
    raise RuntimeError("No PBM images found on the Pico.")

last_idx = -1
cycle_count = 0

while True:
    frame_start = time.ticks_ms()

    # Periodic full clear to keep contrast crisp over long runs
    if FULL_CLEAR_EVERY and cycle_count > 0 and (cycle_count % FULL_CLEAR_EVERY == 0):
        epd.init()
        epd.Clear()

    # Pick a random frame, avoiding immediate repeats when more than 1 image is loaded
    if len(frames) > 1:
        idx = random.randrange(len(frames))
        while idx == last_idx:
            idx = random.randrange(len(frames))
    else:
        idx = 0
    last_idx = idx

    frame_fb, _ = frames[idx]
    epd.fill(0xFF)
    epd.blit(frame_fb, 0, 0)
    epd.display(epd.buffer)

    cycle_count += 1

    # Account for refresh time so each image stays up for ~10 seconds total
    elapsed_s = time.ticks_diff(time.ticks_ms(), frame_start) / 1000
    remaining_s = max(0.1, DISPLAY_SECONDS - elapsed_s)
    time.sleep(remaining_s)
