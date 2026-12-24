import pandas as pd

# 5. =========== risk analysis =============

def analyse_reidentification_level(data, columns):

    if not columns:
        return pd.DataFrame()

    risk_data = data.copy()

    risk_data["group_size"] = risk_data.groupby(
        columns,
        dropna=False
    )[columns[0]].transform("size")

    def classify_risk(group_size):

        if group_size == 1:
            return "High"

        elif group_size == 2:
            return "Medium"

        else:
            return "Lower"

    risk_data["risk_level"] = risk_data["group_size"].apply(
        classify_risk
    )

    return risk_data


def get_privacy_limitations():

    limitations = [
        "Anonymization does not guarantee complete protection against re-identification.",

        "External information may be combined with the transformed data to identify individuals.",

        "Rare combinations of age, location, and dates may increase re-identification risk.",

        "Pseudonymized data may still be linked to individuals through the mapping table.",

        "This program uses a simplified risk analysis and does not provide formal privacy guarantees.",

        "Sensitive medical information may still be disclosed even when direct identifiers are removed."
    ]

    return limitations


# 6. ========== comparison ==============


def compare_data(original_data, anonymized_data, classification_result):

    comparison = {
        "Information": [
            "Number of columns",
            "Number of records"
        ],

        "Original": [
            len(original_data.columns), 
            len(original_data)
        ],

        "Anonymized": [
            len(anonymized_data.columns),
            len(anonymized_data)
        ]
    }
    removed_columns = original_data.columns.difference(anonymized_data.columns)
    comparison["removed columns"] = [",".join(removed_columns), ""]

    retained_columns = original_data.columns.intersection(anonymized_data.columns)
    comparison["retained columns"] = [",".join(retained_columns), ""]

    generalized_columns = []

    for column, details in classification_result.items():
        if details["operation"] == "Generalize":
            if column in original_data.columns and column in anonymized_data.columns:
                if not original_data[column].equals(anonymized_data[column]):
                    generalized_columns.append(column)

    comparison["generalized columns"] = [ ",".join(generalized_columns),""]

    comparison_result = pd.DataFrame(comparison)
 
    return comparison_result

