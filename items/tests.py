from django.test import TestCase

from unittest.mock import patch
from items.services import get_all_items, get_item

from unittest.mock import patch
from django.core.files.uploadedfile import SimpleUploadedFile
from items.services import make_item

# Create your tests here.
from items.storage import _validate_items
class TestDataValidation(TestCase):

    def setUp(self):
        self.valid_item = {
            "id": "abc123",
            "kategori": "elektronik",
            "deskripsi": "Laptop ASUS",
            "foto": "items/abc123.jpg",
            "waktu_dibuat": "2026-11-30T10:30:00"
        }

    def test_valid_data(self):
        _validate_items([self.valid_item])

    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            _validate_items([
                self.valid_item,
                self.valid_item.copy()
            ])

    def test_missing_field(self):
        item = self.valid_item.copy()
        del item["foto"]

        with self.assertRaises(ValueError):
            _validate_items([item])

    def test_empty_description(self):
        item = self.valid_item.copy()
        item["deskripsi"] = ""

        with self.assertRaises(ValueError):
            _validate_items([item])

    def test_invalid_category(self):
        item = self.valid_item.copy()
        item["kategori"] = "makanan"

        with self.assertRaises(ValueError):
            _validate_items([item])

    def test_invalid_date(self):
        item = self.valid_item.copy()
        item["waktu_dibuat"] = "tanggal-salah"

        with self.assertRaises(ValueError):
            _validate_items([item])

class TestItemRetrieval(TestCase):

    def setUp(self):
        self.test_items = [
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

    @patch("items.services.load_items")
    def test_get_all_items(self, mock_load):
        mock_load.return_value = self.test_items

        items = get_all_items()

        self.assertEqual(len(items), 3)

    @patch("items.services.load_items")
    def test_sorting(self, mock_load):
        mock_load.return_value = self.test_items

        items = get_all_items()

        self.assertEqual(items[0]["id"], "test02")
        self.assertEqual(items[1]["id"], "test01")
        self.assertEqual(items[2]["id"], "test03")

    @patch("items.services.load_items")
    def test_get_item(self, mock_load):
        mock_load.return_value = self.test_items

        item = get_item("test01")

        self.assertIsNotNone(item)
        self.assertEqual(item["deskripsi"], "Laptop ASUS")

    @patch("items.services.load_items")
    def test_item_not_found(self, mock_load):
        mock_load.return_value = self.test_items

        item = get_item("notfound")

        self.assertIsNone(item)

class TestItemCreation(TestCase):

    @patch("items.services.default_storage.save")
    @patch("items.services.load_items")
    @patch("items.services.save_items")
    def test_create_item_success(
        self,
        mock_save_items,
        mock_load_items,
        mock_storage_save
    ):
        mock_load_items.return_value = []
        mock_storage_save.return_value = "items/test123.jpg"

        foto = SimpleUploadedFile(
            "test.jpg",
            b"dummy image data",
            content_type="image/jpeg"
        )

        item, errors = make_item(
            "elektronik",
            "Laptop ASUS",
            foto
        )

        self.assertEqual(errors, [])
        self.assertIsNotNone(item)
        self.assertEqual(item["kategori"], "elektronik")
        self.assertEqual(item["deskripsi"], "Laptop ASUS")
        self.assertEqual(item["foto"], "items/test123.jpg")

        mock_save_items.assert_called_once()
        saved_items = mock_save_items.call_args[0][0]

        self.assertEqual(len(saved_items), 1)
        self.assertEqual(saved_items[0]["id"], item["id"])