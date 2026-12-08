import time
import framebuf
import epaper213v4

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
src_fb = framebuf.FrameBuffer(src_data, src_w, src_h, framebuf.MONO_HLSB)

epd.fill(0xFF)
x_offset = max(0, (250 - src_w) // 2)
y_offset = max(0, (122 - src_h) // 2)
epd.blit(src_fb, x_offset, y_offset)

epd.display(epd.buffer)
time.sleep(2)
epd.sleep()