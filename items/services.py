import uuid
from datetime import datetime

KATEGORI = {
    "penting": "Barang penting (KTP, KTM, Dompet, Dll)",
    "elektronik": "Elektronik (HP, Laptop, Tab)",
    "lainnya": "Barang-barang lain (Buku, Pena, Pensil)"
}

MAX_UKURAN_FOTO = 5 * 1024 * 1024
TIPE_FOTO_VALID = {"image/jpeg", "image/png", "image/webp"}

def generate_item_id():
    return uuid.uuid4().hex[:6]

def build_item(kategori, deskripsi, path_foto):
    return {
        "id": generate_item_id(),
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
    elif foto.content_type not in TIPE_FOTO_VALID:
        lst_error.append("foto harus berformat JPG, PNG, atau WEBP")
    elif foto.size > MAX_UKURAN_FOTO:
        lst_error.append("Ukuran foto maksimal 5 MB")

    return lst_error
