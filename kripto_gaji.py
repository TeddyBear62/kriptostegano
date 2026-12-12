import os
from cryptography.fernet import Fernet


def jalankan_kriptografi(
    csv_path: str = "data_gaji_fiktif.csv",
    enc_path: str = "gaji_terenkripsi.bin",
    dec_path: str = "gaji_dekripsi.csv",
    key_path: str = "kunci_fernet.key",
) -> bytes:
    if os.path.exists(key_path):
        with open(key_path, "rb") as kf:
            key = kf.read().strip()
    else:
        key = Fernet.generate_key()
        with open(key_path, "wb") as kf:
            kf.write(key)

    cipher = Fernet(key)

    with open(csv_path, "rb") as f:
        plaintext = f.read()

    ciphertext = cipher.encrypt(plaintext)
    with open(enc_path, "wb") as f:
        f.write(ciphertext)

    decrypted = cipher.decrypt(ciphertext)
    with open(dec_path, "wb") as f:
        f.write(decrypted)

    print("Enkripsi & dekripsi selesai.")
    print(f"Key disimpan di : {key_path}")
    print(f"Ciphertext      : {enc_path}")
    print(f"Hasil dekripsi  : {dec_path}")
    return key


if __name__ == "__main__":
    jalankan_kriptografi()
