from items.storage import load_items, save_items


# 1. Membaca data awal
items = load_items()

print("Data awal:", items)


# 2. Menambahkan data simulasi
barang_baru = {
    "id": "test123",
    "kategori": "elektronik",
    "deskripsi": "Laptop ASUS warna silver",
    "foto": "items/test123.jpg",
    "waktu_dibuat": "2026-11-30T10:30:00"
}

items.append(barang_baru)


# 3. Menyimpan data
save_items(items)

print("Data berhasil disimpan!")


# 4. Membaca ulang data
hasil = load_items()

print("Data setelah disimpan:", hasil)


# 5. Menghapus data simulasi
hasil = [
    item for item in hasil
    if item["id"] != "test123"
]

save_items(hasil)

print("Data simulasi berhasil dihapus!")
