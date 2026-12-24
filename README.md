# medical_data_privacy


##Project Overview

Medical Data Privacy is a Python-based application developed as a mini-project for the Security and Privacy module.

The application aims to reduce privacy risks in medical datasets by applying anonymization and pseudonymization techniques.

Features

- Load medical datasets in CSV format.
- Manually classify dataset columns.
- Select privacy operations for each column.
- Remove direct identifiers.
- Pseudonymize patient identifiers.
- Generalize sensitive information such as age, city, and admission dates.
- Perform a simplified privacy risk analysis.
- Compare original and processed data.
- Export processed data and analysis results.
  
The application provides a graphical user interface (GUI) that allows users to interact with the dataset and apply privacy operations.

##Technologies Used

- Python 3.13
- Pandas
- Tkinter
- CSV

Installation

1. Install Python on your computer.
2. Install the required library:

python -m pip install pandas

How to Run

1. Download or clone this repository.
2. Open a terminal in the project directory.
3. Run the following command:
   python main.py

4. Select a CSV dataset through the application interface.
5. Classify the columns and choose the appropriate privacy operations.

##Project Structure

MedicalDataPrivacy/
│
├── data/
├── analysis.py
├── data_processing.py
├── interface.py
└── main.py

- "main.py": Application entry point.
- "interface.py": Graphical user interface.
- "data_processing.py": Data transformation functions.
- "analysis.py": Privacy risk analysis.
- "data/": Sample medical dataset.

##Dataset
The project uses fictional medical data for demonstration and testing purposes. No real patient information is used.

##Limitations

The privacy risk analysis provides a simplified assessment based on group sizes. It is not a formal implementation or guarantee of k-anonymity.

Authors

- Rahma Rouabhi
- Safa Baghiani





