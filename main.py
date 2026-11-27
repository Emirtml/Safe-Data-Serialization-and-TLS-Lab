import zlib

MAX_OUTPUT = 100_000


def safe_decompress(data: bytes) -> bytes:
    decompressor = zlib.decompressobj()

    result = decompressor.decompress(
        data,
        MAX_OUTPUT + 1
    )

    if len(result) > MAX_OUTPUT:
        raise ValueError("Veri boyutu sınırı aşıldı")

    if decompressor.unconsumed_tail:
        raise ValueError("Sıkıştırılmış veri sınırı aşıyor")

    remaining = MAX_OUTPUT + 1 - len(result)
    result += decompressor.flush(remaining)

    if len(result) > MAX_OUTPUT:
        raise ValueError("Veri boyutu sınırı aşıldı")

    if not decompressor.eof:
        raise ValueError("Eksik veya sınırı aşan veri")

    if decompressor.unused_data:
        raise ValueError("Beklenmeyen ek veri")

    return result


if __name__ == "__main__":
    # 1. Senaryo: Güvenli sınır (100.000 byte) altında veri açma
    message = b"SIBERGUVENLIK!" * 5000  # 14 * 5000 = 70.000 byte
    compressed = zlib.compress(message)

    print("Orijinal boyut:", len(message))
    print("Sıkıştırılmış boyut:", len(compressed))

    result = safe_decompress(compressed)
    print("Açılmış boyut:", len(result))

    # 2. Senaryo: Zip Bomb testi (Sınırı aşan veri)
    try:
        bomb_message = b"SIBERGUVENLIK!" * 8000  # 112.000 byte > 100.000
        bomb_compressed = zlib.compress(bomb_message)
        safe_decompress(bomb_compressed)
    except ValueError as e:
        print("Saldırı engellendi ->", e)