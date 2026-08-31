from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QPushButton, QTabWidget, QHBoxLayout, QTableWidget, QGridLayout, QComboBox, QDoubleSpinBox, QCheckBox, QDialog, QFileDialog
from PyQt5.QtGui import QPixmap
from widget_3d import Viewer
from data import *
from structure import *
import re

class StaticUI(QWidget):
    def __init__(self):
        """Constructor, calls child method to init the UI
        """
        super().__init__()
        self.data_class = DataClass()
        self.init_ui()

    def init_ui(self):
        """Places the different graphic components
        """
        main_layout = QHBoxLayout()
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        left_widget.setLayout(left_layout)
        left_layout.addWidget(QLabel("Suspension geometry"))
        self.load_points_button = QPushButton("Load position from file")
        self.load_points_button.clicked.connect(self.get_from_file)
        left_layout.addWidget(self.load_points_button)
        self.type_points_btn = QPushButton("Type position")
        self.type_points_btn.clicked.connect(self.type_points)
        left_layout.addWidget(self.type_points_btn)
        self.front_back = QComboBox()
        self.front_back.addItems(["Front", "Back"])
        left_layout.addWidget(self.front_back)
        self.spring_link_f = QComboBox()
        self.spring_link_f.addItems(["Link to upright (F)", "Link to upper arm (F)", "Link to lower arm (F)"])
        left_layout.addWidget(self.spring_link_f)
        self.spring_link_b = QComboBox()
        self.spring_link_b.addItems(["Link to upright (B)", "Link to upper arm (B)", "Link to lower arm (B)"])
        left_layout.addWidget(self.spring_link_b)
        self.fixed_car = QComboBox()
        self.fixed_car.addItems(["Fixed chassis", "Fixed ground"])
        left_layout.addWidget(self.fixed_car)
        left_layout.addWidget(QLabel("Geometric analysis"))
        self.load_geometric_conditions = QPushButton("Load conditions from file")
        self.load_geometric_conditions.clicked.connect(self.get_from_file)
        left_layout.addWidget(self.load_geometric_conditions)
        self.type_geometric_conditions = QPushButton("Type geometric conditions")
        self.type_geometric_conditions.clicked.connect(self.type_displacements)
        left_layout.addWidget(self.type_geometric_conditions)
        self.save_new_geometry = QPushButton("Save new geometry")
        self.save_new_geometry.clicked.connect(self.get_new_geometry)
        left_layout.addWidget(self.save_new_geometry)
        self.show_new_geometry = QPushButton("Show")
        self.show_new_geometry.clicked.connect(self.show_geom)
        left_layout.addWidget(self.show_new_geometry)
        left_layout.addStretch()
        main_layout.addWidget(left_widget)
        

        self.middle_widget = Viewer({
            "beams": True,
            "symmetry": False,
            "wheels": False,
            "perspective": True,
            "forces": False,
            "old_new": False,
            }, self)
        main_layout.addWidget(self.middle_widget)

        right_widget = QWidget()
        right_layout = QVBoxLayout()

        right_layout.addWidget(QLabel("Forces analysis"))
        self.load_forces_conditions = QPushButton("Load conditions from file")
        self.load_forces_conditions.clicked.connect(self.get_from_file)
        right_layout.addWidget(self.load_forces_conditions)
        self.type_forces_conditions = QPushButton("Type forces conditions")
        self.type_forces_conditions.clicked.connect(self.type_forces)
        right_layout.addWidget(self.type_forces_conditions)
        self.old_new = QComboBox()
        self.old_new.addItems(["Old geometry", "New geometry"])
        right_layout.addWidget(self.old_new)
        self.save_forces = QPushButton("Save analysis results")
        self.save_forces.clicked.connect(self.compute_save_forces)
        right_layout.addWidget(self.save_forces)
        # self.show_forces = QPushButton("Show analysis results")
        # right_layout.addWidget(self.show_forces)
        right_layout.addStretch()
        right_widget.setLayout(right_layout)
        main_layout.addWidget(right_widget)

        self.setLayout(main_layout)

    def get_from_file(self):
        """Use the dataclass to add data stored in a CSV file.
        """
        file_path, _ = QFileDialog.getOpenFileName(self, "Open File", "", "CSV Files (*.csv)")
        self.data_class.get_from_file(file_path)

    def type_points(self):
        """Opens a window to type points by hand
        """
        self.table_window_points = TableWindow("points_static",excel_row_cols["points"][0], excel_row_cols["points"][1][:-1])
        self.table_window_points.exec_()
        self.data_class.get_from_file("points_static.csv")
    
    def type_displacements(self):
        """Opens a window to type displacements by hand
        """
        self.table_window_deplacement = TableWindow("deplacement_static",excel_row_cols["points"][0], excel_row_cols["points"][1][:-1])
        self.table_window_deplacement.exec_()
        self.data_class.get_from_file("deplacement_static.csv")

    def type_forces(self):
        """Opens a window to type forces by hand
        """
        self.table_window_forces = TableWindow("force_conditions", excel_row_cols["force_conditions"][0], excel_row_cols["force_conditions"][1])
        self.table_window_forces.exec_()
        self.data_class.get_from_file("force_conditions.csv")

    def get_new_geometry(self):
        """Compute the new geometry (after applying the specified displacements) and save it in a CSV file.
        """

        prefix = "front"

        if self.front_back.currentText() == "Back":
            prefix = "back"

        struct = Structure()

        n_points = 0
        for i in range(len(excel_row_cols["points"][0])//2):
            v = self.data_class.get_value(f"{prefix}_{i}")[0:3]
            if not np.isnan(v[0]):
                n_points += 1
            else:
                break

        for i in range(n_points-1):#Le dernier est lié au ressort
            v = self.data_class.get_value(f"{prefix}_{i}")[0:3]
            struct.add_node(f"{i}", v)
            v_n = self.data_class.get_value(f"new_{prefix}_{i}")[0:3]
            deplct = []
            for j in range(3):
                if np.isnan(v_n[j]):
                    deplct.append(None)
                else:
                    deplct.append(v_n[j])
            struct.add_displacement(f"{i}", deplct)
                
        conns = []

        prefix_type_susp = "direct"

        if n_points == len(excel_row_cols["points"][0])//2:
            prefix_type_susp = "rocker"

        prefix_link = "upright"

        if (prefix == "front" and self.spring_link_f.currentIndex() == 1) or (prefix == "back" and self.spring_link_b.currentIndex() == 1):
            prefix_link = "top_arm"
        elif (prefix == "front" and self.spring_link_f.currentIndex() == 2) or (prefix == "back" and self.spring_link_b.currentIndex() == 2):
            prefix_link = "bot_arm"
            
        conns = conns_def[f"{prefix_type_susp}_{prefix_link}"][:-1] # The last connection is the spring. Making it rigid would block the movment 

        for c in conns:
            struct.add_bar_connection(f"{c[0]}", f"{c[1]}")
        
        struct.solve_geometry()

        labels = []

        fixed_chassis = True if self.fixed_car.currentText() == "Fixed chassis" else False
        v_translat = np.array([0, 0, 0])
        if not fixed_chassis:
            p_7 = struct.nodes["7"].new_coords
            v_translat = np.array([0, 0, -p_7[2]])

        for index in struct.nodes.keys():
            l = list(np.array(struct.nodes[index].new_coords) + v_translat)
            self.data_class.set_value(f"new_{prefix}_{index}", [float(v) for v in l])
            labels.append(f"new_{prefix}_{index}")
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save file",
            "",
            "CSV file (*.csv);;Excel file (*.xlsx)",
        )
        
        self.data_class.save_to_file(file_path, labels, excel_row_cols["points"][1][:-1]) # f"{prefix}_new_geometry.csv"
        self.show_geom()
    
    def show_geom(self):
        """Shows the new geometry in the 3D window
        """

        prefix = "front"

        if self.front_back.currentText() == "Back":
            prefix = "back"
        
        points = []
        points_new = []


        for i in range(len(excel_row_cols["points"][0])//2):
            try:          
                v = self.data_class.get_value(f"new_{prefix}_{i}")[0:3]
                if not np.isnan(v[0]):
                    points_new.append(v)
            except KeyError:
                pass
            try:
                v = self.data_class.get_value(f"{prefix}_{i}")[0:3]
                if not np.isnan(v[0]):
                    points.append(v)
            except KeyError:
                pass
        
        if points == []:
            points = None

        if points_new == []:
            points_new = None
            
        
        # forces
        forces = {}
        for key, value in self.data_class.values.items():
            pattern = r"^F_\d{1,2}_\d{1,2}$"
            if re.match(pattern, key):
                n_1, n_2 = key[2:].split("_")
                if int(n_1) > int(n_2):
                    n_1, n_2 = n_2, n_1
                    forces[f"{n_1}-{n_2}"] = -value[0]
                else:
                    forces[f"{n_1}-{n_2}"] = value[0]

        if forces == {}:
            forces = None


        if prefix == "front":
            self.middle_widget.update_points(points_front=points, new_front=points_new, forces=forces)
        else:
            self.middle_widget.update_points(points_back=points, new_back=points_new, forces=forces)

        # update_points
        if self.front_back.currentText() == "Front":
            self.middle_widget.options_changed({"front": True, "back": False})
        else:
            self.middle_widget.options_changed({"front": False, "back": True})

    def compute_save_forces(self):
        """Computes the forces and saves them to the excel file
        """

        prefix = "front"
        if self.front_back.currentText() == "Back":
            prefix = "back"

        struct = Structure()

        prefix_old = "" if self.old_new.currentText() == "Old geometry" else "new_"

        # Ajoute les noeuds à la structure
        for i in range(len(excel_row_cols["points"][0])//2):
            v = self.data_class.get_value(f"{prefix_old}{prefix}_{i}")[0:3]
            if not np.isnan(v[0]):
                struct.add_node(f"{i}", v)
            else:
                break

        # Ajoute les barres

        conns = []

        prefix_type_susp = "direct"

        if len(struct.nodes.keys()) == len(excel_row_cols["points"][0])//2:
            prefix_type_susp = "rocker"

        prefix_link = "upright"

        if (prefix == "front" and self.spring_link_f.currentIndex() == 1) or (prefix == "back" and self.spring_link_b.currentIndex() == 1):
            prefix_link = "top_arm"
        elif (prefix == "front" and self.spring_link_f.currentIndex() == 2) or (prefix == "back" and self.spring_link_b.currentIndex() == 2):
            prefix_link = "bot_arm"
            
        conns = conns_def[f"{prefix_type_susp}_{prefix_link}"]        

        
        for c in conns:
            struct.add_bar_connection(f"{c[0]}", f"{c[1]}")
        
        # Ajoute les forces et liens au bati

        for key in struct.nodes.keys():
            v = self.data_class.get_value(f"force_{prefix}_{key}")
            f = v[0:3]
            is_linked_to_frame = v[3]

            if is_linked_to_frame == 1:
                struct.add_link_to_frame(key)
            else:# forces exterieures seulement si non fixé au chassis
                force = []
                for i in range(3):
                    if np.isnan(f[i]):
                        force.append(None)
                    else:
                        force.append(f[i])
                if f != [None, None, None]:
                    struct.add_external_force(key, force)
        
        sol = struct.solve_forces()
        col_names = []
        for key, value in sol.items():
            self.data_class.set_value(key, value)
            col_names.append(key)

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save file",
            "",
            "CSV file (*.csv);;Excel file (*.xlsx)",
        )

        self.data_class.save_to_file(file_path, col_names)
        self.show_geom()

        

                
            

        
            

         