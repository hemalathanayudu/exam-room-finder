from barcode import Code128
from barcode.writer import ImageWriter
import os


def generate_test_barcodes():
    """Generate printable barcode images for each student ID."""

    os.makedirs("test_barcodes", exist_ok=True)

    student_ids = [
        "STU001",
        "STU002",
        "STU003",
        "STU004",
        "STU005",
        "STU006",
        "STU007",
        "STU008",
        "STU009",
        "STU010",
    ]

    print("=" * 50)
    print("🔄 Generating barcodes...")
    print("=" * 50)

    for sid in student_ids:
        barcode = Code128(sid, writer=ImageWriter())
        filepath = barcode.save(f"test_barcodes/{sid}")
        print(f"  ✅ {filepath}")

    print("=" * 50)
    print(f"🖨️  {len(student_ids)} barcodes saved to /test_barcodes/")
    print("📌 Print them out or show on phone screen to test scanning!")
    print("=" * 50)


if __name__ == "__main__":
    generate_test_barcodes()