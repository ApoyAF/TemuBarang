
import json
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "items.json"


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

        # Memastikan setiap item berbentuk dictionary
        if not isinstance(item, dict):
            raise ValueError(
                f"Item pada index {index} harus berupa dictionary"
            )

        # Memastikan semua field tersedia
        missing_fields = required_fields - item.keys()

        if missing_fields:
            raise ValueError(
                f"Item index {index} kehilangan field: {missing_fields}"
            )

        # Memastikan ID berupa string dan tidak kosong
        item_id = item["id"]

        if not isinstance(item_id, str) or not item_id.strip():
            raise ValueError(
                f"ID pada index {index} tidak valid"
            )

        # Memastikan ID tidak duplikat
        if item_id in used_ids:
            raise ValueError(
                f"ID duplikat ditemukan: {item_id}"
            )

        used_ids.add(item_id)

        # Memeriksa tipe data field lainnya
        for field in ["kategori", "deskripsi", "foto", "waktu_dibuat"]:

            if not isinstance(item[field], str):
                raise ValueError(
                    f"Field {field} harus berupa string"
                )

            if not item[field].strip():
                raise ValueError(
                    f"Field {field} tidak boleh kosong"
                )

        # Memeriksa format tanggal
        try:
            datetime.fromisoformat(item["waktu_dibuat"])
        except ValueError:
            raise ValueError(
                f"Format waktu tidak valid pada item {item_id}"
            )


def load_items():

    if not DATA_FILE.exists():
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        DATA_FILE.write_text("[]", encoding="utf-8")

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

    # Simpan sementara sebelum mengganti file utama
    temp_file = DATA_FILE.with_suffix(".tmp")

    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(
            items,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Mengganti file utama setelah penulisan berhasil
    temp_file.replace(DATA_FILE)
