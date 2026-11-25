import os, math
from PIL import Image, ImageDraw

os.makedirs("manual_run/props", exist_ok=True)

# 1. Red Halftone Circle
img = Image.new("RGBA", (500, 500), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)
draw.ellipse([20, 20, 480, 480], fill=(218, 55, 45, 230), outline=(20, 20, 20, 255), width=8)
for x in range(60, 440, 24):
    for y in range(60, 440, 24):
        if (x - 250)**2 + (y - 250)**2 < 200**2:
            draw.ellipse([x-4, y-4, x+4, y+4], fill=(255, 255, 255, 160))
img.save("manual_run/props/red_halftone_circle.png")

# 2. Warning Tape
img = Image.new("RGBA", (550, 140), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)
draw.rectangle([10, 10, 540, 130], fill=(235, 180, 40, 255), outline=(20, 20, 20, 255), width=6)
for i in range(-50, 600, 50):
    draw.polygon([(i, 130), (i+25, 130), (i+65, 10), (i+40, 10)], fill=(20, 20, 20, 255))
img.save("manual_run/props/warning_tape.png")

# 3. Kraft Badge
img = Image.new("RGBA", (450, 160), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)
draw.rectangle([10, 10, 440, 150], fill=(196, 164, 108, 255), outline=(30, 30, 30, 255), width=6)
img.save("manual_run/props/kraft_badge_rule.png")

# 4. Green Cash Stack
img = Image.new("RGBA", (420, 300), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)
for offset_y in [60, 30, 0]:
    draw.rectangle([30, 40 + offset_y, 390, 160 + offset_y], fill=(76, 154, 86, 255), outline=(20, 20, 20, 255), width=5)
img.save("manual_run/props/green_cash_stack.png")

# 5. Arrows
for is_up, name, col in [(True, "green_arrow_up.png", (50, 175, 75, 255)), (False, "red_arrow_down.png", (218, 55, 45, 255))]:
    img = Image.new("RGBA", (240, 360), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    pts = [(120, 20), (220, 160), (160, 160), (160, 340), (80, 340), (80, 160), (20, 160)] if is_up else [(80, 20), (160, 20), (160, 200), (220, 200), (120, 340), (20, 200), (80, 200)]
    draw.polygon(pts, fill=col, outline=(20, 20, 20, 255))
    img.save(f"manual_run/props/{name}")

# 6. Red Anchor
img = Image.new("RGBA", (400, 480), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)
draw.ellipse([150, 20, 250, 120], outline=(20, 20, 20, 255), width=14)
draw.line([(200, 120), (200, 400)], fill=(20, 20, 20, 255), width=18)
draw.arc([40, 220, 360, 460], start=0, end=180, fill=(218, 55, 45, 255), width=24)
img.save("manual_run/props/red_anchor.png")

# 7. Bill Stack
img = Image.new("RGBA", (380, 420), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)
draw.rectangle([20, 20, 360, 400], fill=(245, 245, 240, 255), outline=(30, 30, 30, 255), width=6)
for y in range(80, 360, 40):
    draw.line([(50, y), (330, y)], fill=(180, 50, 50, 220) if y == 80 else (80, 80, 80, 200), width=6)
img.save("manual_run/props/bill_stack_icon.png")

# 8. Wallet
img = Image.new("RGBA", (440, 320), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)
draw.rounded_rectangle([20, 40, 420, 280], radius=25, fill=(130, 75, 45, 255), outline=(20, 20, 20, 255), width=8)
img.save("manual_run/props/empty_wallet.png")

# 9. Wheel / Rat Race
img = Image.new("RGBA", (480, 480), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)
draw.ellipse([30, 30, 450, 450], outline=(40, 40, 40, 255), width=16)
draw.ellipse([80, 80, 400, 400], outline=(40, 40, 40, 255), width=8)
img.save("manual_run/props/hamster_wheel.png")
img.save("manual_run/props/rat_race_circle.png")

# 10. Price Tag
img = Image.new("RGBA", (420, 260), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)
pts = [(30, 130), (100, 30), (390, 30), (390, 230), (100, 230)]
draw.polygon(pts, fill=(245, 238, 220, 255), outline=(20, 20, 20, 255))
img.save("manual_run/props/price_tag_house.png")

# 11. Chart & Keys
img = Image.new("RGBA", (460, 320), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)
draw.line([(50, 270), (410, 270)], fill=(30, 30, 30, 255), width=6)
draw.line([(50, 240), (130, 200), (210, 180), (290, 110), (380, 40)], fill=(50, 175, 75, 255), width=12)
img.save("manual_run/props/green_dividend_chart.png")

img = Image.new("RGBA", (340, 340), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)
draw.ellipse([50, 50, 170, 170], outline=(20, 20, 20, 255), width=14)
draw.line([(150, 150), (290, 290)], fill=(20, 20, 20, 255), width=16)
img.save("manual_run/props/keys_icon.png")

print("Generated props in manual_run/props/")
