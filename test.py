import time
import epaper213v4

epd = epaper213v4.EPD_2in13_V4_Landscape()
epd.init()
epd.Clear()

# Draw directly on epd (which subclasses FrameBuffer)
epd.fill(0xFF)
epd.rect(8, 8, epaper213v4.EPD_WIDTH - 16, epaper213v4.EPD_HEIGHT - 16, 0x00)
epd.text("2.13 V4 ALIVE!", 22, 28, 0x00)
epd.text("Pico H + E-Ink", 22, 48, 0x00)

# Push buffer to display
if hasattr(epd, "buffer"):
    epd.display(epd.buffer)
else:
    buf = bytearray(((epaper213v4.EPD_WIDTH + 7) // 8) * epaper213v4.EPD_HEIGHT)
    epd.display(buf)

time.sleep(2)
epd.sleep()
 