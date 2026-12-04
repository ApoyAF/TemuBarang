import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from items import services
from items import storage
from items.services import get_all_items, get_item, make_item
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


class TestServicesReliability(unittest.TestCase):

    def setUp(self):
        self.item = {
            "id": "test123",
            "kategori": "elektronik",
            "deskripsi": "Laptop hitam",
            "foto": "items/test123.jpg",
            "waktu_dibuat": "2026-12-01T10:00:00"
        }

    def test_photo_cleanup_when_json_save_fails(self):
        foto = SimpleUploadedFile(
            "test.jpg",
            b"fake image content",
            content_type="image/jpeg"
        )

        with patch(
            "items.services.load_items",
            return_value=[]
        ), patch(
            "items.services.save_items",
            side_effect=OSError("JSON save failed")
        ), patch(
            "items.services.default_storage.save",
            return_value="items/test123.jpg"
        ), patch(
            "items.services.default_storage.delete"
        ) as mock_delete:

            with self.assertRaisesRegex(OSError, "JSON save failed"):
                services.make_item(
                    kategori="elektronik",
                    deskripsi="Laptop hitam",
                    foto=foto
                )

            mock_delete.assert_called_once_with("items/test123.jpg")

    def test_original_error_preserved_when_photo_cleanup_fails(self):
        foto = SimpleUploadedFile(
            "test.jpg",
            b"fake image content",
            content_type="image/jpeg"
        )

        with patch(
            "items.services.load_items",
            return_value=[]
        ), patch(
            "items.services.save_items",
            side_effect=OSError("JSON save failed")
        ), patch(
            "items.services.default_storage.save",
            return_value="items/test123.jpg"
        ), patch(
            "items.services.default_storage.delete",
            side_effect=OSError("Photo cleanup failed")
        ):

            with self.assertRaisesRegex(OSError, "JSON save failed"):
                services.make_item(
                    kategori="elektronik",
                    deskripsi="Laptop hitam",
                    foto=foto
                )

    def test_delete_item_success(self):
        with patch(
            "items.services.load_items",
            return_value=[self.item]
        ), patch(
            "items.services.save_items"
        ) as mock_save, patch(
            "items.services.default_storage.delete"
        ) as mock_delete:

            result = services.delete_item("test123")

            self.assertTrue(result)
            mock_save.assert_called_once_with([])
            mock_delete.assert_called_once_with("items/test123.jpg")

    def test_delete_item_succeeds_even_if_photo_delete_fails(self):
        with patch(
            "items.services.load_items",
            return_value=[self.item]
        ), patch(
            "items.services.save_items"
        ) as mock_save, patch(
            "items.services.default_storage.delete",
            side_effect=OSError("Photo deletion failed")
        ):

            result = services.delete_item("test123")

            self.assertTrue(result)
            mock_save.assert_called_once_with([])

    def test_delete_item_not_found(self):
        with patch(
            "items.services.load_items",
            return_value=[]
        ), patch(
            "items.services.save_items"
        ) as mock_save, patch(
            "items.services.default_storage.delete"
        ) as mock_delete:

            result = services.delete_item("not-found")

            self.assertFalse(result)
            mock_save.assert_not_called()
            mock_delete.assert_not_called()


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

class TestValidateSubmission(TestCase):

    def foto(self, content_type="image/jpeg", content=b"x"):
        return SimpleUploadedFile("t.jpg", content, content_type=content_type)

    def test_valid(self):
        self.assertEqual(
            services.validate_submission("penting", "Dompet", self.foto()), []
        )

    def test_all_wrong(self):
        errors = services.validate_submission("salah", "   ", None)
        self.assertEqual(len(errors), 3)

    def test_wrong_photo_type(self):
        errors = services.validate_submission(
            "penting", "Dompet", self.foto("application/pdf")
        )
        self.assertEqual(len(errors), 1)

class TestCheckAdmin(TestCase):

    def test_correct_credentials(self):
        self.assertTrue(
            services.check_admin(services.ADMIN_USERNAME, services.ADMIN_PASSWORD)
        )

    def test_wrong_password(self):
        self.assertFalse(services.check_admin(services.ADMIN_USERNAME, "salah"))

    def test_empty_or_none(self):
        self.assertFalse(services.check_admin("", ""))
        self.assertFalse(services.check_admin(None, None))