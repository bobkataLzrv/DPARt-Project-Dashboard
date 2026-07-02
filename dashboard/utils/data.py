# dashboard/utils/data.py
import pandas as pd


def load_lower_level(filepath):
    try:
        if filepath.endswith(".csv"):
            df = pd.read_csv(filepath)

        elif filepath.endswith(".xlsx"):
            df = pd.read_excel(filepath)

        else:
            print("Unsupported file format")
            return None

        return df

    except Exception as e:
        print(f"Error loading file: {e}")
        return None


def load_province_level(
    vve_filepath="datasets/aantal en kenmerken VvE 2024 (1).xlsx",
    labels_filepath="datasets/Numbers and characteristics of VvE energy labels 2022.xlsx"
):
    try:
        vve_tables = {
            "table1": pd.read_excel(vve_filepath, sheet_name=" Table 1", header=2),
            "table2": pd.read_excel(vve_filepath, sheet_name=" Table 2", header=3),
            "table3": pd.read_excel(vve_filepath, sheet_name=" Table 3", header=3),
            "table12": pd.read_excel(vve_filepath, sheet_name=" Table 12", header=3),
        }

        energy_labels = pd.read_excel(
            labels_filepath,
            sheet_name=" Table",
            header=4
        )

        # Clean columns
        for key, df in vve_tables.items():
            df.columns = df.columns.astype(str).str.strip()

            if "Feature" in df.columns:
                df["Feature"] = df["Feature"].astype(str).str.strip()

            if "Category" in df.columns:
                df["Category"] = df["Category"].astype(str).str.strip()

        energy_labels.columns = energy_labels.columns.astype(str).str.strip()
        energy_labels = energy_labels.drop(columns=["Unnamed: 0"], errors="ignore")

        if "Feature" in energy_labels.columns:
            energy_labels["Feature"] = energy_labels["Feature"].astype(str).str.strip()

        if "Category" in energy_labels.columns:
            energy_labels["Category"] = energy_labels["Category"].astype(str).str.strip()

        return vve_tables, energy_labels

    except Exception as e:
        print(f"Error loading province data: {e}")
        return {}, pd.DataFrame()