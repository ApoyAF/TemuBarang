
import json
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from items import storage


class TestStorageReliability(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.original_data_file = storage.DATA_FILE

        storage.DATA_FILE = Path(self.temp_dir.name) / "items.json"

        self.sample_items = [
            {
                "id": "test001",
                "kategori": "elektronik",
                "deskripsi": "Laptop ASUS warna silver",
                "foto": "items/test001.jpg",
                "waktu_dibuat": "2026-11-30T10:30:00"
            }
        ]

    def tearDown(self):
        storage.DATA_FILE = self.original_data_file
        self.temp_dir.cleanup()

    # Test 1: File belum tersedia
    def test_create_initial_json(self):
        result = storage.load_items()

        self.assertEqual(result, [])
        self.assertTrue(storage.DATA_FILE.exists())

    # Test 2: Penyimpanan dan pembacaan normal
    def test_save_and_load(self):
        storage.save_items(self.sample_items)

        result = storage.load_items()

        self.assertEqual(result, self.sample_items)

    # Test 3: JSON rusak
    def test_corrupted_json(self):
        storage.DATA_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        storage.DATA_FILE.write_text(
            "{invalid json",
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            storage.load_items()

        # File rusak tidak boleh otomatis ditimpa
        self.assertEqual(
            storage.DATA_FILE.read_text(encoding="utf-8"),
            "{invalid json"
        )

    # Test 4: Data tidak valid
    def test_invalid_data_rejected(self):
        invalid_items = [
            {
                "id": "test001",
                "kategori": "elektronik",
                "deskripsi": "",
                "foto": "items/test001.jpg",
                "waktu_dibuat": "2026-11-30T10:30:00"
            }
        ]

        with self.assertRaises(ValueError):
            storage.save_items(invalid_items)

    # Test 5: Kegagalan replace
    def test_replace_failure_preserves_original(self):
        storage.save_items(self.sample_items)

        original_content = storage.DATA_FILE.read_text(
            encoding="utf-8"
        )

        updated_items = [
            {
                "id": "test002",
                "kategori": "penting",
                "deskripsi": "Dompet hitam",
                "foto": "items/test002.jpg",
                "waktu_dibuat": "2026-11-30T11:30:00"
            }
        ]

        with patch(
            "items.storage.os.replace",
            side_effect=OSError("Simulasi kegagalan replace")
        ):
            with self.assertRaises(OSError):
                storage.save_items(updated_items)

        # File utama tetap utuh
        self.assertEqual(
            storage.DATA_FILE.read_text(encoding="utf-8"),
            original_content
        )

        # Tidak boleh ada temporary file tertinggal
        temp_files = list(
            storage.DATA_FILE.parent.glob("*.tmp")
        )

        self.assertEqual(temp_files, [])

    # Test 6: ID duplikat
    def test_duplicate_id_rejected(self):
        duplicated_items = [
            self.sample_items[0],
            self.sample_items[0]
        ]

        with self.assertRaises(ValueError):
            storage.save_items(duplicated_items)


if __name__ == "__main__":
    unittest.main()
