import uuid
import logging
import os
from datetime import datetime

from django.core.files.storage import default_storage
from django.utils.crypto import constant_time_compare
from .storage import load_items, save_items

logger = logging.getLogger(__name__)

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "pls DDP we need high mark")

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

def generate_item_id():
    return uuid.uuid4().hex[:6]

def build_item(item_id, kategori, deskripsi, path_foto):
    return {
        "id": item_id,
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

    items = load_items()
    
    item_id = generate_item_id()
    ext = TIPE_FOTO[foto.content_type]
    path = default_storage.save(f"items/{item_id}.{ext}", foto)

    item = build_item(item_id, kategori, deskripsi, path)
    items.append(item)

    try:
        save_items(items)
    except Exception:
        try:
            default_storage.delete(path)
        except Exception:
            logger.exception("Gagal menghapus foto: %s", path)
        raise

    return item, []

def get_all_items(kategori=None):
    items = load_items()

    if kategori in KATEGORI:
        items = [i for i in items if i["kategori"] == kategori]

    return sorted(items, key=lambda item: item["waktu_dibuat"], reverse=True)
    
def get_item(item_id):
    for item in load_items():
        if item["id"] == item_id:
            return item
    return None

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
    except Exception:
        logger.exception("Gagal menghapus foto item %s: %s", item_id, item["foto"])

    return True

def check_admin(username, password):
    return (
        constant_time_compare(username or "", ADMIN_USERNAME)
        and constant_time_compare(password or "", ADMIN_PASSWORD)
    )