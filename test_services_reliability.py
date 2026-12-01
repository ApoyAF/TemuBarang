from django.core.files.uploadedfile import SimpleUploadedFile
import unittest
from unittest.mock import patch

from items import services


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

    def test_photo_cleanup_error_when_delete_fails(self):
        with patch(
            "items.services.load_items",
            return_value=[self.item]
        ), patch(
            "items.services.save_items"
        ), patch(
            "items.services.default_storage.delete",
            side_effect=OSError("Photo deletion failed")
        ):

            with self.assertRaises(services.PhotoCleanupError):
                services.delete_item("test123")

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


if __name__ == "__main__":
    unittest.main()
