"""
Synteettisen harjoitusdatan generaattori.

TÄRKEÄÄ: Tämä tuottaa täysin keksittyä, satunnaisesti generoitua dataa
oppimistarkoituksiin. Mitään oikeita ilmoituksia, henkilöitä tai
tapahtumia ei käytetä. Tarkoitus on harjoitella tekstiluokittelun,
kuva-analyysin ja verkostoanalyysin TEKNIIKKAA turvallisella datalla,
ei rakentaa työkalua oikean sisällön keräämiseen.
"""

import random
import pandas as pd
from faker import Faker

fake = Faker("fi_FI")
random.seed(42)

# Esimerkkejä TUTKIMUSKIRJALLISUUDESSA (esim. Polaris Project, ILO-raportit)
# mainituista kielellisistä riskitekijöistä ihmiskauppaan liittyvissä
# rekrytointi-ilmoituksissa. Nämä ovat YLEISIÄ PATTERNEJA, ei aitoja
# lainauksia mistään oikeasta ilmoituksesta.
RISK_PATTERNS = [
    "nopea rekrytointi, ei kokemusta vaadita, matkat ja majoitus järjestetään",
    "passi säilytetään turvallisuussyistä työnantajan hallussa",
    "palkka maksetaan vasta kun matka- ja majoituskulut on kuitattu",
    "työ ulkomailla, lähtö heti, ei tarvitse kertoa perheelle etukäteen",
    "houkutteleva palkka, ei sopimusta ennen paikan päälle saapumista",
    "kuljetus järjestetään, älä huoli asiakirjoista me hoidamme ne",
]

NORMAL_PATTERNS = [
    "haemme osa-aikaista myyjää liikkeeseemme, työsopimus ja perehdytys",
    "kesätyöpaikka tarjolla, palkka työehtosopimuksen mukaan",
    "etätyömahdollisuus, haastattelu Teamsissa ensi viikolla",
    "haemme kokenutta kokkia ravintolaamme, hyvät työsuhde-edut",
    "harjoittelupaikka tarjolla opiskelijalle, ohjaaja nimetään",
    "avoin työpaikka asiakaspalveluun, koulutus järjestetään paikan päällä",
]


def generate_listings(n=300):
    rows = []
    for i in range(n):
        is_risk = random.random() < 0.3
        base = random.choice(RISK_PATTERNS if is_risk else NORMAL_PATTERNS)
        text = f"{base}. {fake.sentence(nb_words=8)}"
        rows.append({
            "id": i,
            "text": text,
            "phone": fake.phone_number() if random.random() < 0.7 else None,
            "email": fake.email() if random.random() < 0.5 else None,
            "city": fake.city(),
            "label": int(is_risk),  # opetusdatan "oikea vastaus" demoa varten
        })

    # Simuloidaan sitä, että osa numeroista/sähköposteista toistuu eri
    # ilmoituksissa (todellisuudessa tämä voi viitata organisoituun
    # toimintaan) — tuotetaan muutama keinotekoinen klusteri
    shared_phone = fake.phone_number()
    shared_email = fake.email()
    for idx in random.sample(range(n), 8):
        if random.random() < 0.5:
            rows[idx]["phone"] = shared_phone
        else:
            rows[idx]["email"] = shared_email

    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = generate_listings()
    df.to_csv("synthetic_listings.csv", index=False)
    print(f"Luotu {len(df)} synteettistä riviä -> synthetic_listings.csv")
    print(df.head())
