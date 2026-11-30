
import os
import django

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "temubarang.settings"
)

django.setup()

from items.storage import load_items, save_items
from items.services import get_all_items, get_item


# Backup data asli
original_items = load_items()

# Data simulasi
test_items = [
    {
        "id": "test01",
        "kategori": "elektronik",
        "deskripsi": "Laptop ASUS",
        "foto": "items/test01.jpg",
        "waktu_dibuat": "2026-11-29T10:00:00"
    },
    {
        "id": "test02",
        "kategori": "penting",
        "deskripsi": "Dompet hitam",
        "foto": "items/test02.jpg",
        "waktu_dibuat": "2026-11-30T10:00:00"
    },
    {
        "id": "test03",
        "kategori": "elektronik",
        "deskripsi": "Charger HP",
        "foto": "items/test03.jpg",
        "waktu_dibuat": "2026-11-28T10:00:00"
    }
]

try:
    # Simpan data simulasi
    save_items(test_items)

    print("\n=== TEST 1: GET ALL ITEMS ===")

    items = get_all_items()

    assert len(items) == 3
    print("PASS: Seluruh data berhasil diambil")

    print("\n=== TEST 2: SORTING ===")

    assert items[0]["id"] == "test02"
    assert items[1]["id"] == "test01"
    assert items[2]["id"] == "test03"

    print("PASS: Data diurutkan dari terbaru")

    print("\n=== TEST 3: GET ITEM ===")

    item = get_item("test01")

    assert item is not None
    assert item["deskripsi"] == "Laptop ASUS"

    print("PASS: Barang berhasil ditemukan")

    print("\n=== TEST 4: ITEM NOT FOUND ===")

    item = get_item("notfound")

    assert item is None

    print("PASS: Barang tidak ditemukan ditangani")

    print("\nSEMUA TEST BERHASIL!")

finally:
    # Pulihkan data asli
    save_items(original_items)
