# Riskianalyysityökalut — oppimisprojekti

Portfolio-/harjoitteluprojekti, joka demonstroi tekniikoita, joita
käytetään ihmiskaupan torjuntaan tähtäävissä työkaluissa. **Kaikki data
on synteettistä (keksittyä)** — projektissa ei käsitellä eikä kerätä
oikeita ilmoituksia, henkilötietoja tai kuvia.

## Miksi synteettinen data?

Oikean tiedon kerääminen ja käsittely tällä alueella vaatii yhteistyötä
asiantuntijaorganisaatioiden ja lainvalvonnan kanssa — yksittäisen
kehittäjän ei tule kaapia tai tallentaa oikeita ilmoituksia tai kuvia.
Tämä projekti opettaa **tekniikan**, jotta osaaminen on valmiina, kun
liityt oikeaan hankkeeseen (ks. alla).

## Moduulit

| Tiedosto | Mitä opettaa |
|---|---|
| `synthetic_data.py` | Harjoitusdatan generointi (Faker) |
| `data_loader.py` | Datan lataamisen rajapinta — erottaa datalähteen analyysilogiikasta, ks. alla "Oikean datan käyttöönotto" |
| `risk_classifier.py` | Tekstiluokittelu: TF-IDF + logistinen regressio, mallin selitettävyys |
| `image_dedup.py` | Kuvien perceptual hashing -pohjainen duplikaattitunnistus |
| `network_analysis.py` | Graafipohjainen entiteettien klusterointi (networkx) |
| `dashboard.py` | Kaiken kokoava Streamlit-käyttöliittymä |

## Asennus (GitHubista)

```bash
git clone https://github.com/KAYTTAJANIMI/riskianalyysi-toolkit.git
cd riskianalyysi-toolkit
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Käyttö

```bash
python synthetic_data.py       # luo synthetic_listings.csv
python risk_classifier.py      # kouluttaa ja testaa mallin
python network_analysis.py     # löytää klustereita, piirtää verkoston
python image_dedup.py sample_images   # kuvatunnistus

streamlit run dashboard.py     # koko demo yhdessä näkymässä
```

## Seuraavat askeleet — oikeaan työhön mukaan

Kun tekniikka on hallussa, tehokkain tapa auttaa oikeasti on liittyä
olemassa oleviin hankkeisiin, joilla on jo pääsy oikeaan dataan ja
yhteydet viranomaisiin:

- **Tech Against Trafficking** – teknologia-alan koalitio
- **Thorn** – lastensuojelu- ja anti-trafficking-teknologia, Spotlight-työkalu
- **Marinus Analytics (Traffic Jam)** – kaupallinen esimerkki alan teknologiasta
- **DataKind** – yhdistää data-osaajia järjestöihin ("data for good")
- Kansalliset ihmiskaupan uhrien auttamisjärjestelmät ja poliisin vihjepalvelut

Suomessa epäilyistä voi ilmoittaa myös suoraan poliisille tai
Ihmiskaupan uhrien auttamisjärjestelmälle.

## Oman kopion vieminen GitHubiin

1. Luo tyhjä repositorio GitHubissa (älä lisää README/gitignore/lisenssiä siellä, ne ovat jo tässä)
2. Aja paikallisesti tämän kansion sisällä:

```bash
git init
git add .
git commit -m "Ensimmäinen versio: riskianalyysityökalut"
git branch -M main
git remote add origin https://github.com/KAYTTAJANIMI/REPON-NIMI.git
git push -u origin main
```

`.gitignore` huolehtii siitä, ettei generoitua dataa (`synthetic_listings.csv`), koulutettua mallia (`risk_model.joblib`) tai muita väliaikaistiedostoja päädy vahingossa repositorioon — ne syntyvät uudestaan skriptejä ajamalla.

## Oikean datan käyttöönotto

**Lue tämä ennen kuin vaihdat synteettisen datan oikeaan.** Oikean
datan käyttö vaatii aina asianmukaisen käsittelyperusteen (GDPR),
useimmiten viranomaisen tai järjestön kanssa tehdyn yhteistyön/luvan.
Tämä repositorio ei sisällä eikä tarjoa mitään verkkokaapinta- tai
datankeräyslogiikkaa — se olettaa, että data on jo laillisesti
kerätty ja saatavilla.

**Mikä koodissa muuttuu, kun data on saatavilla:**

Kaikki datan lataus on eristetty tiedostoon `data_loader.py`.
Muuta analyysikoodia (`risk_classifier.py`, `network_analysis.py`,
`image_dedup.py`, `dashboard.py`) **ei tarvitse koskea**, kunhan
uusi data noudattaa samaa muotoa (schema on dokumentoitu
`data_loader.py`:n alussa: sarakkeet `id`, `text`, valinnaisesti
`phone`, `email`, `label`).

Vaihtoehto A — data on jo CSV-tiedostona (esim. viety organisaation
omasta järjestelmästä):
```python
from data_loader import load_from_csv
df = load_from_csv("polku/oikeaan_dataan.csv")
```

Vaihtoehto B — data haetaan organisaation sisäisestä, luvanvaraisesta
API:sta: käytä `data_loader.py`:n `load_from_internal_api()`-funktiota
mallipohjana ja mukauta se kyseisen organisaation API:n mukaiseksi.
API-avain luetaan aina ympäristömuuttujasta, ei koskaan kovakoodata
tiedostoon.

`dashboard.py`:ssä rivi
```python
st.session_state.df = generate_listings(300)
```
korvataan tällöin
```python
st.session_state.df = load_from_csv("polku/oikeaan_dataan.csv")
```

**Lisäksi ennen tuotantokäyttöä:**
- Kouluta `risk_classifier.py`:n malli uudelleen asiantuntijoiden
  validoimalla datalla — synteettisellä datalla koulutettu malli ei
  ole tarkka oikeaan käyttöön
- Lisää ilmoituskanava, joka ohjaa löydökset suojatusti asiantuntijan
  arvioitavaksi (tämä demo vain näyttää tulokset dashboardilla, ei
  raportoi mihinkään)
- Varmista tietoturva (pääsynhallinta, salaus levossa/siirrossa) ennen
  kuin mitään henkilötietoja tallennetaan

## Eettinen huomio

Tämäntyyppiset mallit voivat tuottaa vääriä positiivisia ja negatiivisia
tuloksia. Oikeassa käytössä tulokset eivät koskaan saa olla ainoa
päätöksentekoperuste — ne ohjataan aina asiantuntijoiden arvioitavaksi.
