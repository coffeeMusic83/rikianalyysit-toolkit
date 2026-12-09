"""
Kuvien duplikaattitunnistus perceptual hashingilla — oppimisdemo.

Sama perustekniikka kuin esim. PhotoDNA:ssa tai Marinus Analyticsin
Traffic Jam -työkalussa: lasketaan kuvalle "sormenjälki" (hash), joka
pysyy samankaltaisena vaikka kuvaa on hieman muokattu (rajattu,
pakattu, väriä säädetty). Näin voidaan tunnistaa sama kuva eri
lähteistä/ilmoituksista ilman että kuvan tarvitsee olla pikselilleen
identtinen.

Tämä versio toimii mille tahansa kuvakansiolle — käytetään omia,
laillisia testikuvia (esim. omia valokuvia) kokeiluun. EI ole
tarkoitettu oikean, arkaluontoisen kuvamateriaalin käsittelyyn.
"""

import imagehash
from PIL import Image
from pathlib import Path
from itertools import combinations


def compute_hashes(folder: str):
    hashes = {}
    for path in Path(folder).glob("*"):
        if path.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            continue
        try:
            img = Image.open(path)
            hashes[str(path)] = imagehash.phash(img)
        except Exception as e:
            print(f"Ohitettu {path}: {e}")
    return hashes


def find_near_duplicates(hashes: dict, threshold: int = 8):
    """Palauttaa parit joiden hash-etäisyys (Hamming distance) on pieni
    -> todennäköisesti sama tai hyvin samankaltainen kuva."""
    matches = []
    for (path_a, hash_a), (path_b, hash_b) in combinations(hashes.items(), 2):
        distance = hash_a - hash_b
        if distance <= threshold:
            matches.append((path_a, path_b, distance))
    return sorted(matches, key=lambda x: x[2])


if __name__ == "__main__":
    import sys
    folder = sys.argv[1] if len(sys.argv) > 1 else "./sample_images"
    hashes = compute_hashes(folder)
    print(f"Laskettu hash {len(hashes)} kuvalle kansiosta {folder}")

    matches = find_near_duplicates(hashes)
    if matches:
        print("\nMahdolliset duplikaatit (pienempi etäisyys = samankaltaisempi):")
        for a, b, dist in matches:
            print(f"  {a}  <->  {b}   (etäisyys: {dist})")
    else:
        print("Ei löytynyt samankaltaisia kuvia annetulla kynnysarvolla.")
