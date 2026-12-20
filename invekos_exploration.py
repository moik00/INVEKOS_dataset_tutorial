# /// script
# requires-python = ">=3.11"
# dependencies = ["marimo>=0.26.1,<1", "geopandas>=1.0,<2", "matplotlib>=3.8,<4", "pyogrio>=0.10"]
# ///

import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import geopandas as gpd
    import matplotlib.pyplot as plt
    import pyogrio

    return gpd, mo, plt, pyogrio


@app.cell
def _(mo):
    mo.md("""
    # Exploring INVEKOS agricultural land-use records for Austria

    **What's inside? What could we use it for? What should we watch out for?**

    We explore INVEKOS agricultural land-use records for Austria before applying our findings to fruit cultivation in Puch bei Weiz.

    [INVEKOS Schläge 2026-1](https://www.data.gv.at/datasets/ec67236b-f5cd-4017-adc1-76918f2a4f9d?locale=de) · [Municipal boundaries](https://data.statistik.gv.at/web/meta.jsp?dataset=OGDEXT_GEM_1) · CC BY 4.0.

    ## 1. What's inside?

    ### Load the dataset
    We first read the attribute table without geometries to save memory. Each row represents a source record, not necessarily a unique farm or field.
    """)
    return


@app.cell
def _(mo, pyogrio):
    path = "data/invekos_2026-1_POLYGON.gpkg"
    data = pyogrio.read_dataframe(path, read_geometry=False) # Read only the attribute table to save memory.
    data = data.rename(columns=str.lower)
    data.head()

    mo.md(f"**{data.shape[0]:,} rows and {data.shape[1]} attribute columns.** Geometry is not included in this count.")
    return data, path


@app.cell
def _(mo):
    mo.md("""
    ### Inspect the columns and data types
    Column names tell us which variables are available. Data types distinguish numbers, text and dates. The land-use label is `snar_bezeichnung`; the reported gross area in hectares is `sl_flaeche_brutto_ha`.
    """)
    return


@app.cell
def _(data):
    # Show the data type of each column.
    data.dtypes.to_frame("Data type")
    return


@app.cell
def _(data):
    # Show up to five random rows. Use the same sample each time.
    data.sample(min(5, len(data)), random_state=42)
    return


@app.cell
def _(mo):
    mo.md("""
    ### Unique values and frequencies
    How many different values occur in each column? Which land-use categories are most frequently recorded? Record counts do not measure cultivated area.
    """)
    return


@app.cell
def _(data):
    # Count different non-missing values in each column.
    data.nunique().to_frame("Unique non-missing values")
    return


@app.cell
def _(data):
    # Count records for each land-use type.
    counts = data["snar_bezeichnung"].value_counts()
    counts
    return (counts,)


@app.cell
def _(counts, plt):
    # Create a figure and axes for the chart or map.
    fig_counts, ax_counts = plt.subplots(figsize=(8, 5), layout="constrained")
    counts.head(10).sort_values().plot.barh(ax=ax_counts)
    ax_counts.set_title("Ten most frequently recorded land uses")
    ax_counts.set_xlabel("Number of records")
    fig_counts
    return


@app.cell
def _(mo):
    mo.md("""
    ### Descriptive statistics
    `describe()` shows the count, mean, standard deviation, minimum, quartiles and maximum of reported gross area. The median (50%) is useful when areas are strongly skewed.
    """)
    return


@app.cell
def _(data):
    data["sl_flaeche_brutto_ha"].describe()
    return


@app.cell
def _(data):
    data["snar_bezeichnung"].describe()
    return


@app.cell
def _(mo):
    mo.md("""
    ## 2. What should we watch out for?

    ### Missing values and duplicates
    Missing values are not automatically errors. Some attributes may be optional. Identical attribute rows are potential duplicates, but their geometries may differ. Do not delete them without checking the source identifiers and geometry.
    """)
    return


@app.cell
def _(data, mo):
    # Count missing values in each column.
    missing = data.isna().sum().to_frame("Missing values")
    # Calculate the percentage of missing values.
    missing["Percent"] = (data.isna().mean() * 100).round(2)
    # Show columns with the most missing values first.
    missing.sort_values("Missing values", ascending=False)

    # Show the calculated results as formatted text.
    mo.md(f"**Identical attribute rows:** {data.duplicated().sum():,} additional rows. This check excludes geometry.")
    return


@app.cell
def _(mo):
    mo.md("""
    ### Check unusual areas and prepare a working table
    We flag missing, zero and negative reported areas. For the following area analyses, we retain only positive areas and known land-use labels. The original table remains unchanged.
    """)
    return


@app.cell
def _(data, mo):
    # Select the column containing reported areas in hectares.
    reported_area = data["sl_flaeche_brutto_ha"]

    mo.md(f"Missing areas: **{reported_area.isna().sum():,}** · Zero or negative areas: **{(reported_area <= 0).sum():,}**")
    return (reported_area,)


@app.cell
def _(data, mo, reported_area):
    # Keep records with positive areas and known land-use labels.
    clean = data.loc[(reported_area > 0) & data["snar_bezeichnung"].notna(), ["snar_bezeichnung", "sl_flaeche_brutto_ha"]].copy()

    mo.md(f"Retained **{len(clean):,}** records; excluded **{len(data)-len(clean):,}** from area analyses.")
    return (clean,)


@app.cell
def _(clean):
    # Show area statistics after filtering.
    clean["sl_flaeche_brutto_ha"].describe()
    return


@app.cell
def _(clean, mo):
    # Find the value below which 25 percent of areas fall.
    q1 = clean["sl_flaeche_brutto_ha"].quantile(0.25)

    # Find the value below which 75 percent of areas fall.
    q3 = clean["sl_flaeche_brutto_ha"].quantile(0.75)

    # Calculate a limit for unusually large areas using the IQR rule.
    upper = q3 + 1.5 * (q3 - q1)

    mo.md(f"**Potential large-area outliers (IQR rule):** {(clean['sl_flaeche_brutto_ha'] > upper).sum():,} records above {upper:.2f} ha. Large fields may be real; we keep them.")
    return


@app.cell
def _(clean, plt):
    # Create a figure and axes for the histogram.
    fig_hist, ax_hist = plt.subplots(layout="constrained")

    # Find the 99th percentile.
    limit = clean["sl_flaeche_brutto_ha"].quantile(0.99)

    # Plot areas up to this limit without deleting any records.
    clean.loc[clean["sl_flaeche_brutto_ha"] <= limit, "sl_flaeche_brutto_ha"].plot.hist(bins=40, ax=ax_hist)

    ax_hist.set_title("Area distribution (up to the 99th percentile)")
    ax_hist.set_xlabel("Reported gross area (ha)")
    ax_hist.set_ylabel("Number of records")

    fig_hist
    return


@app.cell
def _(clean, plt):
    # Create a figure and axes for the chart or map.
    fig_box, ax_box = plt.subplots(layout="constrained")
    # Show the area distribution without drawing outlier markers.
    ax_box.boxplot(clean["sl_flaeche_brutto_ha"], showfliers=False)
    ax_box.set_title("Area distribution (outlier markers hidden)")
    ax_box.set_ylabel("Reported gross area (ha)")
    fig_box
    return


@app.cell
def _(mo):
    mo.md("""
    ### Spatial data quality
    Since INVEKOS is a spatial dataset, we also need to
    check the quality of its geometries. Missing, empty
    or invalid geometries can affect spatial analyses,
    area calculations and maps.
    """)
    return


@app.cell
def _(gpd):
    # Load only the geometries
    geometry_data = gpd.read_file(
        "data/invekos_2026-1_POLYGON.gpkg",
        columns=[]
    )
    return (geometry_data,)


@app.cell
def _(geometry_data):
    # Missing geometries
    geometry_data.geometry.isna().sum()
    return


@app.cell
def _(geometry_data):
    # Invalid geometries (excluding missing ones)
    (~geometry_data.geometry.dropna().is_valid).sum()
    return


@app.cell
def _(geometry_data):
    # Coordinate reference system
    geometry_data.crs
    return


@app.cell
def _(mo):
    mo.md("""
    ## 3. What could we use it for?

    ### Compare land-use categories
    Group records by land use and compare their counts, summed reported gross areas and median areas. The sum is not necessarily unique land coverage: repeated records or overlapping geometries can inflate it.
    """)
    return


@app.cell
def _(clean):
    # Group by land use and calculate count, total area and median area.
    summary = clean.groupby("snar_bezeichnung")["sl_flaeche_brutto_ha"].agg(["count", "sum", "median"]).sort_values("sum", ascending=False)
    # Display the results rounded to two decimal places.
    summary.round(2)
    return (summary,)


@app.cell
def _(plt, summary):
    # Create a figure and axes for the chart or map.
    fig_area, ax_area = plt.subplots(figsize=(8, 5), layout="constrained")
    # Plot the ten categories with the largest total reported area.
    summary["sum"].head(10).sort_values().plot.barh(ax=ax_area)
    ax_area.set_xlabel("Summed reported gross area (ha)")
    ax_area.set_title("Ten largest land-use categories by reported area")
    fig_area
    return


@app.cell
def _(plt, summary):
    # Create a figure and axes for the chart.
    fig_area_small, ax_area_small = plt.subplots(figsize=(8, 5), layout="constrained")

    # Plot the ten categories with the smallest total reported area.
    summary["sum"].tail(10).sort_values(ascending=False).plot.barh(ax=ax_area_small)

    # Add a title and axis label.
    ax_area_small.set_xlabel("Summed reported gross area (ha)")
    ax_area_small.set_title("Ten smallest land-use categories by reported area")

    fig_area_small
    return


@app.cell
def _(plt, summary):
    # Create a figure and axes for the chart or map.
    fig_scatter, ax_scatter = plt.subplots(layout="constrained")
    # Compare record counts with median areas for each category.
    ax_scatter.scatter(summary["count"], summary["median"], alpha=0.6)
    ax_scatter.set_xlabel("Number of records per category")
    ax_scatter.set_ylabel("Median reported area (ha)")
    ax_scatter.set_title("Record frequency versus typical area")
    fig_scatter
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. Case study: Fruit cultivation in Puch bei Weiz

    **Research question:** Which fruit crops are recorded in Puch bei Weiz, and where do they grow?

    We now combine INVEKOS geometries with official municipality boundaries. The national analysis above checked geometry validity, but did not check spatial overlaps.
    """)
    return


@app.cell
def _(gpd):
    # Read the municipality boundaries.
    gemeinden = gpd.read_file("data/STATISTIK_AUSTRIA_GEM_20260101/gemeinden.shp")
    gemeinden = gemeinden.rename(columns=str.lower)

    # Select Puch by its municipality code and set the coordinate system.
    gemeinde = gemeinden[gemeinden["g_id"].astype(str) == "61740"].to_crs(31287)

    # Draw the municipality boundary and area.
    gemeinde.plot(edgecolor="black", color="lightgrey")
    return (gemeinde,)


@app.cell
def _(gemeinde, gpd, mo, path, pyogrio):
    # Find the coordinate system of the original field data.
    source_crs = pyogrio.read_info(path)["crs"]

    # Find the rectangle around Puch in the source coordinate system.
    bounds = gemeinde.to_crs(source_crs).total_bounds

    # Load only fields near Puch to save memory.
    fields = gpd.read_file(path, bbox=tuple(bounds))

    # Use lowercase names and match the municipality coordinate system.
    fields = fields.rename(columns=str.lower).to_crs(31287)

    # Show the calculated results as formatted text.
    mo.md(f"**CRS:** {source_crs} · **Invalid geometries before repair:** {(~fields.geometry.is_valid).sum():,}")
    return (fields,)


@app.cell
def _(fields, gemeinde, gpd):
    # Make a copy so the original fields stay unchanged.
    valid_fields = fields.copy()

    # Repair invalid geometries before clipping.
    valid_fields["geometry"] = valid_fields.geometry.make_valid()

    # Cut the fields along the municipality boundary.
    puch = gpd.clip(valid_fields, gemeinde, keep_geom_type=True)

    # Calculate the clipped area in hectares using an equal-area projection.
    puch["area_ha"] = puch.to_crs(3035).geometry.area / 10000

    # Keep only records with a positive clipped area.
    puch = puch[puch["area_ha"] > 0].copy()

    # Draw the clipped fields.
    puch.plot()
    return (puch,)


@app.cell
def _(puch):
    # Count the local land-use types.
    puch["snar_bezeichnung"].value_counts()
    return


@app.cell
def _(mo):
    mo.md("""
    ### Select fruit crops
    We use an explicit list of fruit labels, excluding nuts, vineyards and mixed strawberry/vegetable categories. Check the local labels and official AMA code list for any omitted fruit categories.
    """)
    return


@app.cell
def _(puch):
    # List the fruit categories to include.
    fruit_types = ["TAFELÄPFEL", "TAFELBIRNEN", "QUITTEN", "KIRSCHEN", "WEICHSELN", "MARILLEN", "PFIRSICHE", "NEKTARINEN", "ZWETSCHKEN", "PFLAUMEN", "ERDBEEREN", "STRAUCHBEEREN", "HOLUNDER", "ANDERES OBST", "OBST IM GEWÄCHSHAUS", "OBST IM FOLIENTUNNEL"]

    # Select records with one of these fruit labels.
    fruits = puch[puch["snar_bezeichnung"].isin(fruit_types)]

    # Add the clipped areas for each fruit type and sort them.
    areas = fruits.groupby("snar_bezeichnung")["area_ha"].sum().sort_values(ascending=False)

    # Show the fruit areas with two decimal places.
    areas.round(2)
    return areas, fruits


@app.cell
def _(areas, plt):
    # Create a figure and axes for the chart or map.
    fig_fruit_bar, ax_fruit_bar = plt.subplots(figsize=(8, 5), layout="constrained")
    # Draw the chart only if fruit records exist.
    if not areas.empty:
        areas.sort_values().plot.barh(ax=ax_fruit_bar, color="seagreen")
    ax_fruit_bar.set_xlabel("Clipped area (ha)")
    ax_fruit_bar.set_title("Fruit cultivation in Puch bei Weiz")
    fig_fruit_bar
    return


@app.cell
def _(areas, fruits, mo):
    mo.md(f"**{len(fruits):,} fruit records · {areas.sum():.1f} ha summed clipped area.** Largest selected category: **{areas.index[0] if not areas.empty else 'None found'}**.")
    return


@app.cell
def _(fruits, gemeinde, plt, puch):
    # Create a figure and axes for the chart or map.
    fig_map, ax_map = plt.subplots(figsize=(8, 8))
    # Draw all local fields in grey if there are any.
    if not puch.empty:
        puch.plot(ax=ax_map, color="lightgrey")
    # Draw fruit fields in different colours if there are any.
    if not fruits.empty:
        fruits.plot(ax=ax_map, column="snar_bezeichnung", cmap="tab20", legend=True, legend_kwds={"loc":"upper center", "bbox_to_anchor":(0.5,-0.02), "ncol":2})
    # Draw the municipality outline in black.
    gemeinde.boundary.plot(ax=ax_map, color="black")
    # Hide the coordinate axes for a cleaner map.
    ax_map.set_axis_off()
    ax_map.set_title("Fruit cultivation in Puch bei Weiz")
    # Leave room below the map for the legend.
    fig_map.subplots_adjust(bottom=0.25)
    fig_map
    return


@app.cell
def _(mo, puch):
    mo.md("### Explore other land uses interactively")
    # Create a dropdown to select a land-use type.
    choice = mo.ui.dropdown(["All land uses"] + sorted(puch["snar_bezeichnung"].dropna().unique()), value="All land uses", label="Land-use type")
    # Create an input for the minimum area in hectares.
    minimum = mo.ui.number(start=0, step=0.1, value=0, label="Minimum clipped area (ha)")
    # Show both controls next to each other.
    mo.hstack([choice, minimum])
    return choice, minimum


@app.cell
def _(choice, minimum, mo, puch):
    # Keep fields that meet the minimum area.
    filtered = puch[puch["area_ha"] >= (minimum.value or 0)]
    # Apply the land-use filter unless all types are selected.
    if choice.value != "All land uses":
        filtered = filtered[filtered["snar_bezeichnung"] == choice.value]
    # Show the matching record count, total area and table.
    mo.vstack([mo.md(f"**{len(filtered):,} records · {filtered['area_ha'].sum():.2f} ha**"), mo.ui.table(filtered[["snar_bezeichnung", "sl_flaeche_brutto_ha", "area_ha"]].round(2), selection=None, page_size=10)])
    return (filtered,)


@app.cell
def _(choice, filtered, gemeinde, plt, puch):
    # Create a figure and axes for the chart or map.
    fig_filter, ax_filter = plt.subplots(figsize=(7,7))
    # Draw all local fields in grey if there are any.
    if not puch.empty:
        puch.plot(ax=ax_filter, color="lightgrey")
    # Highlight matching fields in green.
    if not filtered.empty:
        filtered.plot(ax=ax_filter, color="seagreen")
    # Draw the municipality outline in black.
    gemeinde.boundary.plot(ax=ax_filter, color="black")
    ax_filter.set_title(choice.value)
    # Hide the coordinate axes.
    ax_filter.set_axis_off()
    fig_filter
    return


@app.cell
def _(mo):
    mo.md("""
    ## 5. Conclusion and limitations

    **What's inside?** Agricultural land-use labels, reported areas, identifiers and spatial geometries.

    **What could we use it for?** Crop mapping, regional comparisons and agricultural land-use monitoring. Puch illustrates how national records can be analysed within a municipality.

    **What should we watch out for?** INVEKOS is based on subsidy applications and may not cover all agricultural land. Record counts are not farm counts. Reported gross area and clipped geometric area are different measures. Area sums are not corrected for overlapping or repeated geometries. Missing values and outliers require interpretation. Crop labels do not reveal harvest quantities, yields or specific apple varieties. One release cannot establish a trend over time. The fruit selection depends on the chosen labels.

    **Data attribution:** Agrarmarkt Austria, INVEKOS Schläge Österreich 2026-1; Statistik Austria, Gemeinden 1 January 2026; CC BY 4.0. Geometry clipping and derived calculations by this notebook. [AMA land-use categories](https://www.ama.at/media/yuol1lpi/mfa2026_v9_nutzungsarten_codes_varianten.pdf).
    """)
    return


if __name__ == "__main__":
    app.run()
