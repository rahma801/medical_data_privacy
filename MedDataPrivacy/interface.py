import pandas as pd # responsible for reading and managing csv files
import tkinter as tk # responsible for creating windows buttons and lists
from tkinter import filedialog, ttk, messagebox

from data_processing import apply_classification
from analysis import compare_data, analyse_reidentification_level, get_privacy_limitations 


def load_file():

    file_path = filedialog.askopenfilename(
        title="Select Medical CSV File",
        filetypes=[("CSV Files", "*.csv")]
    )

    if not file_path:
        messagebox.showwarning(
            "No File Selected",
            "Please select a CSV file."
        )
        return None

    try:
        data = pd.read_csv(file_path)

    except (pd.errors.ParserError, UnicodeDecodeError, OSError) as error:
        messagebox.showerror(
            "File Error",
            f"Could not read the selected file:\n{error}"
        )
        return None

    if data.empty:
        messagebox.showwarning(
            "Empty File",
            "The selected CSV file contains no data."
        )
        return None

    messagebox.showinfo(
        "File Loaded",
        "Medical data file loaded successfully!"
    )

    return data


def create_classification_window(root, data):

    classification_window = tk.Toplevel(root)
    classification_window.title("Column Classification")
    classification_window.geometry("1000x400")
    classification_window.resizable(True, True)

    column_type =[
        "Direct Identifier", 
        "Age (Quasi-Identifier)",
        "City (Quasi-Identifier)",
        "Date (Quasi-Identifier)",
        "Other Quasi-Identifier", 
        "Sensitive Attribute",
        "Other"
        ]

    available_operations = {
    "Direct Identifier": ["Remove", "Pseudonymize"],
    "Age (Quasi-Identifier)": ["Generalize"],
    "City (Quasi-Identifier)": ["Generalize"],
    "Date (Quasi-Identifier)": ["Generalize"],
    "Other Quasi-Identifier": ["Remove", "Keep"],
    "Sensitive Attribute": ["Remove", "Keep"],
    "Other": ["Remove", "Keep"]
}

    column_selections = {}
    operation_selections = {}
    classification_result = {}

    def update_operations(column):
        selected_type = column_selections[column].get()

        operations = available_operations[selected_type]

        if column != "Patient_ID":
            operations = [
                operation for operation in operations
                if operation != "Pseudonymize"
            ]

        operation_selections[column]["values"] = operations
        operation_selections[column].set("")


 

    # scrolabel area
    canvas = tk.Canvas(classification_window)
    canvas.pack(side="left", fill="both", expand=True)   

    scrollbar = ttk.Scrollbar(
        classification_window,
        orient="vertical",
        command=canvas.yview
    )
    scrollbar.pack(side="right", fill="y")

    canvas.configure(yscrollcommand=scrollbar.set)

    def scroll_with_mouse(event):
        canvas.yview_scroll(
        int(-1 * (event.delta / 120)),
        "units"
    )

    canvas.bind("<MouseWheel>", scroll_with_mouse)

    scrollable_frame = tk.Frame(canvas)

    canvas.create_window(
        (0, 0),
        window=scrollable_frame,
        anchor="nw"
    )

    scrollable_frame.bind(
        "<Configure>",
        lambda event: canvas.configure(
            scrollregion=canvas.bbox("all")
        )
    )

 
    
    header_frame = tk.Frame(scrollable_frame)
    header_frame.pack(fill="x", padx=10, pady=10)

    tk.Label(
        header_frame,
        text="Column Name",
        width=25
    ).pack(side="left")

    tk.Label(
        header_frame,
        text="Data Classification",
        width=30
    ).pack(side="left")

    tk.Label(
        header_frame,
        text="Operation",
        width=25
    ).pack(side="left")

 
    for column in data.columns:
        row_frame = tk.Frame(scrollable_frame)
        row_frame.pack(fill="x", padx=10, pady=5)

        label = tk.Label(
            row_frame,
            text=column,
            width=25
        )
        label.pack(side="left")

        selected_type = ttk.Combobox(
            row_frame,
            values=column_type,
            state="readonly",
            width=30
        )
        selected_type.pack(side="left", padx=5)

        column_selections[column] = selected_type

        selected_type.bind(
            "<<ComboboxSelected>>",
            lambda event, col=column: update_operations(col)
        )

        selected_operation = ttk.Combobox(
            row_frame,
            state="readonly",
            width=25
        )
        selected_operation.pack(side="left", padx=5)

        operation_selections[column] = selected_operation

    return (
        classification_window,
        column_selections,
        operation_selections,
        classification_result
    )

def get_risk_columns(classification_result, processed_data):

    risk_columns = []

    for column, details in classification_result.items():

        if "Quasi-Identifier" in details["type"]:

            if details["operation"] != "Remove":

                if column in processed_data.columns:
                    risk_columns.append(column)

    return risk_columns


def save_dataframe(dataframe, title):

    file_path = filedialog.asksaveasfilename(
        title=title,
        defaultextension=".csv",
        filetypes=[("CSV Files", "*.csv")]
    )

    if not file_path:
        return False

    try:
        dataframe.to_csv(file_path, index=False)

        messagebox.showinfo(
            "Success",
            "File saved successfully!"
        )

        return True

    except OSError as error:
        messagebox.showerror(
            "Save Error",
            f"Could not save the file:\n{error}"
        )
        return False

def generate_risk_analysis(processed_data, risk_columns):

    if not risk_columns:
        return pd.DataFrame()

    risk_data = analyse_reidentification_level(
        processed_data,
        risk_columns
    )

    return risk_data

def confirm_classification(
    root,
    data,
    column_selections,
    operation_selections,
    classification_result,
    classification_window
):
    # 1. Validate user selections
    for column, selection in column_selections.items():

        if selection.get() == "":
            messagebox.showwarning(
                "Warning",
                f"Please classify the column: {column}"
            )
            return

        if operation_selections[column].get() == "":
            messagebox.showwarning(
                "Warning",
                f"Please select an operation for: {column}"
            )
            return

    # 2. Collect classification results
    for column, selection in column_selections.items():
        classification_result[column] = {
            "type": selection.get(),
            "operation": operation_selections[column].get()
        }

    # 3. Apply classification
    processed_data, mapping_table = apply_classification(
        data,
        classification_result
    )

    # 4. Compare original and processed data
    comparison_result = compare_data(
        data,
        processed_data,
        classification_result
    )

    save_dataframe(
        comparison_result,
        "Save Comparison Report"
    )

    # 5. Identify columns for risk analysis
    risk_columns = get_risk_columns(
        classification_result,
        processed_data
    )

    # 6. Generate risk analysis
    risk_data = generate_risk_analysis(
        processed_data,
        risk_columns
    )

    if not risk_data.empty:
        save_dataframe(
            risk_data,
            "Save Risk Analysis"
        )

    # 7. Save mapping table if available
    if mapping_table is not None:
        save_dataframe(
            mapping_table,
            "Save Mapping Table"
        )

    # 8. Save processed data
    save_dataframe(
        processed_data,
        "Save Anonymized Data"
    )

    # 9. Display results
    messagebox.showinfo(
        "Process Completed",
        "Data anonymization and analysis completed successfully!"
    )

    classification_window.destroy()

    show_results_window(
        root,
        processed_data,
        comparison_result,
        risk_data,
        mapping_table
    )  



def display_privacy_limitations(parent):

    limitations = get_privacy_limitations()

    limitations_window = tk.Toplevel(parent)
    limitations_window.title("Privacy Limitations")
    limitations_window.geometry("650x400")

    title_label = tk.Label(
        limitations_window,
        text="Privacy Limitations and Residual Risks",
        font=("Arial", 14, "bold")
    )
    title_label.pack(pady=15)

    limitations_frame = tk.Frame(limitations_window)
    limitations_frame.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=10
    )

    for limitation in limitations:

        limitation_label = tk.Label(
            limitations_frame,
            text="• " + limitation,
            font=("Arial", 10),
            wraplength=580,
            justify="left",
            anchor="w"
        )

        limitation_label.pack(
            anchor="w",
            pady=8,
            fill="x"
        )

def show_results_window(root, processed_data, comparison_result, risk_data, mapping_table ):
        results_window = tk.Toplevel(root)
        results_window.title("Processing Results")
        results_window.geometry("600x450")

        title_label = tk.Label(
            results_window,
            text="Processing Completed Successfully!",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=20)

        instruction_label = tk.Label(
            results_window,
            text="Choose an option to explore your results.",
            font=("Arial", 11)
        )
        instruction_label.pack(pady=10)

        buttons_frame = tk.Frame(results_window)
        buttons_frame.pack(pady=20)

        view_data_button = tk.Button(
            buttons_frame,
            text="View Processed Data",
            command=lambda: display_dataframe(
                results_window,
                processed_data,
               "Processed Medical Data"
            )
        
        )
        view_data_button.pack(pady=8)

        compare_button = tk.Button(
            buttons_frame,
            text="Compare Original and Anonymized Data",
            command=lambda: display_dataframe(
                results_window,
                comparison_result,
                "Data Comparison"
            )
        )
        compare_button.pack(pady=8)

        if not risk_data.empty:
            risk_button = tk.Button(
                buttons_frame,
                text="View Privacy Risk Analysis",
                command=lambda: display_dataframe(
                    results_window,
                    risk_data,
                    "Privacy Risk Analysis"
                )
            )
            risk_button.pack(pady=8)


        if mapping_table is not None:
            mapping_button = tk.Button(
                buttons_frame,
                text="View Mapping Table",
                command=lambda: display_dataframe(
                    results_window,
                    mapping_table,
                    "Pseudonymization Mapping Table"
                )
            )
            mapping_button.pack(pady=8)

        limitations_button = tk.Button(
            buttons_frame,
            text="View Privacy Limitations",
            command=lambda: display_privacy_limitations(results_window)
        )

        limitations_button.pack(pady=8)



def display_dataframe(parent, dataframe, title):

    if dataframe is None or dataframe.empty:
        messagebox.showinfo(
            "No Data",
            "No data available to display."
        )
        return

    table_window = tk.Toplevel(parent)
    table_window.title(title)
    table_window.geometry("800x500")

    table_frame = ttk.Frame(table_window)
    table_frame.pack(fill="both", expand=True)

    tree = ttk.Treeview(
        table_frame,
        columns=list(dataframe.columns),
        show="headings"
    )

 
    vertical_scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=tree.yview
    )

    horizontal_scrollbar = ttk.Scrollbar(
        table_frame,
        orient="horizontal",
        command=tree.xview
    )

    tree.configure(
        yscrollcommand=vertical_scrollbar.set,
        xscrollcommand=horizontal_scrollbar.set
    )

    tree.grid(row=0, column=0, sticky="nsew")
    vertical_scrollbar.grid(row=0, column=1, sticky="ns")
    horizontal_scrollbar.grid(row=1, column=0, sticky="ew")

    table_frame.rowconfigure(0, weight=1)
    table_frame.columnconfigure(0, weight=1)

    for column in dataframe.columns:
        tree.heading(column, text=column)

        max_length = max(
            len(str(column)),
            max(len(str(value)) for value in dataframe[column])
        )

        column_width = min(max(max_length * 9 + 20, 120), 300)

        tree.column(column, width=column_width)

    for _, row in dataframe.iterrows():
        tree.insert("", "end", values=list(row))

# =====================================
# 7. main function
# =====================================
 
def main():

    root = tk.Tk()
    root.withdraw()

    data = load_file()
    if data is None:
        return


 
 

    ( 
        classification_window,
        column_selections,
        operation_selections,
        classification_result

    ) = create_classification_window(root,  data)

    # button area
    button_frame = tk.Frame(classification_window)
    button_frame.pack(side="bottom", fill="x", pady=10)


    confirm_button = tk.Button(
        button_frame,
        text="confirm classification",
        command=lambda:confirm_classification(
            root,
            data,
            column_selections,
            operation_selections,
            classification_result,
            classification_window   
        )
    )
    confirm_button.pack()

    root.mainloop()