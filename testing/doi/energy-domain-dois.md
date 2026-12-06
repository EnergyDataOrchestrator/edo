# Energy-Domain Dataset DOIs (Drop-In Test Corpus)

20 verified DOIs of energy-domain publications and datasets, retrieved from
search results across repositories and data journals. Only DOIs that were
returned by the search are listed — none are invented.

Use this corpus as input for drop-in / DOI-mapping testing across the
publication-platform questionary variants (zenodo, kit, oep, dublin-core).
The "Source" column records where the DOI points so variant expectations
(e.g. a Zenodo record mapping into the Zenodo questionary vs. a paper DOI
into the KIT/RADAR record) can be checked deliberately.

| #  | Title / Dataset Description                                                                                                            | DOI                                        | Source           |
|----|----------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------|------------------|
| 1  | Energy Domain Datasets (Zenodo)                                                                                                        | `10.5281/zenodo.15270008`                  | Zenodo           |
| 2  | Open-source quality control routine and multi-year power generation data of 175 PV systems                                             | `10.5281/zenodo.10953360`                  | Zenodo           |
| 3  | Energy flows: An algorithmic scheduling approach to electric vehicle charging (300 EV chargers at office building)                     | `10.4121/80ef3824-3f5d-4e45-8794-3b8791efbd13` | 4TU.ResearchData |
| 4  | A comprehensive dataset for the accelerated development and benchmarking of solar forecasting methods                                  | `10.5281/zenodo.2826939`                   | Zenodo           |
| 5  | ACN-Data: Analysis and Applications of an Open EV Charging Dataset (paper DOI)                                                         | `10.1145/3307772.332831`                   | ACM (paper)      |
| 6  | Household electricity, weather, and utility billing dataset (paper DOI)                                                                | `10.1038/sdata.2016.37`                    | Scientific Data (paper) |
| 7  | Australian wind power production time series dataset (paper DOI)                                                                       | `10.48550/arXiv.2105.06643`                | arXiv (paper)    |
| 8  | Distribution network / transformer & outage dataset in Data in Brief                                                                   | `10.1016/j.dib.2021.107454`                | Data in Brief    |
| 9  | Publicly Available Datasets for Predictive Maintenance in the Energy Sector: A Review                                                  | `10.1109/ACCESS.2023.3295113`              | IEEE Access (paper) |
| 10 | Unveiling Openness in Energy Research dataset (NFDI4Energy)                                                                            | `10.5281/zenodo.15023865`                  | Zenodo           |
| 11 | RE-Europe, a large-scale dataset for modeling a highly renewable European electricity system                                           | `10.1038/sdata.2017.175`                   | Scientific Data (paper) |
| 12 | Multiyear microgrid data from a research building in Tsukuba, Japan                                                                    | `10.1038/sdata.2019.20`                    | Scientific Data (paper) |
| 13 | Renewable energy production and demand dataset for the energy system of Colombia                                                       | `10.1016/j.dib.2019.105084`                | Data in Brief    |
| 14 | Datasets of Great Britain Primary Substations Integrated with Household Heating Information                                            | `10.1016/j.dib.2024.110483`                | Data in Brief    |
| 15 | Hybrid Energy Storage Dataset (Zenodo)                                                                                                 | `10.5281/zenodo.21805274`                  | Zenodo           |
| 16 | Field Measurement Dataset of a PV–Wind–Battery DC Microgrid with a Concentrated Solar Thermoelectric Branch, UNT Discovery Park, Texas | `10.5281/zenodo.23666287`                  | Zenodo           |
| 17 | Wind Energy dataset on 4TU.ResearchData                                                                                                | `10.4121/E159DC57-9A31-49BC-A12F-6B3DE76D9FC4` | 4TU.ResearchData |
| 18 | Data underlying the publication: Sizing batteries for power flow management in distribution grids                                      | `10.4121/4a9dac6d-dd4e-4dc2-a5ba-72e35d86ac93.v2` | 4TU.ResearchData |
| 19 | Experimental dataset of charge and discharge patterns in a 1200Ah OpzS battery bank                                                    | `10.1016/j.dib.2025.112308`                | Data in Brief    |
| 20 | Dataset of non-linear household loads for Validation of Active Power Filters                                                           | `10.1016/j.dib.2025.111728`                | Data in Brief    |

## Distribution by source

- Zenodo records: #1, 2, 4, 10, 15, 16 (6)
- 4TU.ResearchData records: #3, 17, 18 (3)
- Data in Brief (Elsevier): #8, 13, 14, 19, 20 (5)
- Scientific Data (paper DOIs): #6, 11, 12 (3)
- Other paper DOIs: #5 (ACM), #7 (arXiv), #9 (IEEE Access) (3)

## Known-bad entries

- **#5 `10.1145/3307772.332831`** — the handle does not resolve (doi.org
  handle API: responseCode 100, "handle not found") and neither DataCite
  nor Crossref know it. The DOI in the original search result is wrong;
  replace it with the real ACN-Data paper DOI before dropping it in.
