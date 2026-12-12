from PIL import Image


def text_to_bits(text: str) -> str:
    return "".join(f"{byte:08b}" for byte in text.encode("utf-8"))


def bits_to_text(bits: str) -> str:
    chars = [bits[i : i + 8] for i in range(0, len(bits), 8)]
    return bytes(int(b, 2) for b in chars if len(b) == 8).decode(
        "utf-8", errors="ignore"
    )


def embed_lsb(cover_path: str, stego_path: str, secret_text: str) -> None:
    img = Image.open(cover_path).convert("RGB")
    delimiter = "1111111111111110"
    payload_bits = text_to_bits(secret_text) + delimiter

    pixels = list(img.getdata())
    max_bits = len(pixels) * 3
    if len(payload_bits) > max_bits:
        raise ValueError("Payload terlalu besar untuk kapasitas gambar ini.")

    new_pixels = []
    bit_idx = 0
    for r, g, b in pixels:
        channels = [r, g, b]
        for i in range(3):
            if bit_idx < len(payload_bits):
                channels[i] = (channels[i] & ~1) | int(payload_bits[bit_idx])
                bit_idx += 1
        new_pixels.append(tuple(channels))

    stego_img = Image.new("RGB", img.size)
    stego_img.putdata(new_pixels)
    stego_img.save(stego_path, format="PNG")


def extract_lsb(stego_path: str) -> str:
    img = Image.open(stego_path).convert("RGB")
    delimiter = "1111111111111110"
    bits = []
    for r, g, b in img.getdata():
        for val in (r, g, b):
            bits.append(str(val & 1))
            joined = "".join(bits)
            if joined.endswith(delimiter):
                return bits_to_text(joined[: -len(delimiter)])
    return ""
