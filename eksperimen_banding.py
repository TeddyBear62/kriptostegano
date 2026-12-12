import hashlib
import os
from cryptography.fernet import Fernet
from PIL import Image
from kripto_gaji import jalankan_kriptografi
from stego_laporan import embed_lsb, extract_lsb


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()


def info_file(label: str, path: str) -> None:
    if not os.path.exists(path):
        print(f"[{label}] {path} -> FILE TIDAK DITEMUKAN")
        return
    size = os.path.getsize(path)
    digest = sha256_file(path)
    print(f"[{label}] {path}")
    print(f"    Ukuran   : {size} bytes")
    print(f"    SHA-256  : {digest}")


def bandingkan_kriptografi(
    csv_path: str, enc_path: str, dec_path: str, key: bytes
) -> None:
    print("\n=== 1. PERBANDINGAN KRIPTOGRAFI (DATA GAJI FIKTIF) ===")
    info_file("Plaintext", csv_path)
    info_file("Ciphertext", enc_path)
    info_file("Hasil Dekripsi", dec_path)

    with open(csv_path, "rb") as f:
        asli = f.read()
    with open(enc_path, "rb") as f:
        terenkripsi = f.read()
    with open(dec_path, "rb") as f:
        dekripsi = f.read()

    print(f"Plaintext identik dengan hasil dekripsi kunci benar? {asli == dekripsi}")
    print("Cuplikan ciphertext (awal 80 byte):", terenkripsi[:80])

    # Uji dekripsi dengan kunci yang tersimpan
    try:
        Fernet(key).decrypt(terenkripsi)
        print("Uji kunci benar: BERHASIL")
    except Exception as e:
        print(f"Uji kunci benar: GAGAL ({type(e).__name__})")

    # Uji kunci salah
    kunci_salah = Fernet.generate_key()
    try:
        Fernet(kunci_salah).decrypt(terenkripsi)
        print("Uji kunci salah: BERHASIL (seharusnya gagal)")
    except Exception as e:
        print(f"Uji kunci salah: GAGAL sesuai harapan ({type(e).__name__})")


def bandingkan_steganografi(
    cover_png: str,
    stego_png: str,
    payload_text: str,
) -> None:
    print("\n=== 2. PERBANDINGAN STEGANOGRAFI (GAMBAR LAPORAN) ===")
    embed_lsb(cover_png, stego_png, payload_text)

    info_file("Cover Asli (PNG)", cover_png)
    info_file("Stego Image (PNG)", stego_png)

    hasil_utuh = extract_lsb(stego_png)
    print(f"Ekstrak dari PNG utuh berhasil & sesuai payload? {hasil_utuh == payload_text}")

    # Uji kondisi pembanding: konversi/kompres ke JPG lalu coba ekstrak lagi
    stego_jpg = "laporan_stego_kompres.jpg"
    Image.open(stego_png).convert("RGB").save(stego_jpg, format="JPEG", quality=85)
    info_file("Stego setelah simpan JPG (quality=85)", stego_jpg)

    try:
        hasil_jpg = extract_lsb(stego_jpg)
        cocok = hasil_jpg == payload_text
        print(f"Ekstrak dari JPG cocok dengan payload? {cocok}")
        if not cocok:
            print("Cuplikan hasil ekstrak JPG (rusak/terpotong):", repr(hasil_jpg[:80]))
    except Exception as e:
        print(f"Ekstrak dari JPG error/gagal: {type(e).__name__} - {e}")


if __name__ == "__main__":
    csv_asli = "data_gaji_fiktif.csv"
    file_enc = "gaji_terenkripsi.bin"
    file_dec = "gaji_dekripsi.csv"
    file_key = "kunci_fernet.key"
    cover = "laporan_asli.png"
    stego = "laporan_stego.png"

    if os.path.exists(csv_asli):
        key = jalankan_kriptografi(csv_asli, file_enc, file_dec, file_key)
        bandingkan_kriptografi(csv_asli, file_enc, file_dec, key)
    else:
        print("Catatan: buat dulu data_gaji_fiktif.csv.")

    if os.path.exists(cover):
        sample_payload = "REKAP_GAJI_FIKTIF|DIVISI_IT|TOTAL_5_KARYAWAN"
        bandingkan_steganografi(cover, stego, sample_payload)
    else:
        print("Catatan: siapkan gambar laporan_asli.png terlebih dahulu.")
