"""Mock-up of the cover: background + the Word text at its frame positions (not a Word render).
Usage: python preview-cover.py <cover-bg.jpg> <out.png> <fonts dir with THSarabun*.ttf>/"""
import sys
from PIL import Image, ImageDraw, ImageFont, features
F = "C:/Windows/Fonts/"
px = lambda tw: round(tw * 300 / 1440)
pt = lambda p: round(p * 300 / 72)
img = Image.open(sys.argv[1]).convert("RGB"); d = ImageDraw.Draw(img)
lay = ImageFont.Layout.RAQM if features.check("raqm") else ImageFont.Layout.BASIC
fu = lambda name, size: ImageFont.truetype(sys.argv[3] + name, pt(size), layout_engine=lay)
f = lambda name, size: ImageFont.truetype(F + name, pt(size), layout_engine=lay)
d.text((px(1080), px(10464)), "DOCKXI DOCUMENT SERIES  ·  DOCKXI-SRS", font=f("consola.ttf", 9.5), fill=(74,74,76))
d.text((px(9240 + 960), px(922 + 288)), "v1.0.0", font=f("consola.ttf", 10), fill="white", anchor="mm")
d.text((px(1080), px(10800)), "เอกสารข้อกำหนดผลิตภัณฑ์", font=fu("THSarabun Bold.ttf", 52), fill=(28,28,30))
d.text((px(1080), px(11900)), "Software Requirements Specification", font=fu("THSarabun.ttf", 22), fill=(74,74,76))
desc = ["Dock ลอยสำหรับ Windows ปักหมุดแอป โฟลเดอร์ และไฟล์ไว้ที่ขอบจอ เปิดได้ในคลิกเดียว",
        "แล้วหดเหลือแถบเล็กเมื่อไม่ได้ใช้"]
for i, line in enumerate(desc):
    d.text((px(1080), px(12700 + i * 470)), line, font=fu("THSarabun.ttf", 19), fill=(58,58,58))
d.text((px(1080), px(14496)), "DOCKXI-SRS   ·   2026-06-21   ·   Windows 10/11   ·   WPF   ·   .NET 8   ·   MIT", font=f("consola.ttf", 9), fill=(74,74,76))
img.resize((1275, 1650), Image.LANCZOS).save(sys.argv[2])
print("raqm", features.check("raqm"))
