"""
DigitVision AI - Realistic Bank Cheque Synthetic Generator
Generates authentic CTS-2010 standard bank cheques with realistic bank branding,
security patterns, IFSC codes, watermarks, and realistic handwritten ink for testing.
"""

import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
SAMPLES_DIR = STATIC_DIR / "samples"
SAMPLES_DIR.mkdir(parents=True, exist_ok=True)


def draw_handwritten_text(draw: ImageDraw.Draw, text: str, start_x: int, start_y: int, font_size: int = 34, color=(16, 24, 82)):
    """Draws realistic, slightly jittered dark blue / black pen ink strokes."""
    try:
        # Try finding standard fonts on Windows
        font = ImageFont.truetype("comic.ttf", font_size)
    except Exception:
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except Exception:
            font = ImageFont.load_default()

    cur_x = start_x
    for ch in text:
        # Add slight natural jitter
        jitter_y = np.random.randint(-2, 3)
        draw.text((cur_x, start_y + jitter_y), ch, font=font, fill=color)
        bbox = draw.textbbox((cur_x, start_y), ch, font=font)
        char_w = bbox[2] - bbox[0]
        cur_x += max(char_w + 3, 16)


def draw_cheque_base(bank_name: str, branch_name: str, ifsc: str, primary_color=(18, 52, 102)) -> Image.Image:
    """Creates a realistic CTS-2010 cheque background with security pantograph and layout."""
    width, height = 1100, 500
    cheque = Image.new("RGB", (width, height), (248, 250, 252))
    draw = ImageDraw.Draw(cheque)

    # 1. Subtle security wave background pattern
    for y in range(0, height, 8):
        draw.line([(0, y), (width, y)], fill=(234, 242, 250), width=1)
    for x in range(0, width, 12):
        draw.line([(x, 0), (x, height)], fill=(238, 244, 252), width=1)

    # Cheque border
    draw.rectangle([(8, 8), (width - 8, height - 8)], outline=(180, 198, 220), width=2)
    draw.rectangle([(14, 14), (width - 14, height - 14)], outline=(210, 225, 240), width=1)

    # Bank Header Bar
    draw.rectangle([(20, 20), (500, 75)], fill=(255, 255, 255), outline=(200, 215, 235), width=1)
    draw.text((32, 26), bank_name, fill=primary_color, font=ImageFont.truetype("arialbd.ttf" if os.name == 'nt' else "DejaVuSans-Bold.ttf", 20) if os.path.exists("C:/Windows/Fonts/arialbd.ttf") else ImageFont.load_default())
    draw.text((32, 50), f"{branch_name} | IFSC: {ifsc}", fill=(80, 100, 125), font=ImageFont.truetype("arial.ttf" if os.name == 'nt' else "DejaVuSans.ttf", 11) if os.path.exists("C:/Windows/Fonts/arial.ttf") else ImageFont.load_default())

    # CTS-2010 standard marker
    draw.text((width - 95, 22), "CTS-2010", fill=(140, 155, 175), font=ImageFont.load_default())

    # Date Box: 8 individual digit boxes [D D M M Y Y Y Y]
    date_box_start_x = width - 260
    date_box_y = 45
    draw.text((date_box_start_x, date_box_y - 16), "DATE:  D   D   M   M   Y   Y   Y   Y", fill=(100, 115, 135), font=ImageFont.load_default())
    for b in range(8):
        bx = date_box_start_x + b * 28
        draw.rectangle([(bx, date_box_y), (bx + 24, date_box_y + 30)], outline=(120, 140, 170), width=1, fill=(255, 255, 255))

    # Payee line
    draw.text((40, 110), "PAY", fill=(40, 50, 70), font=ImageFont.truetype("arialbd.ttf", 15) if os.path.exists("C:/Windows/Fonts/arialbd.ttf") else ImageFont.load_default())
    draw.line([(85, 128), (width - 160, 128)], fill=(150, 170, 195), width=1)
    draw.text((width - 145, 114), "OR BEARER", fill=(100, 115, 135), font=ImageFont.load_default())

    # Amount in words line
    draw.text((40, 160), "RUPEES", fill=(40, 50, 70), font=ImageFont.truetype("arialbd.ttf", 14) if os.path.exists("C:/Windows/Fonts/arialbd.ttf") else ImageFont.load_default())
    draw.line([(110, 178), (width - 290, 178)], fill=(150, 170, 195), width=1)
    draw.line([(40, 218), (width - 290, 218)], fill=(150, 170, 195), width=1)

    # Amount in Figures Box (with Rupee symbol)
    amt_box = [(width - 270, 155), (width - 40, 215)]
    draw.rectangle(amt_box, outline=(60, 85, 130), width=2, fill=(255, 255, 255))
    draw.text((width - 262, 168), "Rs.", fill=(60, 80, 110), font=ImageFont.truetype("arialbd.ttf", 22) if os.path.exists("C:/Windows/Fonts/arialbd.ttf") else ImageFont.load_default())

    # Account Number Box
    draw.text((40, 255), "A/C NO.", fill=(40, 50, 70), font=ImageFont.truetype("arialbd.ttf", 13) if os.path.exists("C:/Windows/Fonts/arialbd.ttf") else ImageFont.load_default())
    draw.rectangle([(110, 250), (450, 288)], outline=(60, 85, 130), width=2, fill=(255, 255, 255))

    # Signature line
    draw.text((width - 220, 310), "Please sign above this line", fill=(120, 135, 155), font=ImageFont.load_default())
    draw.line([(width - 250, 360), (width - 40, 360)], fill=(140, 160, 185), width=1)
    draw.text((width - 200, 368), "AUTHORIZED SIGNATORY", fill=(80, 95, 115), font=ImageFont.load_default())

    # Bottom MICR Band
    draw.rectangle([(20, height - 70), (width - 20, height - 16)], fill=(240, 244, 250), outline=(210, 225, 240), width=1)

    return cheque


def generate_sample_cheques():
    """Generates 3 realistic bank cheques with handwritten ink filled in."""
    print("Generating authentic sample bank cheques for testing...")

    # --------------------------------------------------------------------------
    # Cheque 1: State Bank of India (Amount: 75000, Date: 18082026, Chq: 042189)
    # --------------------------------------------------------------------------
    c1 = draw_cheque_base("STATE BANK OF INDIA", "INDUSTRIAL AREA BRANCH, MOHALI", "SBIN0001245", (14, 76, 146))
    d1 = ImageDraw.Draw(c1)

    # Date: 1 8 0 8 2 0 2 6
    date_start_x = 1100 - 260
    date_digits = ["1", "8", "0", "8", "2", "0", "2", "6"]
    for i, digit in enumerate(date_digits):
        bx = date_start_x + i * 28 + 5
        draw_handwritten_text(d1, digit, bx, 46, font_size=24, color=(12, 28, 88))

    # Payee: ANKUSH SHARMA
    draw_handwritten_text(d1, "ANKUSH SHARMA", 100, 96, font_size=28, color=(14, 30, 90))

    # Amount in words: Seventy Five Thousand Only
    draw_handwritten_text(d1, "Seventy Five Thousand Only /-", 120, 148, font_size=22, color=(14, 30, 90))

    # Amount in figures: 75000
    draw_handwritten_text(d1, "75000 /-", 1100 - 215, 162, font_size=34, color=(12, 24, 85))

    # Account Number: 30489123456
    draw_handwritten_text(d1, "30489123456", 125, 252, font_size=26, color=(12, 24, 85))

    # Signature
    draw_handwritten_text(d1, "AnkushS", 1100 - 210, 320, font_size=28, color=(10, 20, 75))

    # MICR Line: "042189" 160002015: 000345" 10
    d1.text((280, 500 - 55), "⑈042189⑈  160002015⑆  000345⑈  10", fill=(20, 30, 50), font=ImageFont.truetype("arialbd.ttf", 16) if os.path.exists("C:/Windows/Fonts/arialbd.ttf") else ImageFont.load_default())

    c1_path = SAMPLES_DIR / "cheque_sbi.png"
    c1.save(c1_path)
    print(f"Saved: {c1_path}")

    # --------------------------------------------------------------------------
    # Cheque 2: HDFC Bank (Amount: 125000, Date: 05122026, Chq: 110452)
    # --------------------------------------------------------------------------
    c2 = draw_cheque_base("HDFC BANK", "SECTOR 17 BRANCH, CHANDIGARH", "HDFC0000102", (18, 52, 102))
    d2 = ImageDraw.Draw(c2)

    date_digits_2 = ["0", "5", "1", "2", "2", "0", "2", "6"]
    for i, digit in enumerate(date_digits_2):
        bx = date_start_x + i * 28 + 5
        draw_handwritten_text(d2, digit, bx, 46, font_size=24, color=(16, 20, 30))

    draw_handwritten_text(d2, "PRIYA VERMA", 100, 96, font_size=28, color=(16, 20, 30))
    draw_handwritten_text(d2, "One Lakh Twenty Five Thousand Only", 120, 148, font_size=21, color=(16, 20, 30))
    draw_handwritten_text(d2, "125000", 1100 - 215, 162, font_size=34, color=(16, 20, 30))
    draw_handwritten_text(d2, "50100234567890", 125, 252, font_size=25, color=(16, 20, 30))
    draw_handwritten_text(d2, "PriyaVerma", 1100 - 220, 320, font_size=28, color=(16, 20, 30))
    d2.text((280, 500 - 55), "⑈110452⑈  160240004⑆  012890⑈  29", fill=(20, 30, 50), font=ImageFont.truetype("arialbd.ttf", 16) if os.path.exists("C:/Windows/Fonts/arialbd.ttf") else ImageFont.load_default())

    c2_path = SAMPLES_DIR / "cheque_hdfc.png"
    c2.save(c2_path)
    print(f"Saved: {c2_path}")

    # --------------------------------------------------------------------------
    # Cheque 3: ICICI Bank (Amount: 48500, Date: 12012027, Chq: 009231)
    # --------------------------------------------------------------------------
    c3 = draw_cheque_base("ICICI BANK", "CAMPUS BRANCH, CHANDIGARH UNIVERSITY", "ICIC0000341", (176, 42, 28))
    d3 = ImageDraw.Draw(c3)

    date_digits_3 = ["1", "2", "0", "1", "2", "0", "2", "7"]
    for i, digit in enumerate(date_digits_3):
        bx = date_start_x + i * 28 + 5
        draw_handwritten_text(d3, digit, bx, 46, font_size=24, color=(15, 25, 75))

    draw_handwritten_text(d3, "CHANDIGARH UNIVERSITY", 100, 96, font_size=26, color=(15, 25, 75))
    draw_handwritten_text(d3, "Forty Eight Thousand Five Hundred Only", 120, 148, font_size=21, color=(15, 25, 75))
    draw_handwritten_text(d3, "48500", 1100 - 215, 162, font_size=34, color=(15, 25, 75))
    draw_handwritten_text(d3, "001401567890", 125, 252, font_size=26, color=(15, 25, 75))
    draw_handwritten_text(d3, "AccountHolder", 1100 - 230, 320, font_size=27, color=(15, 25, 75))
    d3.text((280, 500 - 55), "⑈009231⑈  160229009⑆  004561⑈  10", fill=(20, 30, 50), font=ImageFont.truetype("arialbd.ttf", 16) if os.path.exists("C:/Windows/Fonts/arialbd.ttf") else ImageFont.load_default())

    c3_path = SAMPLES_DIR / "cheque_icici.png"
    c3.save(c3_path)
    print(f"Saved: {c3_path}")


if __name__ == "__main__":
    generate_sample_cheques()
