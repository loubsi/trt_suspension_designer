from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QPushButton, QTabWidget, QHBoxLayout, QTableWidget, QGridLayout, QComboBox, QDoubleSpinBox, QCheckBox, QDialog, QFileDialog
from PyQt5.QtGui import QPixmap
from widget_3d import Viewer
from data import *
import numpy as np
from PyQt5.QtCore import Qt
from geometry import *
import os
from optimize import *

class PointsUI(QWidget):
    
    def __init__(self):
        """Constructor, this class contains the UI for everything related to the points (optimization, geometry analysis and visualization)
        """
        super().__init__()
        self.data_class = DataClass()
        self.init_ui()

    def init_ui(self):
        """Initializes the class UI and declares the different usefull classes.
        """
        
        self.params_row_count = 0


        tab_1_layout = QHBoxLayout() # A gauche points front/back, milieu visualisation, à droite critères
        widget_pos = QWidget()
        widget_pos_layout = QVBoxLayout()
        widget_pos_layout.addWidget(QLabel("Approximate points position"))
        self.load_points_button = QPushButton("Load from file")
        self.load_points_button.clicked.connect(self.get_from_file)
        widget_pos_layout.addWidget(self.load_points_button)
        self.type_points_btn = QPushButton("Type position")
        self.type_points_btn.clicked.connect(self.type_points)
        widget_pos_layout.addWidget(self.type_points_btn)

        image_points_pos = QLabel()
        script_path = os.path.dirname(os.path.abspath(__file__))
        # print(os.path.join(script_path, "assets", "image_points.png"))
        image_pos_pixmap = QPixmap(os.path.join(script_path, "assets", "image_points.png")) #image illustrative des points CHANGERRRRR
        pixmap_scaled = image_pos_pixmap.scaled(500, 350, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        image_points_pos.setPixmap(pixmap_scaled)
        widget_pos_layout.addWidget(image_points_pos)


        widget_pos_layout.addWidget(QLabel("Approximate masses and positions")) #Masse des composants et position
        self.load_masses_button = QPushButton("Load from file")
        self.load_masses_button.clicked.connect(self.get_from_file)
        widget_pos_layout.addWidget(self.load_masses_button)
        self.type_masses_btn = QPushButton("Type position")
        self.type_masses_btn.clicked.connect(self.type_masses)
        widget_pos_layout.addWidget(self.type_masses_btn)
        self.spring_link_f = QComboBox()
        self.spring_link_f.addItems(["Link to upright (F)", "Link to upper arm (F)", "Link to lower arm (F)"])
        widget_pos_layout.addWidget(self.spring_link_f)
        self.spring_link_b = QComboBox()
        self.spring_link_b.addItems(["Link to upright (B)", "Link to upper arm (B)", "Link to lower arm (B)"])
        widget_pos_layout.addWidget(self.spring_link_b)
        self.save_geom_analysis_btn = QPushButton("Save geometry analysis")
        self.save_geom_analysis_btn.clicked.connect(self.save_geom_analysis)
        widget_pos_layout.addWidget(self.save_geom_analysis_btn)
        self.show_btn = QPushButton("Show")
        self.show_btn.clicked.connect(self.show_3d)
        widget_pos_layout.addWidget(self.show_btn)
        widget_pos_layout.addStretch()
        widget_pos.setLayout(widget_pos_layout)
        tab_1_layout.addWidget(widget_pos)

        self.middle_widget = Viewer({
            "approximate_spheres": False,
            "beams": True,
            "com": False,
            "roll_axis": False,
            "perspective": True,
            "pitch_axis": False,
            "front": True,
            "back": True,
            "wheels": False,
            "symmetry": False,
            "masses": False,
        })
        tab_1_layout.addWidget(self.middle_widget)


        widget_opti = QWidget()
        widget_opti_layout = QVBoxLayout()
        widget_opti_layout.addWidget(QLabel("Geometric constraints"))
        self.fixed_spring_length = QCheckBox("Fixed spring length")
        widget_opti_layout.addWidget(self.fixed_spring_length)
        self.fixed_tire_radius = QCheckBox("Fixed tire radius")
        widget_opti_layout.addWidget(self.fixed_tire_radius)
        self.coplanar = QCheckBox("0, 1, 2, 3 on the same plane")
        widget_opti_layout.addWidget(self.coplanar)
        self.converging = QCheckBox("Converging tie rod")
        widget_opti_layout.addWidget(self.converging)
        label = QLabel("Note : some constraints could result in the points not being in their respective spheres")
        label.setWordWrap(True)  # Active le retour automatique à la ligne
        label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        label.setFixedWidth(350)
        widget_opti_layout.addWidget(label)

        widget_opti_layout.addWidget(QLabel("Parameters"))
        widget_grid = QWidget()
        self.grid_layout = QGridLayout()
        self.add_param_row()
        widget_grid.setLayout(self.grid_layout)
        widget_opti_layout.addWidget(widget_grid)
        self.add_param_row_btn = QPushButton("Add parameter")
        self.add_param_row_btn.clicked.connect(self.add_param_row)
        widget_opti_layout.addWidget(self.add_param_row_btn)
        self.best_points_btn = QPushButton("Compute + save points")
        self.best_points_btn.clicked.connect(self.best_points)
        widget_opti_layout.addWidget(self.best_points_btn)
        widget_opti_layout.addStretch()
        widget_opti.setLayout(widget_opti_layout)
        tab_1_layout.addWidget(widget_opti)

        # Visualisation
        self.setLayout(tab_1_layout)

        

    def save_geom_analysis(self):
        """Saves the geometrical analysis
        """
        points_fr = []
        points_bk = []
        masses = []
        cpt_f, cpt_b = 0, 0
        for i in range(len(excel_row_cols["points"][0])//2):
            v = self.data_class.get_value(f"front_{i}")
            if not np.isnan(v[0]):
                points_fr.append(v[0:3])
                cpt_f += 1
            v = self.data_class.get_value(f"back_{i}")
            if not np.isnan(v[0]):
                points_bk.append(v[0:3])
                cpt_b += 1

        for i in range(len(excel_row_cols["masses"][0])):
            v = self.data_class.get_value(f"m_{i}")
            if not np.isnan(v[0]):
                masses.append(v)

        prefix_link_front = "upright"
        if self.spring_link_f.currentIndex() == 1:
            prefix_link_front = "top_arm"
        elif self.spring_link_f.currentIndex() == 2:
            prefix_link_front = "bot_arm"

        prefix_link_back = "upright"
        if self.spring_link_b.currentIndex() == 1:
            prefix_link_back = "top_arm"
        elif self.spring_link_b.currentIndex() == 2:
            prefix_link_back = "bot_arm"

        prefix_type_front = "direct" if cpt_f < len(excel_row_cols["points"][0])//2 else "rocker"
        prefix_type_back = "direct" if cpt_b < len(excel_row_cols["points"][0])//2 else "rocker"
            
        conns_list = [
            conns_def[f"{prefix_type_front}_{prefix_link_front}"][:-1],
            conns_def[f"{prefix_type_back}_{prefix_link_back}"][:-1] # The last connection is the spring. Making it rigid would block the movment
        ] # Contains the list for the front and the back connections

        analysis = geometry_analysis(excel_row_cols["geometry"][0], points_fr, points_bk, masses, conns_list)

        for key, value in analysis.items():
            self.data_class.set_value(key, value)

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save file",
            "",
            "CSV file (*.csv);;Excel file (*.xlsx)",
        )

        self.data_class.save_to_file(file_path, excel_row_cols["geometry"][0], row_labels=excel_row_cols["geometry"][1])

    def add_param_row(self):
        """Adds a row for the optimization parameters
        """
        self.grid_layout.addWidget(QLabel(f"Optimizable : "), 2*self.params_row_count, 0)
        combo_box = QComboBox()
        combo_box.addItems(optimizables)
        self.grid_layout.addWidget(combo_box, 2*self.params_row_count, 1)
        self.grid_layout.addWidget(QLabel(f"Target value : "), 2*self.params_row_count, 2)
        spin_box_target = QDoubleSpinBox()
        spin_box_target.setRange(-10000, 10000)
        spin_box_target.setDecimals(1) # Nombre de chiffres après la virgule
        spin_box_target.setSingleStep(0.5)  # Incrément
        spin_box_target.setValue(1)
        self.grid_layout.addWidget(spin_box_target, 2*self.params_row_count, 3)
        self.grid_layout.addWidget(QLabel(f"weight : "), 2*self.params_row_count+1, 0)
        spin_box_weight = QDoubleSpinBox()
        spin_box_weight.setRange(-10000, 10000)
        spin_box_weight.setDecimals(1) # Nombre de chiffres après la virgule
        spin_box_weight.setSingleStep(0.5)  # Incrément
        spin_box_weight.setValue(1)
        self.grid_layout.addWidget(spin_box_weight, 2*self.params_row_count+1, 1)
        self.grid_layout.addWidget(QLabel(f"Tolerance : "), 2*self.params_row_count+1, 2)
        spin_box_tolerance = QDoubleSpinBox()
        spin_box_tolerance.setRange(-10000, 10000)
        spin_box_tolerance.setDecimals(1) # Nombre de chiffres après la virgule
        spin_box_tolerance.setSingleStep(0.5)  # Incrément
        spin_box_tolerance.setValue(1)
        self.grid_layout.addWidget(spin_box_tolerance, 2*self.params_row_count+1, 3)

        self.params_row_count += 1


    def get_from_file(self):
        """Use the dataclass to add data stored in a CSV file.
        """
        filename = QFileDialog.getOpenFileName(self, 'Open File', '', 'CSV Files (*.csv)')
        self.data_class.get_from_file(filename[0])
        # print(self.data_class.values)

    def show_3d(self):
        """Shows or updates the 3D view
        """
        # Checkboxes

        points_fr = []
        radius_fr = []
        points_bk = []
        radius_bk = []
        masses = []

        for i in range(len(excel_row_cols["points"][0])//2):
            v = self.data_class.get_value(f"front_{i}")
            if not np.isnan(v[0]):
                points_fr.append(v[0:3])
                if len(v) > 3:
                    radius_fr.append(v[-1])
            v = self.data_class.get_value(f"back_{i}")
            if not np.isnan(v[0]):
                points_bk.append(v[0:3])
                if len(v) > 3:
                    radius_bk.append(v[-1])

        for i in range(len(excel_row_cols["masses"][0])):
            try:
                v = self.data_class.get_value(f"m_{i}")
                if not np.isnan(v[0]):
                    masses.append(v)
            except KeyError:
                break
        
        if masses == []:
            masses = None
        if radius_bk == []:
            radius_bk = None
        if radius_fr == []:
            radius_fr = None

        # print(points_fr, points_bk)
        self.middle_widget.update_points(points_front=points_fr, points_back=points_bk, radius_front=radius_fr, radius_back=radius_bk, masses=masses)
        self.middle_widget.options_changed()



    def type_points(self):
        """Opens a window to type the points by hand
        """
        self.table_window_points = TableWindow("points",excel_row_cols["points"][0], excel_row_cols["points"][1])
        self.table_window_points.exec_()
        self.data_class.get_from_file("points.csv")
        # print(self.data_class.values)

    def type_masses(self):
        """Opens a window to type the masses by hand
        """
        self.table_window_masses = TableWindow("masses", excel_row_cols["masses"][0], excel_row_cols["masses"][1])
        self.table_window_masses.exec_()
        self.data_class.get_from_file("masses.csv")

    def best_points(self):
        """Finds the best points by optimizing and saves them (called by the button)
        """

        points_fr = np.zeros((len(excel_row_cols["points"][0])//2, 3))
        radius_fr = np.zeros(len(excel_row_cols["points"][0])//2)
        points_bk = np.zeros((len(excel_row_cols["points"][0])//2, 3))
        radius_bk = np.zeros(len(excel_row_cols["points"][0])//2)
        masses = []
        cpt_f, cpt_b = 0, 0
        for i in range(len(excel_row_cols["points"][0])//2):
            v = self.data_class.get_value(f"front_{i}")
            if not np.isnan(v[0]):
                points_fr[i] = v[:-1]
                radius_fr[i] = v[-1]
                cpt_f += 1
            v = self.data_class.get_value(f"back_{i}")
            if not np.isnan(v[0]):
                points_bk[i] = v[:-1]
                radius_bk[i] = v[-1]
                cpt_b += 1
                # points_bk.append(v[:-1])
                # radius_bk.append(v[-1])

        for i in range(len(excel_row_cols["masses"][0])):
            v = self.data_class.get_value(f"m_{i}")
            if not np.isnan(v[0]):
                masses.append(v)

        points = np.zeros((len(excel_row_cols["points"][0]), 3))
        points[0:len(excel_row_cols["points"][0])//2] = points_fr
        points[len(excel_row_cols["points"][0])//2:] = points_bk
        radiuses = np.zeros(len(excel_row_cols["points"][0]))
        radiuses[0:len(excel_row_cols["points"][0])//2] = radius_fr
        radiuses[len(excel_row_cols["points"][0])//2:] = radius_bk
        masses = np.array(masses)
        values_names = []
        targets = []
        tolerances = []
        weights = []

        for i in range(0, 2*self.params_row_count, 2):
            values_names.append(self.grid_layout.itemAtPosition(i, 1).widget().currentText())
            targets.append(float(self.grid_layout.itemAtPosition(i, 3).widget().value()))
            weights.append(float(self.grid_layout.itemAtPosition(i+1, 1).widget().value()))
            tolerances.append(float(self.grid_layout.itemAtPosition(i+1, 3).widget().value()))

        options_constraints = {}

        for name, checkbox in zip(("fixed_spring", "fixed_tire", "chassis_plane", "converging"), (self.fixed_spring_length, self.fixed_tire_radius, self.coplanar, self.converging)):
            options_constraints[name] = checkbox.isChecked()

        # Getting the connection lists

        prefix_link_front = "upright"
        prefix_link_back = "upright"

        if self.spring_link_f.currentIndex() == 1:
            prefix_link_front = "top_arm"
        elif self.spring_link_f.currentIndex() == 2:
            prefix_link_front = "bot_arm"

        if self.spring_link_b.currentIndex() == 1:
            prefix_link_back = "top_arm"
        elif self.spring_link_b.currentIndex() == 2:
            prefix_link_back = "bot_arm"

        prefix_type_front = "direct" if cpt_f < len(excel_row_cols["points"][0])//2 else "rocker"
        prefix_type_back = "direct" if cpt_b < len(excel_row_cols["points"][0])//2 else "rocker"
            
        conns_list = [
            conns_def[f"{prefix_type_front}_{prefix_link_front}"][:-1],
            conns_def[f"{prefix_type_back}_{prefix_link_back}"][:-1]
        ] # Contains the list for the front and the back connections 

        geometry, costs = optimize(points, radiuses, masses, values_names, targets, tolerances, weights, options_constraints, conns_list)

        labels = [f"new_{txt}" for txt in excel_row_cols["points"][0]]

        for cpt, point in enumerate(geometry):
            self.data_class.set_value(labels[cpt], point)
        

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save file",
            "",
            "CSV file (*.csv);;Excel file (*.xlsx)",
        )

        self.data_class.save_to_file(file_path, labels, excel_row_cols["points"][1][:-1], excel_row_cols["points"][0])


