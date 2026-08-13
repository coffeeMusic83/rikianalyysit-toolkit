"""
Dashboard — kokoaa tekstiluokittelun ja verkostoanalyysin
yhdeksi selkeäksi näkymäksi. Aja: streamlit run dashboard.py

Käyttää synteettistä dataa (synthetic_data.py). Tämä on
esittelytyökalu portfoliota varten, ei tuotantojärjestelmä.
"""

import streamlit as st
import pandas as pd
from pathlib import Path

from synthetic_data import generate_listings
from data_loader import load_from_csv
from risk_classifier import train, score_text, top_risk_words
from network_analysis import build_graph, find_suspicious_clusters, draw_graph

st.set_page_config(page_title="Riskianalyysi-demo", layout="wide")

st.title("Riskianalyysityökalun demo (synteettinen data)")
st.caption(
    "Tämä on oppimis- ja portfoliotarkoitukseen rakennettu demo. "
    "Kaikki data on keinotekoisesti generoitua, ei oikeita ilmoituksia."
)

if "df" not in st.session_state:
    # HUOM: oikeaa dataa käytettäessä tämä rivi korvataan:
    #   st.session_state.df = load_from_csv("oikea_data.csv")
    # ks. README.md kohta "Oikean datan käyttöönotto"
    st.session_state.df = generate_listings(300)

df = st.session_state.df

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("1. Datasetti")
    st.write(f"{len(df)} synteettistä riviä")
    st.dataframe(df.head(10), use_container_width=True)

with col2:
    st.subheader("2. Tekstiluokittelija")
    if st.button("Kouluta malli"):
        with st.spinner("Koulutetaan..."):
            vectorizer, clf, report = train(df)
            st.session_state.vectorizer = vectorizer
            st.session_state.clf = clf
        st.text(report)

    if "clf" in st.session_state:
        st.write("Mallin tärkeimmät riski-indikaattorit:")
        words = top_risk_words(st.session_state.vectorizer, st.session_state.clf)
        st.table(pd.DataFrame(words, columns=["ilmaisu", "paino"]))

        example = st.text_input("Kokeile omaa tekstiä:", "houkutteleva palkka ulkomailla, ei sopimusta ennen lähtöä")
        if example:
            score = score_text(example, st.session_state.vectorizer, st.session_state.clf)
            st.metric("Riskipisteet (0-1)", score)

st.divider()
st.subheader("3. Verkostoanalyysi")
G = build_graph(df)
clusters = find_suspicious_clusters(G)
st.write(f"Graafi: {G.number_of_nodes()} solmua, {G.number_of_edges()} yhteyttä")
st.write(f"Löydetty {len(clusters)} yhteystietoa, jotka linkittyvät {'>='}3 ilmoitukseen:")
for node, neighbors in clusters:
    st.write(f"- **{node}** → {len(neighbors)} ilmoitusta: {neighbors}")

if st.button("Piirrä verkostograafi"):
    draw_graph(G, out_path="network.png")
    st.image("network.png")

st.divider()
st.info(
    "Oikeassa käytössä tällaisia työkaluja rakennetaan ja käytetään "
    "yhteistyössä asiantuntijajärjestöjen kanssa (esim. Polaris Project, "
    "Thorn, Tech Against Trafficking) ja tulokset ohjataan viranomaisille, "
    "ei julkaista sellaisenaan."
)
