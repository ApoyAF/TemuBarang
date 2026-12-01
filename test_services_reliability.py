import unittest

from unittest.mock import patch
from django.core.files.uploadedfile import SimpleUploadedFile

from items import services


class TestServicesReliability(unittest.TestCase):

    # Test 1: Foto dibersihkan jika penyimpanan JSON gagal
    def test_photo_cleanup_when_json_save_fails(self):

        photo_path = "items/test123.jpg"

        foto = SimpleUploadedFile(
            "test.jpg",
            b"dummy image data",
            content_type="image/jpeg"
        )

        with patch(
            "items.services.default_storage.save",
            return_value=photo_path
        ), patch(
            "items.services.default_storage.delete"
        ) as mock_delete, patch(
            "items.services.load_items",
            return_value=[]
        ), patch(
            "items.services.save_items",
            side_effect=OSError("Simulasi kegagalan JSON")
        ):

            with self.assertRaises(OSError):
                services.make_item(
                    "elektronik",
                    "Laptop ASUS",
                    foto
                )

            mock_delete.assert_called_once_with(photo_path)

    
    # Test 2: Error asli tetap diteruskan jika cleanup foto gagal
    def test_original_error_preserved_when_photo_cleanup_fails(self):

        photo_path = "items/test123.jpg"

        foto = SimpleUploadedFile(
            "test.jpg",
            b"dummy image data",
            content_type="image/jpeg"
        )

        with patch(
            "items.services.default_storage.save",
            return_value=photo_path
        ), patch(
            "items.services.default_storage.delete",
            side_effect=OSError("Foto gagal dihapus")
        ) as mock_delete, patch(
            "items.services.load_items",
            return_value=[]
        ), patch(
            "items.services.save_items",
            side_effect=ValueError("JSON gagal disimpan")
        ), patch(
            "items.services.logger.exception"
        ) as mock_logger:

            with self.assertRaisesRegex(
                ValueError,
                "JSON gagal disimpan"
            ):
                services.make_item(
                    "elektronik",
                    "Laptop ASUS",
                    foto
                )

            mock_delete.assert_called_once_with(photo_path)
            mock_logger.assert_called_once()

    
    # Test 3: Barang dan foto berhasil dihapus
    def test_delete_item_success(self):

        item = {
            "id": "test123",
            "kategori": "elektronik",
            "deskripsi": "Laptop ASUS",
            "foto": "items/test123.jpg",
            "waktu_dibuat": "2026-11-30T10:30:00",
        }

        with patch(
            "items.services.get_item",
            return_value=item
        ), patch(
            "items.services.load_items",
            return_value=[item]
        ), patch(
            "items.services.save_items"
        ) as mock_save, patch(
            "items.services.default_storage.delete"
        ) as mock_delete:

            result = services.delete_item("test123")

            self.assertTrue(result)
            mock_save.assert_called_once_with([])
            mock_delete.assert_called_once_with("items/test123.jpg")

    
    # Test 4: PhotoCleanupError muncul jika foto gagal dihapus
    def test_photo_cleanup_error_when_delete_fails(self):

        item = {
            "id": "test123",
            "kategori": "elektronik",
            "deskripsi": "Laptop ASUS",
            "foto": "items/test123.jpg",
            "waktu_dibuat": "2026-11-30T10:30:00",
        }

        with patch(
            "items.services.get_item",
            return_value=item
        ), patch(
            "items.services.load_items",
            return_value=[item]
        ), patch(
            "items.services.save_items"
        ) as mock_save, patch(
            "items.services.default_storage.delete",
            side_effect=OSError("Foto gagal dihapus")
        ), patch(
            "items.services.logger.exception"
        ) as mock_logger:

            with self.assertRaises(services.PhotoCleanupError):
                services.delete_item("test123")

            mock_save.assert_called_once_with([])
            mock_logger.assert_called_once()

    
    # Test 5: Mengembalikan False jika barang tidak ditemukan
    def test_delete_item_not_found(self):

        with patch(
            "items.services.get_item",
            return_value=None
        ), patch(
            "items.services.save_items"
        ) as mock_save, patch(
            "items.services.default_storage.delete"
        ) as mock_delete:

            result = services.delete_item("notfound")

            self.assertFalse(result)
            mock_save.assert_not_called()
            mock_delete.assert_not_called()

if __name__ == "__main__":
    unittest.main()
