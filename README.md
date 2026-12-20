# Exploring INVEKOS Agricultural Land-Use Records for Austria

The aim of this tutorial is to explore and understand the Austrian INVEKOS dataset using Python and Marimo. It focuses on three main questions:

- **What is inside the dataset?**
- **What can we use it for?**
- **What should we watch out for?**

The tutorial demonstrates how to explore, clean, analyse and visualise agricultural data. Finally, a case study of fruit cultivation in Puch bei Weiz shows how the dataset can be used to answer a real-world geographical research question.

## INVEKOS Agricultural Parcels 2026-1

INVEKOS stands for Integrated Administration and Control System. It is an EU-wide system used to manage and monitor agricultural subsidies.

The dataset contains geographically referenced agricultural parcels in Austria, including polygon and point features. It is provided in GeoPackage format using the coordinate reference system EPSG:31287 (MGI / Austria Lambert). This tutorial uses the polygon dataset.

The dataset is published twice a year. The summer version is labelled with the year followed by `-1`, while the revised winter version is labelled `-2`. Therefore, `2026-1` represents the summer dataset of 2026.

The winter version also includes information about organic farming under the Austrian agri-environmental programme ÖPUL. Organic parcels, including those belonging to partially organic farms, are marked with `J` in the attribute `KZ_BIO_OEPUL_JN`. This attribute is not populated in the summer version.

The dataset is particularly useful for agricultural monitoring, spatial analysis and land-use mapping.

### Key attributes

| Attribute (lowercase in Python) | Description |
| --- | --- |
| `snar_bezeichnung` | Land-use or crop category |
| `sl_flaeche_brutto_ha` | Reported gross area in hectares |
| `kz_bio_oepul_jn` | Organic farming indicator (winter release) |
| `snar_code`                  |                                            |
| `geometry` | Spatial representation of the parcel |
| `area_ha` | Derived geometric area after clipping to the municipality (not an original attribute) |

## Possible applications of the INVEKOS dataset

- Mapping agricultural land use
- Analysing the spatial distribution of different crops
- Calculating field sizes and agricultural areas
- Identifying organic farming areas (winter dataset only)
- Monitoring changes in agricultural land use over time
- Analysing crop rotation
- Assessing environmental impacts and soil erosion risks
- Combining agricultural data with other geographical datasets
- Supporting agricultural planning and decision-making
- Creating agricultural maps and statistics

Some applications require additional datasets, multiple comparable releases or further methodological checks. Not all of these applications are implemented in this tutorial.

## Getting started

### Requirements

- Python 3.11 or newer
- Marimo >= 0.26.1, < 1
- GeoPandas >= 1.0, < 2
- Matplotlib >= 3.8, < 4
- Pyogrio >= 0.10

Install the dependencies in a Python environment.

### Download the data

The original INVEKOS dataset is not included in this repository due to its large file size (approximately 4.3 GB).
Download the dataset from the official data provider and place it in the `data/` directory.
Expected file path: `data/invekos_2026-1_POLYGON.gpkg`

1. Download the polygon GeoPackage from [INVEKOS Schläge 2026-1](https://www.data.gv.at/datasets/ec67236b-f5cd-4017-adc1-76918f2a4f9d?locale=de).
2. Download the municipal boundaries from [Statistik Austria – Gemeinden](https://data.statistik.gv.at/web/meta.jsp?dataset=OGDEXT_GEM_1), using the 1 January 2026 version.
3. Extract the files and arrange them as shown below. Keep all shapefile companion files together.

### Repository structure

```text
.
├── README.md
├── invekos_exploration(3).py
└── data/
    ├── invekos_2026-1_POLYGON.gpkg
    └── STATISTIK_AUSTRIA_GEM_20260101/
        ├── gemeinden.shp
        ├── gemeinden.shx
        ├── gemeinden.dbf
        └── gemeinden.prj
```

The data files must be obtained separately if they are not included in the repository. The folder and file names must match the paths used in the notebook.

## Tutorial workflow

### 1. What is inside the dataset?

The first section explores the attribute table without loading geometries, reducing memory consumption. It examines column names, data types, random samples, unique values, category frequencies and descriptive statistics.

```python
import pyogrio

path = "data/invekos_2026-1_POLYGON.gpkg"
data = pyogrio.read_dataframe(path, read_geometry=False)
data = data.rename(columns=str.lower)
data.head()
```

### 2. What should we watch out for?

The tutorial checks missing values, identical attribute rows, missing or non-positive reported areas, potential large-area outliers using the interquartile range (IQR), geometry validity and the coordinate reference system.

Potential duplicates and large-area outliers are not automatically deleted. Histograms and boxplots help explore the area distribution without permanently removing extreme values.

### 3. What can we use it for?

Land-use categories are compared by record count, summed reported gross area and median reported area.

Bar charts show the most frequently recorded categories and the categories with the largest and smallest summed reported areas. A scatter plot compares record frequency with median area.

## Case study: Fruit cultivation in Puch bei Weiz

**Research question: Which fruit crops are recorded in Puch bei Weiz, and where do they grow?**

The case study combines national agricultural records with official municipality boundaries to investigate local fruit cultivation.

### Spatial analysis

1. Select Puch bei Weiz using municipality code `61740`.
2. Load agricultural parcels within the municipality's bounding box to reduce memory usage.
3. Harmonise coordinate reference systems and repair invalid geometries.
4. Clip agricultural parcels to the municipal boundary.
5. Calculate clipped areas in hectares using the equal-area projection EPSG:3035.
6. Select fruit crops and aggregate their clipped areas by category.

The fruit selection uses an explicit list of German land-use labels, including apples, pears, cherries, plums, strawberries and other fruit categories. Nuts, vineyards and mixed strawberry/vegetable categories are excluded.

### Visualisation and interactive exploration

The notebook produces a bar chart of selected fruit crops by clipped area, a thematic map of fruit cultivation, and a summary of fruit records and their summed clipped area.

Marimo also provides an interactive dropdown for selecting other land-use categories and a numerical input for filtering parcels by minimum clipped area. The corresponding table, statistics and map update automatically.

## Limitations and methodological considerations

- INVEKOS is based on subsidy applications and may not cover all agricultural land.
- Record counts do not represent the number of unique farms or necessarily unique fields.
- Reported gross area and clipped geometric area are different measures and should not be treated as interchangeable.
- Summed areas are not corrected for overlapping or repeated geometries.
- Missing values may reflect optional or seasonally unavailable attributes rather than errors.
- Large areas are not necessarily incorrect; potential outliers require interpretation.
- Crop categories do not provide harvest quantities, yields or specific apple varieties.
- Organic farming cannot be identified using the summer release's unpopulated organic indicator.
- A single release cannot establish temporal trends or crop rotation patterns.
- Fruit cultivation results depend on the selected land-use labels; check the official AMA code list for potentially omitted categories.

## Tools and libraries

| Tool | Purpose |
| --- | --- |
| Python | Data processing and analysis |
| Marimo | Reactive notebook and interactive controls |
| GeoPandas | Spatial data processing, clipping and mapping |
| Pyogrio | Efficient reading of geospatial data |
| Matplotlib | Statistical charts and thematic maps |

## Data sources

- **Agrarmarkt Austria (AMA):** [INVEKOS Schläge Österreich 2026-1](https://www.data.gv.at/datasets/ec67236b-f5cd-4017-adc1-76918f2a4f9d?locale=de)
- **Statistik Austria:** [Municipal boundaries, 1 January 2026](https://data.statistik.gv.at/web/meta.jsp?dataset=OGDEXT_GEM_1)
 

The two input datasets are attributed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/),. 
Geometry clipping, derived calculations and visualisations are performed by this tutorial. The data licence does not establish a licence for the Python source code.

## AI use

Tools used: Chat GPT​
How is AI used:
- **Code improvement:** AI suggestions helped to refine the Python code, including structure and readability.
- **Parameter search:**  AI helped to find suitable parameters for the method.

## Conclusion

This tutorial demonstrates how agricultural land-use records can be transformed into meaningful statistical and geographical information using Python. The case study of Puch bei Weiz illustrates how a national dataset can be used to investigate agricultural patterns at the local scale, while highlighting the importance of data quality, spatial methodology and careful interpretation.
