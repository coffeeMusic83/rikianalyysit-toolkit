"""
Datan lataamisen rajapintakerros.

TARKOITUS: Tämä tiedosto erottaa "mistä data tulee" siitä "miten
dataa analysoidaan" (risk_classifier.py, network_analysis.py,
image_dedup.py). Näin datalähteen voi vaihtaa synteettisestä
oikeaan ilman että analyysikoodiin tarvitsee koskea lainkaan -
kunhan uusi lähde palauttaa datan samassa muodossa.

TÄRKEÄÄ ENNEN OIKEAN DATAN KÄYTTÖÖNOTTOA:
Oikean datan käyttö (esim. rekrytointi-ilmoitukset, yhteystiedot)
vaatii lain mukaisen käsittelyperusteen (GDPR), organisaation joka
vastaa tietosuojasta, ja useimmiten viranomaisen tai järjestön
myöntämän luvan/kumppanuuden. Tämä tiedosto EI sisällä mitään
verkkokaapinta- tai datankeräyslogiikkaa - se olettaa, että data
on jo laillisesti kerätty ja saatavilla jostain lähteestä (CSV,
tietokanta, sisäinen API).

VAADITTU DATAMUOTO (schema):
Riippumatta lähteestä, load_dataset() palauttaa Pandas DataFramen
jossa on seuraavat sarakkeet - näihin nimiin ja tyyppeihin muut
moduulit (risk_classifier.py, network_analysis.py) viittaavat suoraan:

  id      : int tai str  - yksilöllinen tunniste jokaiselle riville
  text    : str           - analysoitava teksti
  phone   : str tai None  - yhteystieto (voi puuttua)
  email   : str tai None  - yhteystieto (voi puuttua)
  label   : int (0/1)     - VAIN jos opetetaan mallia uudelleen; jätetään
                             pois jos käytetään jo koulutettua mallia
                             (ks. risk_classifier.py: joblib.load)

Jos oikea lähde tuottaa eri sarakenimiä, tehdään muunnos TÄSSÄ
tiedostossa (esim. rename-kutsulla) - ei muuteta analyysikoodia.
"""

import pandas as pd
from pathlib import Path


def load_from_csv(path: str) -> pd.DataFrame:
    """Yksinkertaisin tapaus: data on jo valmiiksi oikeassa
    CSV-muodossa (esim. organisaation omasta tietokannasta
    vietynä). Tätä käytetään myös synteettisen datan lataamiseen."""
    df = pd.read_csv(path)
    _validate_schema(df)
    return df


def load_from_internal_api(endpoint_url: str, api_key_env_var: str) -> pd.DataFrame:
    """MALLIPOHJA sisäisen, luvanvaraisen API:n käyttöön - EI toimiva
    sellaisenaan, koska se vaatii oikean organisaation API:n.

    Tarkoitettu tilanteeseen, jossa data tulee esim. organisaation
    omasta CRM:stä tai tapausten hallintajärjestelmästä, ja johon
    on asianmukainen käyttöoikeus.
    """
    import os
    import requests  # lisätään requirements.txt:hen jos käytetään tätä

    api_key = os.environ.get(api_key_env_var)
    if not api_key:
        raise RuntimeError(
            f"Ympäristömuuttuja {api_key_env_var} puuttuu. "
            "Ei koskaan kovakoodata API-avaimia tiedostoon."
        )

    response = requests.get(
        endpoint_url,
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=30,
    )
    response.raise_for_status()
    df = pd.DataFrame(response.json())

    # Esimerkki sarakkeiden uudelleennimeämisestä, jos lähde-API
    # käyttää eri nimiä kuin oma schema:
    # df = df.rename(columns={"case_id": "id", "description": "text"})

    _validate_schema(df)
    return df


def _validate_schema(df: pd.DataFrame):
    """Varmistaa, että data täyttää muiden moduulien odottaman
    muodon ennen kuin sitä syötetään analyysiin."""
    required = {"id", "text"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(
            f"Datasta puuttuu pakolliset sarakkeet: {missing}. "
            f"Löytyneet sarakkeet: {list(df.columns)}"
        )
    if df["text"].isna().any():
        raise ValueError("'text'-sarakkeessa on tyhjiä arvoja - tarkistetaan lähdedata.")


if __name__ == "__main__":
    # Esimerkkikäyttö synteettisellä datalla
    df = load_from_csv("synthetic_listings.csv")
    print(f"Ladattu {len(df)} riviä, sarakkeet: {list(df.columns)}")
