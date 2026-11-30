
import os
import django

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "temubarang.settings"
)

django.setup()

from django.core.files.uploadedfile import SimpleUploadedFile
from items.services import (
    make_item,
    get_all_items,
    get_item,
    delete_item
)

from items.storage import load_items, save_items


# Simpan data asli agar tidak hilang saat testing
original_items = load_items()

try:
    print("\n=== TEST 1: CREATE ITEM ===")

    foto = SimpleUploadedFile(
        "test.jpg",
        b"dummy image data",
        content_type="image/jpeg"
    )

    item, errors = make_item(
        "elektronik",
        "Laptop ASUS warna silver",
        foto
    )

    assert not errors, errors
    assert item is not None

    print("Berhasil membuat item:", item["id"])


    print("\n=== TEST 2: GET ALL ITEMS ===")

    items = get_all_items()

    assert any(
        i["id"] == item["id"] for i in items
    )

    print("Berhasil mengambil seluruh item")


    print("\n=== TEST 3: GET ITEM ===")

    found_item = get_item(item["id"])

    assert found_item is not None
    assert found_item["id"] == item["id"]

    print("Berhasil mengambil item berdasarkan ID")


    print("\n=== TEST 4: DELETE ITEM ===")

    deleted = delete_item(item["id"])

    assert deleted is True
    assert get_item(item["id"]) is None

    print("Berhasil menghapus item")


    print("\nSEMUA TEST BERHASIL!")

finally:
    # Kembalikan data JSON seperti semula
    save_items(original_items)
