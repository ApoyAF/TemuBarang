import uuid
import logging
logger = logging.getLogger(__name__)
from datetime import datetime
from django.core.files.storage import default_storage
from .storage import load_items, save_items

KATEGORI = {
    "penting": "Barang penting (KTP, KTM, Dompet, Dll)",
    "elektronik": "Elektronik (HP, Laptop, Tab)",
    "lainnya": "Barang-barang lain (Buku, Pena, Pensil)"
}

MAX_UKURAN_FOTO = 5 * 1024 * 1024
TIPE_FOTO = {
    "image/jpeg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
}

class PhotoCleanupError(Exception):
    """Data barang terhapus, tetapi foto gagal dihapus."""
    pass

def generate_item_id():
    return uuid.uuid4().hex[:6]

def build_item(id, kategori, deskripsi, path_foto):
    return {
        "id": id,
        "kategori": kategori,
        "deskripsi": deskripsi,
        "foto": path_foto,
        "waktu_dibuat": datetime.now().isoformat(),
    }

def validate_submission(kategori, deskripsi, foto):
    lst_error = []

    if kategori not in KATEGORI:
        lst_error.append("kategori tidak valid")

    if (deskripsi or "").strip() == "":
        lst_error.append("deskripsi tidak boleh kosong")

    if foto is None:
        lst_error.append("Foto harus diunggah")
    elif foto.content_type not in TIPE_FOTO:
        lst_error.append("foto harus berformat JPG, PNG, atau WEBP")
    elif foto.size > MAX_UKURAN_FOTO:
        lst_error.append("Ukuran foto maksimal 5 MB")

    return lst_error

def make_item(kategori, deskripsi, foto):
    errors = validate_submission(kategori, deskripsi, foto)
    
    if errors:
        return None, errors
    item_id = generate_item_id()
    ext = TIPE_FOTO[foto.content_type]
    path = default_storage.save(f"items/{item_id}.{ext}", foto)

    try:
        item = build_item(item_id, kategori, deskripsi, path)

        items = load_items()
        items.append(item)
        save_items(items)

    except Exception:
        try:
            default_storage.delete(path)
        except Exception:
            logger.exception(
                "Gagal membersihkan foto setelah penyimpanan item gagal: %s",
                path
            )

        raise

    return item, []

def get_all_items():
    return sorted(load_items(), key=lambda item: item["waktu_dibuat"], reverse=True)
    
def get_item(item_id):
    for item in load_items():
        if item["id"] == item_id:
            return item
    return None

def audit_photo_integrity():
    items = load_items()

    missing_photos = []
    referenced_photos = set()

    for item in items:
        photo_path = item["foto"]
        referenced_photos.add(photo_path)

        if not default_storage.exists(photo_path):
            missing_photos.append(photo_path)

    orphan_photos = []

    try:
        directories, files = default_storage.listdir("items")

        for filename in files:
            photo_path = f"items/{filename}"

            if photo_path not in referenced_photos:
                orphan_photos.append(photo_path)

    except FileNotFoundError:
        # Folder items belum tersedia.
        pass

    return {
        "missing_photos": missing_photos,
        "orphan_photos": orphan_photos,
    }

def delete_item(item_id):
    items = load_items()

    item = next(
        (i for i in items if i["id"] == item_id),
        None
    )

    if item is None:
        return False

    remaining = [i for i in items if i["id"] != item_id]

    save_items(remaining)
    try:
        default_storage.delete(item["foto"])
    except Exception as error:
        logger.exception(
            "Gagal menghapus foto untuk item %s: %s",
            item_id,
            item["foto"]
        )
        raise PhotoCleanupError(
            f"Item {item_id} berhasil dihapus dari JSON, "
            "tetapi foto gagal dihapus."
        ) from error

    return True
