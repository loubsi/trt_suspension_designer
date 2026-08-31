import pandas as pd
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem, QPushButton

excel_row_cols = {
    "points": ([
        "front_0", "front_1", "front_2", "front_3", "front_4", "front_5", "front_6", "front_7", "front_8", "front_9", "front_10", "front_11", "front_12", "front_13", "front_14", "front_15",
        "back_0", "back_1", "back_2", "back_3", "back_4", "back_5", "back_6", "back_7", "back_8", "back_9", "back_10", "back_11", "back_12", "back_13", "back_14", "back_15"
    ],["x (mm)", "y (mm)", "z (mm)", "radius (mm)"]),

    "force_conditions": (["force_front_0", "force_front_1", "force_front_2", "force_front_3", "force_front_4", "force_front_5", "force_front_6", "force_front_7", "force_front_8", "force_front_9", "force_front_10", "force_front_11", "force_front_12", "force_front_13", "force_front_14",
    "force_back_0", "force_back_1", "force_back_2", "force_back_3", "force_back_4", "force_back_5", "force_back_6", "force_back_7", "force_back_8", "force_back_9", "force_back_10", "force_back_11", "force_back_12", "force_back_13", "force_back_14"], ["x (N)", "y (N)", "z (N)", "is_linked_to_frame 0/1"]),

    "masses": (["m_0", "m_1", "m_2", "m_3", "m_4", "m_5", "m_6", "m_7", "m_8", "m_9", "m_10", "m_11"], ["x_1 (mm)", "y_1 (mm)", "z_1 (mm)", "x_2 (mm)", "y_2 (mm)", "z_2 (mm)", "m (kg)"]),

    "geometry": [["com", "m_inert_c1", "m_inert_c2", "m_inert_c3", "m_tot"],["val_1", "val_2", "val_3"]]
}

conns_def = {
    "direct_upright": [
        (0, 4), (1, 4), (2, 5), (3, 5),
        (4, 5), (8, 9), (4, 8), (5, 8),
        (4, 6), (5, 6), (8, 6), (4, 10), 
        (5, 10), (8, 10), (4, 7), (5, 7), (8, 7), (10, 11),
    ],
    "rocker_upright": [
        (0, 4), (1, 4), (2, 5), (3, 5),
        (4, 5), (8, 9), (4, 8), (5, 8),
        (4, 6), (5, 6), (8, 6), (4, 10), 
        (5, 10), (8, 10), (4, 7), (5, 7), 
        (8, 7), (10, 11), (11, 12), (12, 14), 
        (11, 14), (11, 13), (13, 14), (12, 13), (14, 15)
    ],
    "direct_top_arm": [
        (0, 4), (1, 4), (2, 5), (3, 5),
        (4, 5), (8, 9), (4, 8), (5, 8),
        (4, 6), (5, 6), (8, 6), (2, 10), 
        (5, 10), (3, 10), (4, 7), (5, 7), (8, 7), (10, 11),
    ],
    "rocker_top_arm": [
        (0, 4), (1, 4), (2, 5), (3, 5),
        (4, 5), (8, 9), (4, 8), (5, 8),
        (4, 6), (5, 6), (8, 6), (2, 10), 
        (5, 10), (3, 10), (4, 7), (5, 7), 
        (8, 7), (10, 11), (11, 12), (12, 14), 
        (11, 14), (11, 13), (13, 14), (12, 13), (14, 15)
    ],
    "direct_bot_arm": [
        (0, 4), (1, 4), (2, 5), (3, 5),
        (4, 5), (8, 9), (4, 8), (5, 8),
        (4, 6), (5, 6), (8, 6), (0, 10), 
        (1, 10), (4, 10), (4, 7), (5, 7), (8, 7), (10, 11),
    ],
    "rocker_bot_arm": [
        (0, 4), (1, 4), (2, 5), (3, 5),
        (4, 5), (8, 9), (4, 8), (5, 8),
        (4, 6), (5, 6), (8, 6), (0, 10), 
        (1, 10), (4, 10), (4, 7), (5, 7), 
        (8, 7), (10, 11), (11, 12), (12, 14), 
        (11, 14), (11, 13), (13, 14), (12, 13), (14, 15)
    ],
    "direct_upright_dyn": [
        (0, 4), (1, 4), (2, 5), (3, 5),
        (4, 5), (8, 9), (4, 8), (5, 8),
        (4, 6), (5, 6), (8, 6), (4, 10), 
        (5, 10), (8, 10), (0, 1), (2, 3),
        (0, 2), (1, 3), (0, 3), (2, 11), (3, 11), (3, 9), (1, 9)
    ],
    "rocker_upright_dyn": [
        (0, 4), (1, 4), (2, 5), (3, 5),
        (4, 5), (8, 9), (4, 8), (5, 8),
        (4, 6), (5, 6), (8, 6), (4, 10), 
        (5, 10), (8, 10), (0, 1), (2, 3),
        (0, 2), (1, 3), (0, 3), (3, 9), (1, 9),
        (10, 11), (11, 12), (12, 14), 
        (11, 14), (11, 13), (13, 14), (12, 13),
        (2, 12), (3, 12), (2, 13), (3, 13), (2, 15), (3, 15)
    ],
}

springs_nodes = {
    "all": [],
    "front": [],
    "back": []
}



optimizables = ["h_com", "mass_f", "camber_f", "camber_b", "comp_ratio_f", "comp_ratio_b", "track_width_f", "track_width_b", "wheelbase", "scrub_radius", "kpi", "caster_f", "caster_b", "roll_h_f", "roll_h_b", "pitch_h", "pitch_f", "d_theta_10", "d_theta_45", "anti_dive", "anti_squat", "toe_f", "toe_b", "caster_gain_50", "toe_gain_50", "camber_gain_50"]
conditions = ["convergence", "tire_radius"]
excel_row_cols["geometry"][0] += optimizables

class DataClass:
    def __init__(self):
        """
        Handles data in different windows with a dict that contains lists.
        """
        self.values = {} # Dict de listes

    def set_value(self, name, value):
        """Adds or changes a value

        Args:
            name (str): name of the stored value
            value (_type_): List or unique value
        """
        try:
            self.values[name] = list(value)
        except TypeError:# Si pas convertible en liste (int ou float)
            self.values[name] = [value]

    def get_value(self, name: str) -> list:
        """Returns a value with its name

        Args:
            name (str): name of the stored value

        Returns:
            list: value
        """
        return self.values[name]

    def get_from_file(self, filename: str) -> None:
        """Opens a file and store all the columns in values

        Args:
            filename (str): Path to the file
        """
        df = None
        if filename.endswith(".csv"):
            df = pd.read_csv(filename)
        elif filename.endswith(".xlsx"):
            df = pd.read_excel(filename)
        else:
            print("Format de fichier non supporté :", filename)
            return

        for col in df.columns:
            self.values[col] = df[col].tolist()
        
    
    def save_to_file(self, filename: str, labels: list, row_labels=None, new_labels=None):
        """Saves the selected variables (names in labels) to a file. Row labels can be added and the labels name can be changed.

        Args:
            filename (str): Name of the file
            labels (list): List of the data to save to the file
            row_labels (_type_, optional): list of the row labels. Defaults to None.
            new_labels (_type_, optional): list of the new labels. Defaults to None.
        """
        
        data = {}
        max_len = 0

        if new_labels is not None and len(new_labels) != len(labels):
            print(f"Longueur de new_labels ({len(new_labels)}) != longueur de labels ({len(labels)}).")
            return

        # Extract required columns
        for cpt, label in enumerate(labels):
            if label in self.values:
                column_data = self.values[label]
                c_name = label
                if new_labels is not None:
                    c_name = new_labels[cpt]
                data[c_name] = column_data
                max_len = max(max_len, len(column_data))
            else:
                print(f"Colonne '{label}' absente de self.values")

        # Make columns the same length
        for label in data.keys():
            if len(data[label]) < max_len:
                data[label] += [None] * (max_len - len(data[label]))

        # Line labels
        if row_labels is not None:
            if len(row_labels) != max_len:
                print(f"Longueur de row_labels ({len(row_labels)}) != nombre de lignes ({max_len}).")
                return
            df = pd.DataFrame(data, index=row_labels)
            df.index.name = "ligne"  # facultatif : nommer la colonne d'index
        else:
            df = pd.DataFrame(data)

        # Save
        if filename.endswith(".csv"):
            df.to_csv(filename, index=True)
        elif filename.endswith(".xlsx"):
            df.to_excel(filename, index=True)
        else:
            print("Format de fichier non supporté :", filename)


class TableWindow(QDialog):
    def __init__(self, name: str, x_names: list, y_names: list):
        """A window that displays an excel style table to type data.

        Args:
            name (str): name of the file
            x_names (list): List of the column names
            y_names (list): List of the row names
        """
        
        super().__init__()
        self.setWindowTitle("Table")
        self.setGeometry(100, 100, 800, 500)

        self.data = None
        self.x_names = x_names
        self.y_names = y_names

        # Main layout
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        self.table = QTableWidget(len(y_names), len(x_names))
        self.table.setHorizontalHeaderLabels(x_names)
        self.table.setVerticalHeaderLabels(y_names)
        main_layout.addWidget(self.table)

        # Save data
        self.save_button = QPushButton("Save")
        self.save_button.clicked.connect(lambda: self.save_to_csv(f"{name}.csv"))
        main_layout.addWidget(self.save_button)


    def save_to_csv(self, filename: str):
        """Save the typed data to a csv file

        Args:
            filename (str): Name of the file
        """
        data = []

        for row in range(self.table.rowCount()):
            row_data = []
            for column in range(self.table.columnCount()):
                item = self.table.item(row, column)
                if item is None or item.text().strip() == "":
                    row_data.append("")  # cellule vide
                else:
                    t = item.text().strip()
                    try:
                        row_data.append(float(t))
                    except ValueError:
                        row_data.append(t)
            data.append(row_data)

        df = pd.DataFrame(data, columns=self.x_names, index=self.y_names)

        df.to_csv(filename, index_label="y_label")

        self.close()