import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import cv2

STATIC_BASELINES_DIR = Path("static/baselines")
STATIC_BASELINES_DIR.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect("aavion.db")
cursor = conn.cursor()
cursor.execute("SELECT COUNT(*) FROM baseline_records")
count = cursor.fetchone()[0]
print(f"Current count: {count}")

if count == 0:
    print("Seeding demo data...")
    now = datetime.utcnow()

    def generate_synthetic_suitcase_image(path, item_type, tag_id, color=None):
        width, height = 640, 480
        img = Image.new("RGB", (width, height), color=(240, 240, 240))
        draw = ImageDraw.Draw(img)
        if color is None:
            if item_type == "hard_shell":
                color = (70, 130, 180)
            elif item_type == "soft_shell":
                color = (139, 69, 19)
            else:
                color = (100, 100, 100)
        body_left, body_top = 120, 80
        body_right, body_bottom = 520, 380
        draw.rounded_rectangle([body_left, body_top, body_right, body_bottom], radius=20, fill=color, outline=(50, 50, 50), width=3)
        handle_y = body_top - 40
        draw.rounded_rectangle([250, handle_y, 390, handle_y + 30], radius=10, fill=(60, 60, 60), outline=(30, 30, 30), width=2)
        wheel_radius = 25
        wheel_y = body_bottom + 15
        for wx in [180, 460]:
            draw.ellipse([wx - wheel_radius, wheel_y - wheel_radius, wx + wheel_radius, wheel_y + wheel_radius], fill=(30, 30, 30), outline=(10, 10, 10), width=2)
        tag_x, tag_y = 400, 120
        draw.rounded_rectangle([tag_x, tag_y, tag_x + 100, tag_y + 40], radius=5, fill=(255, 255, 200), outline=(100, 100, 0), width=2)
        try:
            font = ImageFont.truetype("arial.ttf", 16)
        except:
            font = ImageFont.load_default()
        draw.text((tag_x + 10, tag_y + 8), tag_id, fill=(0, 0, 0), font=font)
        img_np = np.array(img)
        noise = np.random.randint(-10, 10, img_np.shape, dtype=np.int16)
        img_np = np.clip(img_np.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        img = Image.fromarray(img_np)
        img.save(path, "PNG")
        print("Generated: " + str(path))

    def generate_damaged_variant(baseline_path, damage_type, output_path):
        img = cv2.imread(str(baseline_path))
        if img is None:
            return
        h, w = img.shape[:2]
        if damage_type == "genuine":
            cv2.ellipse(img, (200, 250), (40, 30), 0, 0, 360, (40, 40, 40), -1)
            for i in range(5):
                x1 = np.random.randint(150, 450)
                y1 = np.random.randint(100, 350)
                x2 = x1 + np.random.randint(-30, 30)
                y2 = y1 + np.random.randint(-10, 10)
                cv2.line(img, (x1, y1), (x2, y2), (30, 30, 30), 2)
            cv2.circle(img, (180, 410), 25, (20, 20, 20), -1)
        elif damage_type == "fraud":
            cv2.line(img, (300, 200), (350, 210), (100, 100, 100), 1)
        elif damage_type == "edge":
            img = cv2.GaussianBlur(img, (15, 15), 0)
            M = cv2.getRotationMatrix2D((w // 2, h // 2), 15, 1.0)
            img = cv2.warpAffine(img, M, (w, h), borderValue=(240, 240, 240))
        cv2.imwrite(str(output_path), img)

    demo_records = [
        {"pnr": "AI409", "tag_id": "AI-88421", "passenger_name": "Rajesh Kumar", "flight_no": "AI409", "item_type": "hard_shell", "declared_value": 12000, "item_age_months": 6, "t_submission_iso": (now - timedelta(minutes=25)).isoformat() + "Z", "damage_type": "genuine"},
        {"pnr": "UK712", "tag_id": "UK-55190", "passenger_name": "Priya Sharma", "flight_no": "UK712", "item_type": "soft_shell", "declared_value": 18000, "item_age_months": 18, "t_submission_iso": (now - timedelta(minutes=95)).isoformat() + "Z", "damage_type": "fraud"},
        {"pnr": "6E305", "tag_id": "6E-99201", "passenger_name": "Amit Patel", "flight_no": "6E305", "item_type": "hard_shell", "declared_value": 9000, "item_age_months": 12, "t_submission_iso": (now - timedelta(minutes=30)).isoformat() + "Z", "damage_type": "edge"}
    ]

    for record in demo_records:
        baseline_filename = record["pnr"] + "_" + record["tag_id"] + "_baseline.png"
        baseline_path = STATIC_BASELINES_DIR / baseline_filename
        generate_synthetic_suitcase_image(baseline_path, record["item_type"], record["tag_id"])
        damage_filename = record["pnr"] + "_" + record["tag_id"] + "_damage.png"
        damage_path = STATIC_BASELINES_DIR / damage_filename
        generate_damaged_variant(baseline_path, record["damage_type"], damage_path)
        cursor.execute("INSERT INTO baseline_records (pnr, tag_id, passenger_name, flight_no, item_type, declared_value, item_age_months, t_submission_iso, baseline_image_path) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (record["pnr"], record["tag_id"], record["passenger_name"], record["flight_no"], record["item_type"], record["declared_value"], record["item_age_months"], record["t_submission_iso"], str(baseline_path)))

    conn.commit()
    print("Seeded 3 demo baseline records")

conn.close()
print("Done")