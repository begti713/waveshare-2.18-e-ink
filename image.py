import time
import framebuf
import epaper213v4

DST_W = 250
DST_H = 122

epd = epaper213v4.EPD_2in13_V4_Landscape()
epd.init()
epd.Clear()

with open("test-screen.pbm", "rb") as f:
    assert f.readline().strip() == b"P4"
    line = f.readline()
    while line.startswith(b"#"):
        line = f.readline()
    w_str, h_str = line.strip().split()
    src_w = int(w_str)
    src_h = int(h_str)
    src_data = bytearray(f.read())

# PBM: 1 = black, 0 = white -> invert for e-paper (0 = black, 1 = white)
src_data = bytearray(~b & 0xFF for b in src_data)

src_stride = (src_w + 7) // 8
stretched_buf = bytearray(((DST_W + 7) // 8) * DST_H)
stretched_fb = framebuf.FrameBuffer(stretched_buf, DST_W, DST_H, framebuf.MONO_HLSB)

for y in range(DST_H):
    sy = (y * src_h) // DST_H
    row_offset = sy * src_stride
    for x in range(DST_W):
        sx = (x * src_w) // DST_W
        byte_val = src_data[row_offset + (sx >> 3)]
        bit_mask = 0x80 >> (sx & 7)
        color = 1 if (byte_val & bit_mask) else 0
        stretched_fb.pixel(x, y, color)

epd.fill(0xFF)
epd.blit(stretched_fb, 0, 0)
epd.display(epd.buffer)
time.sleep(2)
epd.sleep()
