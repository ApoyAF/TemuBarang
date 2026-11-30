
import os
import django

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "temubarang.settings"
)

django.setup()

from items.storage import _validate_items


# Data valid
valid_item = {
    "id": "abc123",
    "kategori": "elektronik",
    "deskripsi": "Laptop ASUS",
    "foto": "items/abc123.jpg",
    "waktu_dibuat": "2026-11-30T10:30:00"
}


def test_valid_data():
    _validate_items([valid_item])
    print("PASS: Data valid")


def test_duplicate_id():
    try:
        _validate_items([valid_item, valid_item])
        print("FAIL: ID duplikat tidak terdeteksi")
    except ValueError:
        print("PASS: ID duplikat terdeteksi")


def test_missing_field():
    invalid = valid_item.copy()
    del invalid["foto"]

    try:
        _validate_items([invalid])
        print("FAIL: Field hilang tidak terdeteksi")
    except ValueError:
        print("PASS: Field hilang terdeteksi")


def test_empty_description():
    invalid = valid_item.copy()
    invalid["deskripsi"] = ""

    try:
        _validate_items([invalid])
        print("FAIL: Deskripsi kosong tidak terdeteksi")
    except ValueError:
        print("PASS: Deskripsi kosong terdeteksi")


def test_invalid_date():
    invalid = valid_item.copy()
    invalid["waktu_dibuat"] = "tanggal-salah"

    try:
        _validate_items([invalid])
        print("FAIL: Tanggal salah tidak terdeteksi")
    except ValueError:
        print("PASS: Format tanggal salah terdeteksi")


test_valid_data()
test_duplicate_id()
test_missing_field()
test_empty_description()
test_invalid_date()
