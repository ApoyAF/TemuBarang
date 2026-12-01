
import json
import os
import tempfile

from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "items.json"
ALLOWED_KATEGORI = {
    "penting",
    "elektronik",
    "lainnya"
}


# Memeriksa struktur dan konsistensi data
def _validate_items(items):

    if not isinstance(items, list):
        raise TypeError("Data items harus berbentuk list")

    required_fields = {
        "id",
        "kategori",
        "deskripsi",
        "foto",
        "waktu_dibuat"
    }

    used_ids = set()

    for index, item in enumerate(items):

        if not isinstance(item, dict):
            raise ValueError(
                f"Item pada index {index} harus berupa dictionary"
            )

        missing_fields = required_fields - item.keys()

        if missing_fields:
            raise ValueError(
                f"Item index {index} kehilangan field: {missing_fields}"
            )

        item_id = item["id"]

        if not isinstance(item_id, str) or not item_id.strip():
            raise ValueError(
                f"ID pada index {index} tidak valid"
            )

        if item_id in used_ids:
            raise ValueError(
                f"ID duplikat ditemukan: {item_id}"
            )

        used_ids.add(item_id)

        for field in ["kategori", "deskripsi", "foto", "waktu_dibuat"]:

            if not isinstance(item[field], str):
                raise ValueError(
                    f"Field {field} harus berupa string"
                )

            if not item[field].strip():
                raise ValueError(
                    f"Field {field} tidak boleh kosong"
                )

            if item["kategori"] not in ALLOWED_KATEGORI:
                raise ValueError(
                    f"Kategori tidak valid pada item {item_id}: "
                    f"{item['kategori']}"
                )

        try:
            datetime.fromisoformat(item["waktu_dibuat"])
        except ValueError:
            raise ValueError(
                f"Format waktu tidak valid pada item {item_id}"
            )


def load_items():

    # Membuat file JSON awal jika belum tersedia
    if not DATA_FILE.exists():
        save_items([])

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            items = json.load(file)

    except json.JSONDecodeError as error:
        raise ValueError(
            "File items.json memiliki format JSON yang rusak"
        ) from error

    _validate_items(items)

    return items


def save_items(items):

    # Validasi sebelum menyimpan
    _validate_items(items)

    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    temp_path = None

    try:
        # Membuat temporary file dengan nama unik
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=DATA_FILE.parent,
            prefix=f".{DATA_FILE.name}.",
            suffix=".tmp",
            delete=False
        ) as temp_file:

            temp_path = Path(temp_file.name)

            # Menulis data JSON
            json.dump(
                items,
                temp_file,
                indent=4,
                ensure_ascii=False
            )

            # Memastikan buffer diteruskan
            temp_file.flush()

            # Meminta sinkronisasi data file
            os.fsync(temp_file.fileno())

        # Mengganti file utama secara atomic
        os.replace(temp_path, DATA_FILE)

        temp_path = None

    finally:
        # Membersihkan temporary file jika masih tersisa
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()
