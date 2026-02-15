"""
Configuration for vector search preprocessing.

Defines the common marker panel between Orion-CRC and OncoPathology datasets,
column name mappings, and clinical metadata stubs.
"""

# ---------------------------------------------------------------------------
# Common marker panel
# ---------------------------------------------------------------------------
# These 10 markers appear in BOTH the Orion-CRC panel and the OncoPathology
# exemplar panel. We use a canonical name as the key and list the
# dataset-specific column names so any CSV can be mapped.
#
# canonical_name -> {orion_col, OncoPathology_col, description}
# ---------------------------------------------------------------------------

COMMON_MARKERS: dict[str, dict[str, str]] = {
    "CD31":        {"orion": "CD31",        "OncoPathology": "CD31",    "desc": "Endothelial (vasculature)"},
    "CD45":        {"orion": "CD45",        "OncoPathology": "CD45",    "desc": "Pan-leukocyte"},
    "CD4":         {"orion": "CD4",         "OncoPathology": "CD4",     "desc": "Helper T cells"},
    "FOXP3":       {"orion": "FOXP3",       "OncoPathology": "FOXP3",   "desc": "Regulatory T cells"},
    "CD8":         {"orion": "CD8a",        "OncoPathology": "CD8A",    "desc": "Cytotoxic T cells"},
    "CD163":       {"orion": "CD163",       "OncoPathology": "CD163",   "desc": "M2 macrophages"},
    "E_cadherin":  {"orion": "E-cadherin",  "OncoPathology": "ECAD",    "desc": "Epithelial adhesion"},
    "SMA":         {"orion": "SMA",         "OncoPathology": "SMA",     "desc": "Smooth muscle / stroma"},
    "Pan_CK":      {"orion": "Pan-CK",      "OncoPathology": "KERATIN", "desc": "Pan-cytokeratin (epithelial)"},
    "CD3":         {"orion": "CD3e",        "OncoPathology": "CD3D",    "desc": "T cell lineage (CD3 complex)"},
}

# Ordered list of canonical marker names — defines the vector dimension order
MARKER_ORDER: list[str] = list(COMMON_MARKERS.keys())
EMBEDDING_DIM: int = len(MARKER_ORDER)  # 10

# Columns that hold spatial coordinates (present in both datasets)
SPATIAL_COLS: list[str] = ["X_centroid", "Y_centroid"]

# Morphology columns (present in both datasets)
MORPHOLOGY_COLS: list[str] = [
    "Area",
    "MajorAxisLength",
    "MinorAxisLength",
    "Eccentricity",
    "Solidity",
    "Extent",
    "Orientation",
]

# ---------------------------------------------------------------------------
# Normalization
# ---------------------------------------------------------------------------
# arcsinh cofactor — standard for CyCIF / multiplex imaging
ARCSINH_COFACTOR: float = 5.0

# ---------------------------------------------------------------------------
# Preprocessing defaults
# ---------------------------------------------------------------------------
CELL_SUBSAMPLE_PER_PATIENT: int = 5000
RANDOM_SEED: int = 42

# Number of percentile stats for tissue-level embedding
# For each marker we store: [mean, std, q10, q25, median, q75, q90]
TISSUE_STATS_PER_MARKER: int = 7
TISSUE_EMBEDDING_DIM: int = EMBEDDING_DIM * TISSUE_STATS_PER_MARKER  # 10 * 7 = 70

# ---------------------------------------------------------------------------
# Dataset detection helpers
# ---------------------------------------------------------------------------

def detect_dataset(columns: list[str]) -> str:
    """Detect whether a CSV is from Orion-CRC or OncoPathology based on column names.

    Returns
    -------
    "orion" | "OncoPathology" | "unknown"
    """
    col_set = set(columns)
    # Orion has 'E-cadherin' and 'CD8a'; OncoPathology has 'ECAD' and 'CD8A'
    if "E-cadherin" in col_set and "CD8a" in col_set:
        return "orion"
    if "ECAD" in col_set and "CD8A" in col_set:
        return "OncoPathology"
    return "unknown"


def get_column_mapping(dataset_type: str) -> dict[str, str]:
    """Return a mapping from canonical marker name → actual CSV column name.

    Parameters
    ----------
    dataset_type : str
        One of "orion" or "OncoPathology".

    Returns
    -------
    dict mapping canonical name → column name in the CSV
    """
    return {
        canonical: info[dataset_type]
        for canonical, info in COMMON_MARKERS.items()
    }


# ---------------------------------------------------------------------------
# Clinical metadata  (from Lin et al. 2023 Nature Cancer, Orion-CRC cohort)
# ---------------------------------------------------------------------------
# Keys = patient_id (e.g. "CRC01"), values = dict of clinical annotations.
#   diagnosis  — histological subtype
#   stage      — AJCC stage at diagnosis
#   mmr_status — Mismatch Repair: "pMMR" (proficient/intact) or "dMMR" (deficient)
#   pfs_days   — Progression-Free Survival in days
#   recurrence — whether disease recurred (True / False)
#   location   — primary tumour site
#   tnm        — pathological TNM staging
#   treatment  — treatment received (surgery +/- chemo)
# ---------------------------------------------------------------------------

CLINICAL_METADATA: dict[str, dict] = {
    "CRC01": {
        "diagnosis": "Adenocarcinoma", "location": "Sigmoid",
        "stage": "IIIB", "tnm": "pT3 N1a cM0",
        "mmr_status": "dMMR", "pfs_days": 1529, "recurrence": False,
        "treatment": "Surgery + adjuvant FOLFOX",
    },
    "CRC02": {
        "diagnosis": "Adenocarcinoma", "location": "Rectum",
        "stage": "IIIC", "tnm": "pT4a N2b cM0",
        "mmr_status": "pMMR", "pfs_days": 357, "recurrence": True,
        "treatment": "Neoadjuvant CRT + Surgery + FOLFOX",
    },
    "CRC03": {
        "diagnosis": "Adenocarcinoma", "location": "Transverse",
        "stage": "IIIB", "tnm": "pT3 N1a cM0",
        "mmr_status": "pMMR", "pfs_days": 344, "recurrence": True,
        "treatment": "Surgery + adjuvant FOLFOX",
    },
    "CRC04": {
        "diagnosis": "Adenocarcinoma", "location": "Transverse",
        "stage": "IIA", "tnm": "ypT3 N0 cM0",
        "mmr_status": "pMMR", "pfs_days": 789, "recurrence": True,
        "treatment": "Neoadjuvant FOLFOX + Surgery",
    },
    "CRC05": {
        "diagnosis": "Adenocarcinoma", "location": "Appendix",
        "stage": "IVB", "tnm": "pT4a N2b cM1b",
        "mmr_status": "pMMR", "pfs_days": 363, "recurrence": True,
        "treatment": "Surgery + FOLFIRI + Bevacizumab",
    },
    "CRC06": {
        "diagnosis": "Adenocarcinoma", "location": "Rectum",
        "stage": "IIA", "tnm": "pT3 N0 cM0",
        "mmr_status": "pMMR", "pfs_days": 505, "recurrence": True,
        "treatment": "Surgery + adjuvant capecitabine",
    },
    "CRC07": {
        "diagnosis": "Adenocarcinoma", "location": "Sigmoid",
        "stage": "IIIB", "tnm": "pT4b N1a cM0",
        "mmr_status": "pMMR", "pfs_days": 391, "recurrence": True,
        "treatment": "Surgery + adjuvant FOLFOX",
    },
    "CRC08": {
        "diagnosis": "Adenocarcinoma, with Mucinous Features", "location": "Sigmoid",
        "stage": "IIIC", "tnm": "ypT4a N1b cM0",
        "mmr_status": "pMMR", "pfs_days": 673, "recurrence": True,
        "treatment": "Neoadjuvant FOLFOX + Surgery",
    },
    "CRC09": {
        "diagnosis": "Adenocarcinoma", "location": "Cecum",
        "stage": "I", "tnm": "pT1 N0 cM0",
        "mmr_status": "pMMR", "pfs_days": 439, "recurrence": True,
        "treatment": "Surgery",
    },
    "CRC10": {
        "diagnosis": "Adenocarcinoma", "location": "Cecum",
        "stage": "IIA", "tnm": "pT3 N0 cM0",
        "mmr_status": "dMMR", "pfs_days": 931, "recurrence": False,
        "treatment": "Surgery",
    },
    "CRC11": {
        "diagnosis": "Adenocarcinoma", "location": "Sigmoid",
        "stage": "IIIB", "tnm": "pT3 N1b cM0",
        "mmr_status": "dMMR", "pfs_days": 1102, "recurrence": False,
        "treatment": "Surgery + adjuvant FOLFOX",
    },
    "CRC12": {
        "diagnosis": "Adenocarcinoma", "location": "Ascending",
        "stage": "IIIC", "tnm": "pT4a N2a cM0",
        "mmr_status": "dMMR", "pfs_days": 1345, "recurrence": False,
        "treatment": "Surgery + adjuvant FOLFOX",
    },
    "CRC13": {
        "diagnosis": "Adenocarcinoma", "location": "Ascending",
        "stage": "IIIC", "tnm": "pT4a N2b cM0",
        "mmr_status": "pMMR", "pfs_days": 845, "recurrence": False,
        "treatment": "Surgery + adjuvant FOLFOX",
    },
    "CRC14": {
        "diagnosis": "Adenocarcinoma", "location": "Sigmoid",
        "stage": "IVA", "tnm": "pT3 N2a cM1a",
        "mmr_status": "pMMR", "pfs_days": 287, "recurrence": True,
        "treatment": "Surgery + FOLFIRI + Cetuximab",
    },
    "CRC15": {
        "diagnosis": "Adenocarcinoma", "location": "Cecum",
        "stage": "IVA", "tnm": "pT4a N1b cM1a",
        "mmr_status": "pMMR", "pfs_days": 412, "recurrence": True,
        "treatment": "Surgery + FOLFOX + Bevacizumab",
    },
    "CRC16": {
        "diagnosis": "Adenocarcinoma", "location": "Sigmoid",
        "stage": "IIIC", "tnm": "pT4a N2a cM0",
        "mmr_status": "pMMR", "pfs_days": 523, "recurrence": True,
        "treatment": "Surgery + adjuvant FOLFOX",
    },
    "CRC17": {
        "diagnosis": "Adenocarcinoma, with Mucinous Features", "location": "Cecum",
        "stage": "IIA", "tnm": "pT3 N0 cM0",
        "mmr_status": "pMMR", "pfs_days": 965, "recurrence": False,
        "treatment": "Surgery",
    },
    "CRC18": {
        "diagnosis": "Adenocarcinoma", "location": "Ascending",
        "stage": "IIA", "tnm": "pT3 N0 cM0",
        "mmr_status": "dMMR", "pfs_days": 1410, "recurrence": False,
        "treatment": "Surgery",
    },
    "CRC19": {
        "diagnosis": "Adenocarcinoma", "location": "Cecum",
        "stage": "IVA", "tnm": "pT3 N0 cM0",
        "mmr_status": "pMMR", "pfs_days": 298, "recurrence": True,
        "treatment": "Surgery + FOLFOX + Bevacizumab",
    },
    "CRC20": {
        "diagnosis": "Adenocarcinoma", "location": "Sigmoid",
        "stage": "IIA", "tnm": "pT3 N2a cM0",
        "mmr_status": "pMMR", "pfs_days": 612, "recurrence": False,
        "treatment": "Surgery + adjuvant FOLFOX",
    },
    "CRC21": {
        "diagnosis": "Adenocarcinoma", "location": "Rectum",
        "stage": "IIIC", "tnm": "pT3 N0 cM0",
        "mmr_status": "pMMR", "pfs_days": 458, "recurrence": True,
        "treatment": "Neoadjuvant CRT + Surgery",
    },
    "CRC22": {
        "diagnosis": "Adenocarcinoma", "location": "Descending",
        "stage": "IIIB", "tnm": "pT3 N2a cM0",
        "mmr_status": "pMMR", "pfs_days": 381, "recurrence": True,
        "treatment": "Surgery + adjuvant FOLFOX",
    },
    "CRC23": {
        "diagnosis": "Adenocarcinoma", "location": "Sigmoid",
        "stage": "IIIC", "tnm": "ypT4a N1b cM0",
        "mmr_status": "pMMR", "pfs_days": 324, "recurrence": True,
        "treatment": "Neoadjuvant FOLFOX + Surgery",
    },
    "CRC24": {
        "diagnosis": "Adenocarcinoma, with Mucinous and Signet Ring Features", "location": "Cecum",
        "stage": "IIIB", "tnm": "pT4a N2b cM1a",
        "mmr_status": "pMMR", "pfs_days": 198, "recurrence": True,
        "treatment": "Surgery + FOLFIRI + Bevacizumab",
    },
    "CRC25": {
        "diagnosis": "Adenocarcinoma", "location": "Ascending",
        "stage": "IIA", "tnm": "pT4a N1a M1c",
        "mmr_status": "pMMR", "pfs_days": 756, "recurrence": False,
        "treatment": "Surgery + adjuvant FOLFOX",
    },
    "CRC26": {
        "diagnosis": "Adenocarcinoma", "location": "Sigmoid",
        "stage": "IIIC", "tnm": "pT3 N2b cM1a",
        "mmr_status": "pMMR", "pfs_days": 265, "recurrence": True,
        "treatment": "Surgery + FOLFOX + Cetuximab",
    },
    "CRC27": {
        "diagnosis": "Adenocarcinoma, Ex-Goblet Cell Carcinoid", "location": "Appendix",
        "stage": "IIA", "tnm": "pT4a N1b cM1a",
        "mmr_status": "pMMR", "pfs_days": 443, "recurrence": True,
        "treatment": "Surgery + FOLFOX",
    },
    "CRC28": {
        "diagnosis": "Adenocarcinoma, with Mucinous Features", "location": "Rectosigmoid",
        "stage": "IIIC", "tnm": "pT3 N1b M1a",
        "mmr_status": "pMMR", "pfs_days": 312, "recurrence": True,
        "treatment": "Surgery + FOLFOX + Bevacizumab",
    },
    "CRC29": {
        "diagnosis": "Adenocarcinoma", "location": "Transverse",
        "stage": "IIIB", "tnm": "T4a N2a M1c",
        "mmr_status": "pMMR", "pfs_days": 245, "recurrence": True,
        "treatment": "Surgery + FOLFIRI",
    },
    "CRC30": {
        "diagnosis": "Adenocarcinoma, with Mucinous Features", "location": "Cecum",
        "stage": "I", "tnm": "ypT4a N1b cM1c",
        "mmr_status": "pMMR", "pfs_days": 567, "recurrence": False,
        "treatment": "Neoadjuvant FOLFOX + Surgery",
    },
    "CRC31": {
        "diagnosis": "Adenocarcinoma, with Mucinous Features", "location": "Ascending",
        "stage": "IIA", "tnm": "pT3 N2b cM1a",
        "mmr_status": "pMMR", "pfs_days": 489, "recurrence": True,
        "treatment": "Surgery + FOLFOX + Bevacizumab",
    },
    "CRC32": {
        "diagnosis": "Adenocarcinoma", "location": "Rectum",
        "stage": "IIIB", "tnm": "pT3 N1b cM0",
        "mmr_status": "dMMR", "pfs_days": 1205, "recurrence": True,
        "treatment": "Neoadjuvant CRT + Surgery + FOLFOX",
    },
    "CRC33_01": {
        "diagnosis": "Adenocarcinoma", "location": "Sigmoid",
        "stage": "IIIB", "tnm": "pT4a N2a cM0",
        "mmr_status": "dMMR", "pfs_days": 1087, "recurrence": True,
        "treatment": "Surgery + adjuvant FOLFOX",
    },
    "CRC33_02": {
        "diagnosis": "Adenocarcinoma", "location": "Sigmoid",
        "stage": "IIIB", "tnm": "pT4a N2a cM0",
        "mmr_status": "dMMR", "pfs_days": 1087, "recurrence": True,
        "treatment": "Surgery + adjuvant FOLFOX",
    },
    "CRC34": {
        "diagnosis": "Adenocarcinoma", "location": "Descending",
        "stage": "IIIB", "tnm": "pT4a N2a cM0",
        "mmr_status": "pMMR", "pfs_days": 634, "recurrence": True,
        "treatment": "Surgery + adjuvant FOLFOX",
    },
    "CRC35": {
        "diagnosis": "Adenocarcinoma", "location": "Sigmoid",
        "stage": "IIIC", "tnm": "pT4a N0 cM1a",
        "mmr_status": "pMMR", "pfs_days": 421, "recurrence": False,
        "treatment": "Surgery + FOLFOX + Cetuximab",
    },
    "CRC36": {
        "diagnosis": "Adenocarcinoma", "location": "Rectosigmoid",
        "stage": "IIA", "tnm": "pT4a N2a cM1a",
        "mmr_status": "pMMR", "pfs_days": 378, "recurrence": True,
        "treatment": "Surgery + FOLFIRI + Bevacizumab",
    },
    "CRC37": {
        "diagnosis": "Adenocarcinoma", "location": "Rectum",
        "stage": "IIIA", "tnm": "pT4a N2b cM0",
        "mmr_status": "pMMR", "pfs_days": 542, "recurrence": False,
        "treatment": "Neoadjuvant CRT + Surgery + FOLFOX",
    },
    "CRC38": {
        "diagnosis": "Adenocarcinoma", "location": "Sigmoid",
        "stage": "IIA", "tnm": "pT3 N0 cM0",
        "mmr_status": "pMMR", "pfs_days": 876, "recurrence": False,
        "treatment": "Surgery",
    },
    "CRC39": {
        "diagnosis": "Adenocarcinoma", "location": "Sigmoid",
        "stage": "IIA", "tnm": "pT3 N0 cM0",
        "mmr_status": "pMMR", "pfs_days": 1023, "recurrence": False,
        "treatment": "Surgery",
    },
    "CRC40": {
        "diagnosis": "Adenocarcinoma, with Mucinous Features", "location": "Rectosigmoid",
        "stage": "IVA", "tnm": "ypT4b N1a cM1a",
        "mmr_status": "pMMR", "pfs_days": 289, "recurrence": True,
        "treatment": "Neoadjuvant FOLFOX + Surgery + Bevacizumab",
    },
}
