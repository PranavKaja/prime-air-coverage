"""
Prime Air drone hub siting for Massachusetts.

A multi-criteria scoring model that ranks candidate cities for last-mile drone
delivery hubs, then selects a small set of hubs that maximize statewide coverage.

This is an academic feasibility study (graduate supply-chain coursework), not an
official Amazon project. Population and adoption figures are documented estimates,
not measured operational data.

Run:
    pip install -r requirements.txt
    python drone_hub_siting.py
"""

import pandas as pd

# --- Assumptions -----------------------------------------------------------
# MK30-class delivery drone: a ~15-minute one-way flight is about a 7.5-mile
# service radius around each hub.
SERVICE_RADIUS_MILES = 7.5
# Massachusetts resident population (estimate) used for the coverage share.
MA_POPULATION = 6_981_974
# Weighting of the three decision criteria (must sum to 1.0). Demand is weighted
# highest because it drives package volume; readiness next; feasibility last.
WEIGHTS = {
    "demand_potential": 0.40,        # population / order density reachable
    "tech_income_readiness": 0.35,   # income, education, adoption likelihood
    "operational_feasibility": 0.25, # airspace, existing infra, room to site
}


def score_candidates(df):
    """Weighted multi-criteria score (0-10 scale) for each candidate city."""
    df = df.copy()
    df["score"] = sum(df[col] * w for col, w in WEIGHTS.items()).round(2)
    return df.sort_values("score", ascending=False).reset_index(drop=True)


def select_hubs(df):
    """
    Pick the highest-scoring city in each macro-region (East / Central / West).

    Two hubs whose 7.5-mile service areas overlap add little unique coverage, so
    instead of stacking the top scorers (which all cluster around Boston) we take
    the best city per region. That spreads the network across the state and is a
    standard max-coverage facility-location move.
    """
    return (
        df.sort_values("score", ascending=False)
        .groupby("region", sort=False, as_index=False)
        .first()
        .sort_values("score", ascending=False)
        .reset_index(drop=True)
    )


def daily_volume(row):
    """Projected packages/day = reachable population x weekly adoption / 7 days."""
    return row["pop_15min_radius"] * (row["weekly_adoption_pct"] / 100.0) / 7.0


def build_map(hubs, path="coverage_map.html"):
    """Render the selected hubs and their 7.5-mile service circles to an HTML map."""
    try:
        import folium
    except ImportError:
        print("(folium not installed, skipping map -- pip install folium)")
        return
    m = folium.Map(location=[42.25, -71.8], zoom_start=8, tiles="cartodbpositron")
    radius_meters = SERVICE_RADIUS_MILES * 1609.34
    for _, h in hubs.iterrows():
        folium.Circle(
            [h["lat"], h["lon"]],
            radius=radius_meters,
            color="#3186cc",
            fill=True,
            fill_opacity=0.20,
            popup=f"{h['city']}: ~{daily_volume(h):,.0f} pkgs/day",
        ).add_to(m)
        folium.Marker([h["lat"], h["lon"]], tooltip=h["city"]).add_to(m)
    m.save(path)
    print(f"Wrote {path}")


def main():
    df = pd.read_csv("candidate_cities.csv")
    ranked = score_candidates(df)

    print("=== Candidate ranking (weighted multi-criteria score) ===")
    print(ranked[["city", "region", "score"]].to_string(index=False))

    hubs = select_hubs(ranked)
    hubs["daily_packages"] = hubs.apply(daily_volume, axis=1).round().astype(int)

    print("\n=== Selected hubs (highest score per region) ===")
    print(
        hubs[["city", "region", "score", "pop_15min_radius", "daily_packages"]]
        .to_string(index=False)
    )

    total_pop = int(hubs["pop_15min_radius"].sum())
    total_pkgs = int(hubs["daily_packages"].sum())
    share = total_pop / MA_POPULATION * 100

    print("\n=== Network coverage ===")
    print(f"Hubs:              {len(hubs)} ({', '.join(hubs['city'])})")
    print(f"Residents reached: ~{total_pop:,} ({share:.1f}% of Massachusetts)")
    print(f"Projected volume:  ~{total_pkgs:,} packages/day")

    build_map(hubs)


if __name__ == "__main__":
    main()
