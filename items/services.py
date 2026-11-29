import uuid
from datetime import datetime

KATEGORI = {
    "Penting": "Barang penting (KTP, KTM, Dompet, Dll)",
    "Elektronik": "Elektronik (HP, Laptop, Tab)",
    "Lainnya": "Barang-barang lain (Buku, Pena, Pensil)"
}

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