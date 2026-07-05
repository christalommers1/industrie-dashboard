import streamlit as st
import geopandas as gpd
from sqlalchemy import create_engine
from urllib.parse import quote_plus
import folium
from streamlit_folium import st_folium

# ===== DATABASE =====

password = quote_plus(st.secrets["DB_PASSWORD"])

engine = create_engine(
    f"postgresql+psycopg2://neondb_owner:{password}@ep-twilight-queen-asm0waua-pooler.c-4.eu-central-1.aws.neon.tech/neondb?sslmode=require"
)

# ===== DATA OPHALEN =====


gdf = gpd.read_postgis(
    "SELECT * FROM industrie",
    engine,
    geom_col="geom"
)


# ===== DASHBOARD =====

st.title("Bedrijventerreinen Altena")

st.metric(
    "Aantal industriegebieden",
    len(gdf)
)

# ===== FILTER =====

namen = sorted(gdf["name"].dropna().unique())

gekozen = st.selectbox(
    "Kies een bedrijventerrein",
    namen
)

selectie = gdf[gdf["name"] == gekozen]

# ===== OPPERVLAKTE =====

oppervlakte_ha = (
    selectie.geometry.area.sum() / 10000
)

st.metric(
    "Oppervlakte (ha)",
    round(oppervlakte_ha, 2)
)

# ===== KAART =====

kaartlaag = selectie.to_crs(4326)

center = kaartlaag.union_all().centroid

m = folium.Map(
    location=[center.y, center.x],
    zoom_start=14
)

folium.GeoJson(
    kaartlaag,
    tooltip=folium.GeoJsonTooltip(
        fields=["name"],
        aliases=["Bedrijventerrein:"]
    )
).add_to(m)

st_folium(
    m,
    width=1000,
    height=600
)