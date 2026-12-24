# 1. import 
import pandas as pd 
import uuid

# 3. ========= anonymization functions ============


def generalise_age(data):
    data["Age"] = (data["Age"] // 10)*10
    data["Age"] = data["Age"].astype(str) + "-" + (data["Age"] + 9).astype(str)
    return data 

def generalise_city(data):
    city_mapping = {
        "Setif" : "eastern algeria",
        "Bejaia" : "eastern algeria",
        "Constantine" : "eastern algeria",
        "Algiers" : "northern algeria",
        "Oran" : "western algeria"
    }
    data["City"] = data["City"].replace(city_mapping)
    return data


def generalise_date(data):
    data["Admission_Date"] = pd.to_datetime(data["Admission_Date"])
    data["Admission_Date"] = data["Admission_Date"].dt.strftime("%Y-%m")
    return data


# 3. =============== pseudonymization ================

def pseudonymize_data(data):
    pseudonymized_data = data.copy()
    pseudonymized_data["Patient_ID"] = [f"PAT-{uuid.uuid4().hex[:8].upper()}"for _ in range(len(data))] # create random id
    mapping_table = pd.DataFrame({"Original_Patient_ID": data["Patient_ID"], "Pseudonym_ID": pseudonymized_data["Patient_ID"]}) # table that stors the original id and the pseudo one so we can go back to the original data

     
    return pseudonymized_data, mapping_table



def apply_classification(data, classification_result):

    processed_data = data.copy()
    mapping_table = None

    for column, details in classification_result.items():

        selected_type = details["type"]
        selected_operation = details["operation"]

        if selected_operation == "Remove":
            if column in processed_data.columns:
                processed_data = processed_data.drop(columns=[column])
        elif selected_operation == "Pseudonymize":
            if column == "Patient_ID":
                pseudonymized_data, mapping_table = pseudonymize_data(processed_data)
                processed_data = pseudonymized_data
            else:
                raise ValueError(f"pseudonymization is not supported for column: {column}")
        elif selected_operation == "Generalize":

            if selected_type == "Age (Quasi-Identifier)":
                processed_data = generalise_age(processed_data)

            elif selected_type == "City (Quasi-Identifier)":
                processed_data = generalise_city(processed_data)

            elif selected_type == "Date (Quasi-Identifier)":
                processed_data = generalise_date(processed_data)

    return processed_data, mapping_table