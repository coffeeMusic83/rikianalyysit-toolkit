"""
Verkostoanalyysi — oppimisdemo.

Ajatus: jos sama puhelinnumero tai sähköposti esiintyy useassa eri
ilmoituksessa/paikassa, se voi viitata organisoituun toimintaan
(yksi taho hallinnoi useita "ilmoituksia"). Tämä on yksi keskeisistä
tekniikoista, joita mm. Marinus Analytics ja lainvalvonta käyttävät
kuvioiden löytämiseen suurista datamassoista.

Rakennetaan graafi (networkx), jossa solmuina ovat ilmoitukset ja
yhteystiedot, ja etsitään klustereita.
"""

import networkx as nx
import pandas as pd
import matplotlib.pyplot as plt


def build_graph(df: pd.DataFrame) -> nx.Graph:
    G = nx.Graph()
    for _, row in df.iterrows():
        listing_node = f"ilmoitus_{row['id']}"
        G.add_node(listing_node, type="listing", risk=row.get("label", 0))
        if pd.notna(row.get("phone")):
            phone_node = f"puh_{row['phone']}"
            G.add_node(phone_node, type="phone")
            G.add_edge(listing_node, phone_node)
        if pd.notna(row.get("email")):
            email_node = f"email_{row['email']}"
            G.add_node(email_node, type="email")
            G.add_edge(listing_node, email_node)
    return G


def find_suspicious_clusters(G: nx.Graph, min_listings=3):
    """Etsii yhteystietoja (puhelin/email), jotka linkittyvät moneen
    eri ilmoitukseen — mahdollinen merkki organisoidusta toiminnasta."""
    clusters = []
    for node, data in G.nodes(data=True):
        if data.get("type") in ("phone", "email"):
            neighbors = list(G.neighbors(node))
            if len(neighbors) >= min_listings:
                clusters.append((node, neighbors))
    return clusters


def draw_graph(G: nx.Graph, out_path="network.png"):
    plt.figure(figsize=(10, 8))
    colors = []
    for _, data in G.nodes(data=True):
        if data.get("type") == "listing":
            colors.append("tomato" if data.get("risk") else "lightblue")
        elif data.get("type") == "phone":
            colors.append("gold")
        else:
            colors.append("mediumseagreen")

    pos = nx.spring_layout(G, seed=42, k=0.4)
    nx.draw(G, pos, node_color=colors, node_size=120, with_labels=False, edge_color="#ccc")
    plt.title("Ilmoitus- ja yhteystietoverkosto (synteettinen data)")
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    print(f"Graafi tallennettu: {out_path}")


if __name__ == "__main__":
    df = pd.read_csv("synthetic_listings.csv")
    G = build_graph(df)
    print(f"Graafissa {G.number_of_nodes()} solmua, {G.number_of_edges()} yhteyttä")

    clusters = find_suspicious_clusters(G)
    print(f"\nLöydetty {len(clusters)} epäilyttävää klusteria (sama yhteystieto {'>='}3 ilmoituksessa):")
    for node, neighbors in clusters:
        print(f"  {node} -> yhdistetty ilmoituksiin: {neighbors}")

    draw_graph(G)
