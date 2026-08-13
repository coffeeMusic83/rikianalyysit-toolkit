"""
Tekstipohjainen riskiluokittelija — oppimisdemo.

Näyttää perustekniikan, jota käytetään mm. rekrytointi-ilmoitusten
riskianalyysissä: TF-IDF-piirteet + logistinen regressio.
Tämä EI ole tuotantovalmis eikä tarkoitettu oikean sisällön luokitteluun
sellaisenaan — se on opetuskappale mallin rakentamisesta.

Oikeassa käytössä tällaisen mallin kouluttamiseen tarvittaisiin
asiantuntijoiden (esim. Polaris Project, Thorn) validoimaa dataa ja
huolellista arviointia vääristä positiivisista/negatiivisista, koska
virheelliset luokittelut voivat johtaa vääriin syytöksiin tai
todellisten uhrien jäämiseen huomaamatta.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import pandas as pd
import joblib


def train(df: pd.DataFrame):
    X_train, X_test, y_train, y_test = train_test_split(
        df["text"], df["label"], test_size=0.25, random_state=42, stratify=df["label"]
    )

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=2)
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    clf = LogisticRegression(max_iter=1000, class_weight="balanced")
    clf.fit(X_train_vec, y_train)

    preds = clf.predict(X_test_vec)
    report = classification_report(y_test, preds, target_names=["normaali", "riski"])
    print(report)

    joblib.dump((vectorizer, clf), "risk_model.joblib")
    return vectorizer, clf, report


def score_text(text: str, vectorizer, clf):
    vec = vectorizer.transform([text])
    prob = clf.predict_proba(vec)[0][1]
    return round(float(prob), 3)


def top_risk_words(vectorizer, clf, n=15):
    """Näyttää mitkä sanat/fraasit mallin mielestä viittaavat riskiin.
    Tärkeää läpinäkyvyyden kannalta — malli ei saa olla musta laatikko."""
    feature_names = vectorizer.get_feature_names_out()
    coefs = clf.coef_[0]
    top_idx = coefs.argsort()[-n:][::-1]
    return [(feature_names[i], round(float(coefs[i]), 3)) for i in top_idx]


if __name__ == "__main__":
    df = pd.read_csv("synthetic_listings.csv")
    vectorizer, clf, report = train(df)

    print("\nMallin mielestä eniten riskiin viittaavat ilmaisut:")
    for word, weight in top_risk_words(vectorizer, clf):
        print(f"  {word}: {weight}")

    # Vakiotermi (bias/intercept) - mallin "lähtöoletus" ilman piirteitä
    b = clf.intercept_[0]
    print(f"\nVakiotermi b = {round(float(b), 3)}")
    print(f"(Jos kaikki piirteet olisivat 0, riskitodennäköisyys olisi silti "
          f"1/(1+e^(-b)) = {round(1/(1+2.71828**(-b)), 3)})")

    example = "nopea rekrytointi ulkomaille, passi jää meille säilytykseen"
    print(f"\nEsimerkkiteksti riskipisteet: {score_text(example, vectorizer, clf)}")
