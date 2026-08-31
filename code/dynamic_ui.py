from PyQt5.QtWidgets import QWidget, QComboBox, QPushButton, QVBoxLayout, QLabel, QGridLayout, QDoubleSpinBox, QTextEdit, QHBoxLayout, QFileDialog
from widget_3d import Viewer
from data import *
from mbd import *
from geometry import *

M_NODE_DEFAULT = 1.0

class DynamicUI(QWidget):
    def __init__(self):
        """Initializes the class UI and declares the different usefull classes.
        """
        super().__init__()
        self.data_class = DataClass()
        self.init_ui()
        self.output_path = ""
        self.sim = MBDSimulation()

    def init_ui(self):
        """Initializes the UI
        """

        main_layout = QHBoxLayout()
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        left_widget.setLayout(left_layout)
        left_layout.addWidget(QLabel("Dynamic simulation geometry"))
        self.all_front_back = QComboBox()
        self.all_front_back.addItems(["All", "Quarter front", "Quarter back"])
        left_layout.addWidget(self.all_front_back)
        self.load_init_pos = QPushButton("Load initial position from file")
        self.load_init_pos.clicked.connect(self.get_from_file)
        left_layout.addWidget(self.load_init_pos)
        self.load_masses = QPushButton("Load masses from file")
        self.load_masses.clicked.connect(self.get_from_file)
        left_layout.addWidget(self.load_masses)
        self.load_dynamic_conditions = QPushButton("Load conditions from file")
        self.load_dynamic_conditions.clicked.connect(self.get_from_file)
        left_layout.addWidget(self.load_dynamic_conditions)
        spring_widget = QWidget()
        spring_layout = QGridLayout()
        spring_widget.setLayout(spring_layout)
        spring_layout.addWidget(QLabel("K front (N/mm)"), 0, 0)
        self.k_front = QDoubleSpinBox()
        self.k_front.setRange(0, 1000)
        self.k_front.setValue(80)
        spring_layout.addWidget(self.k_front, 0, 1)
        spring_layout.addWidget(QLabel("f front (N.s/mm)"), 1, 0)
        self.f_front = QDoubleSpinBox()
        self.f_front.setRange(0, 1000)
        self.f_front.setValue(2)
        spring_layout.addWidget(self.f_front, 1, 1)
        spring_layout.addWidget(QLabel("L0 front (mm)"), 2, 0)
        self.l0_front = QDoubleSpinBox()
        self.l0_front.setRange(0, 1000)
        self.l0_front.setValue(200)
        self.l0_front = QDoubleSpinBox()
        spring_layout.addWidget(self.l0_front, 2, 1)
        spring_layout.addWidget(QLabel("K back (N/mm)"), 3, 0)
        self.k_back = QDoubleSpinBox()
        self.k_back.setRange(0, 1000)
        self.k_back.setValue(80)
        spring_layout.addWidget(self.k_back, 3, 1)
        spring_layout.addWidget(QLabel("f back (N.s/mm)"), 4, 0)
        self.f_back = QDoubleSpinBox()
        self.f_back.setRange(0, 1000)
        self.f_back.setValue(2)
        spring_layout.addWidget(self.f_back, 4, 1)
        spring_layout.addWidget(QLabel("K tire (N/mm)"), 5, 0)
        self.k_tire = QDoubleSpinBox()
        self.k_tire.setRange(0, 1000)
        self.k_tire.setValue(200)
        spring_layout.addWidget(self.k_tire, 5, 1)
        spring_layout.addWidget(QLabel("L0 back (mm)"), 6, 0)
        self.l0_back = QDoubleSpinBox()
        spring_layout.addWidget(self.l0_back, 6, 1)
        spring_layout.addWidget(QLabel("Mass wheel (kg)"), 7, 0)
        self.mass_wheel = QDoubleSpinBox()
        self.mass_wheel.setRange(0, 1000)
        self.mass_wheel.setValue(30)
        spring_layout.addWidget(self.mass_wheel, 7, 1)
        spring_layout.addWidget(QLabel("Radius wheel (mm)"), 8, 0)
        self.radius_wheel = QDoubleSpinBox()
        self.radius_wheel.setRange(0, 1000)
        self.radius_wheel.setValue(300)
        spring_layout.addWidget(self.radius_wheel, 8, 1)
        left_layout.addWidget(spring_widget)
        left_layout.addStretch()
        main_layout.addWidget(left_widget, stretch=1)

        self.viewer = Viewer({
            "beams": True,
            "com": False,
            "perspective": True,
            "front": True,
            "back": True,
            "wheels": False,
            "symmetry": False,
        }, parent=self, is_animated=True)
        main_layout.addWidget(self.viewer, stretch=3)
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        right_widget.setLayout(right_layout)
        right_layout.addWidget(QLabel("Simulation conditions"))
        grid_widget = QWidget()
        grid_layout = QGridLayout()
        grid_widget.setLayout(grid_layout)
        grid_layout.addWidget(QLabel("Time step"), 0, 0)
        self.time_step = QDoubleSpinBox()
        self.time_step.setRange(0, 1)
        self.time_step.setValue(0.01)
        self.time_step.setDecimals(5)
        grid_layout.addWidget(self.time_step, 0, 1)
        grid_layout.addWidget(QLabel("Duration"), 1, 0)
        self.duration = QDoubleSpinBox()
        self.duration.setRange(0, 100)
        self.duration.setValue(10)
        grid_layout.addWidget(self.duration, 1, 1)
        right_layout.addWidget(grid_widget)
        right_layout.addWidget(QLabel("Output parameters"))
        self.text_edit = QTextEdit()
        self.text_edit.setPlaceholderText("Parameters")
        self.text_edit.setFixedSize(400, 200)
        right_layout.addWidget(self.text_edit)
        select_output_path = QPushButton("Select output path")
        select_output_path.clicked.connect(self.get_output_path)
        right_layout.addWidget(select_output_path)
        self.output_path_label = QLabel("Output path : ")
        right_layout.addWidget(self.output_path_label)
        self.compute_btn = QPushButton("Compute")
        self.compute_btn.clicked.connect(self.simulate)
        right_layout.addWidget(self.compute_btn)
        right_layout.addStretch()
        main_layout.addWidget(right_widget, stretch=1)
        self.setLayout(main_layout)

    def get_from_file(self):
        """Use the dataclass to add data stored in a CSV file.
        """
        filename = QFileDialog.getOpenFileName(self, 'Open File', '', 'CSV Files (*.csv)')
        self.data_class.get_from_file(filename[0])

    def get_output_path(self):
        """Select the path where the simulation will be saved.
        """
        self.output_path, _ = QFileDialog.getSaveFileName(self, "Select Output Path")
        self.output_path_label.setText(f"Output path : {self.output_path}")

    def simulate(self):
        """Launch the simulation.
        """
        duration = self.duration.value()
        time_step = self.time_step.value()
        self.sim.set_duration(duration, time_step)

        masses = []
        for i in range(len(excel_row_cols["masses"][0])): # Getting the masses
            try:
                v = self.data_class.get_value(f"m_{i}")
                if not np.isnan(v[0]):
                    masses.append(v)
            except KeyError:
                break

        points_fr_left = []
        points_bk_left = []

        for i in range(len(excel_row_cols["points"][0])//2): # Getting the points
            v = self.data_class.get_value(f"front_{i}")
            if not np.isnan(v[0]):
                points_fr_left.append(v[0:3])
            v = self.data_class.get_value(f"back_{i}")
            if not np.isnan(v[0]):
                points_bk_left.append(v[0:3])

        com, inertia, m_tot = get_com_inertia_m_tot(masses)

        real_com, real_mass = None, None # If we simulate a quarter, the "partial" COM will be at the level of the wheel and only one fraction of the mass will be simulated
        
        front_back_all = "front"
        if self.all_front_back.currentText() == "All":
            front_back_all = "all"
        elif self.all_front_back.currentText() == "Quarter back":
            front_back_all = "back"

        if front_back_all == "all":
            real_com = com
            real_mass = m_tot
        elif front_back_all == "front":
            real_com = points_fr_left[7] # Contact patch
            real_com[2] = com[2]
            fraction_on_front = (com[0] - points_fr_left[7][0]) / (points_fr_left[7][0] - points_bk_left[7][0])
            real_mass = fraction_on_front * m_tot
        elif front_back_all == "back":
            real_com = points_bk_left[7] # Contact patch
            real_com[2] = com[2]
            fraction_on_back = 1 - (com[0] - points_fr_left[7][0]) / (points_fr_left[7][0] - points_bk_left[7][0])
            real_mass = fraction_on_back * m_tot

        self.sim.add_node("com", real_mass, real_com)

        for i in range(len(excel_row_cols["points"][0])//2): # Adding the points and constraints
            m = M_NODE_DEFAULT if i != 6 else self.mass_wheel.value() # Center of the wheel
            if front_back_all == "all":
                self.sim.add_node(f"front_left_{i}", m, points_fr_left[i])
                self.sim.add_node(f"back_left_{i}", m, points_bk_left[i])
                # Symmetry
                p_1 = points_fr_left[i].copy()
                p_2 = points_bk_left[i].copy()
                p_1[1] = -p_1[1]
                p_2[1] = -p_2[1]
                self.sim.add_node(f"front_right_{i}", m, p_1)
                self.sim.add_node(f"back_right_{i}", m, p_2)
                if i == 6: # Wheel center
                    self.sim.add_constraint(f"front_left_{i}", "x")# Immobility on x axis
                    self.sim.add_constraint(f"front_right_{i}", "x")
                    self.sim.add_constraint(f"back_left_{i}", "x")
                    self.sim.add_constraint(f"back_right_{i}", "x")
                elif i == 7: # Contact patch
                    self.sim.add_immobility(f"front_left_{i}")
                    self.sim.add_immobility(f"front_right_{i}")
                    self.sim.add_immobility(f"back_left_{i}")
                    self.sim.add_immobility(f"back_right_{i}")

            elif front_back_all == "front":
                self.sim.add_node(f"front_left_{i}", m, points_fr_left[i])
                if i == 7: # Contact patch
                    self.sim.add_immobility(f"front_left_{i}")
                if i == 6: # Wheel center
                    self.sim.add_constraint(f"front_left_{i}", "x")
            elif front_back_all == "back":
                self.sim.add_node(f"back_left_{i}", m, points_bk_left[i])   
                if i == 7: # Contact patch
                    self.sim.add_immobility(f"back_left_{i}")
                if i == 6: # Wheel center
                    self.sim.add_constraint(f"back_left_{i}", "x")

        
        if front_back_all == "front":
            self.sim.add_constraint("com", "y")
            self.sim.add_constraint("front_left_0", "y") # Symmetry
            self.sim.add_constraint("front_right_3", "y")
        elif front_back_all == "back":
            self.sim.add_immobility("com")
            self.sim.add_immobility("back_left_0") # Symmetry
            self.sim.add_immobility("back_right_3")

        conns = self.get_conns_list(points_fr_left, points_bk_left, front_back_all)

        for conn in conns:
            l = np.linalg.norm(np.array(self.sim.original_coords[conn[0]]) - np.array(self.sim.original_coords[conn[1]]))
            self.sim.add_bar_connection(conn[0], conn[1], l)
        
        self.add_imposed_conds()

        # Adding the springs (wheels and dampers)
        self.add_springs(points_fr_left, points_bk_left, front_back_all)

        self.sim.solve()
        # self.sim.show_conns()

        self.add_points_to_viewer(front_back_all)

        self.save_output_parameters()

    def add_points_to_viewer(self, front_back_all: str):
        """We add the points of the articulations over time to the Viewer widget.

        Args:
            front_back_all (str): Wether we simulated the front ("front") the back ("back") or both ("all"
        """
        points_fr = []
        points_bk = []
        points_bk_right = []
        points_fr_right = []
        times = np.linspace(0, self.sim.duration, self.sim.n)
        for i in range(len(excel_row_cols["points"][0])//2):
            if front_back_all == "all":
                points_fr = self.append_to_list(points_fr, f"pos_front_left_{i}")
                points_bk = self.append_to_list(points_bk, f"pos_back_left_{i}")
                points_fr_right = self.append_to_list(points_fr_right, f"pos_front_right_{i}")
                points_bk_right = self.append_to_list(points_bk_right, f"pos_back_right_{i}")
                self.viewer.add_list_points(times=times, points_front_left=points_fr, points_front_right=points_fr_right, points_back_left=points_bk, points_back_right=points_bk_right)
            elif front_back_all == "front":
                points_fr.append(self.sim.original_coords[f"pos_front_left_{i}"])
                self.viewer.add_list_points(times=times, points_front_left=points_fr)
            elif front_back_all == "back":
                points_bk.append(self.sim.original_coords[f"pos_back_left_{i}"])
                self.viewer.add_list_points(times=times, points_back_left=points_bk)

    def append_to_list(self, list: list, key: str):
        """Adds the values (pos, vel etc to a list) TO CHECK !!

        Args:
            list (list): list
            key (str): name of the value (accel, pos, vel + node name)

        Returns:
            list: List with new elements
        """
        try:
            emts = self.sim.get_list_values(key)
            list.append(emts)
        except ValueError:
            pass

        return list

    def save_output_parameters(self):
        """We take the parameters that are going to be saved in a file from the textbox.
        """
        if self.output_path != "":
            text = str(self.text_edit.toPlainText())
            output_parameters = text.split("\n")

            for param in output_parameters:
                l_values = self.sim.get_list_values(param)
                self.data_class.add_value(param, l_values)
            
            self.data_class.save_to_file(self.output_path, output_parameters)       

    def add_springs(self, points_fr_left: list, points_bk_left: list, front_back_all: str):
        """Create the springs in the simulation class

        Args:
            points_fr_lef (list): Position of the points (front left)
            points_bk_left (list): Position of the points (back left)
            front_back_all (str): Wether we simulated the front ("front") the back ("back") or both ("all")
        """
        
        
        if front_back_all == "all":
            ind_1_fr, ind_2_fr = None, None
            if len(points_fr_left) < len(excel_row_cols["points"][0])//2: # Direct
                ind_1_fr, ind_2_fr = 10, 11
            else: # PR
                ind_1_fr, ind_2_fr = 14, 15
            self.sim.add_spring(f"front_left_{ind_1_fr}", f"front_left_{ind_2_fr}", self.l0_front.value(), self.k_front.value(), self.f_front.value(), True)
            self.sim.add_spring(f"front_right_{ind_1_fr}", f"front_right_{ind_2_fr}", self.l0_front.value(), self.k_front.value(), self.f_front.value(), True)
            self.sim.add_spring(f"front_left_6", f"front_left_7", self.radius_wheel.value(), self.k_tire.value(), 0, False)
            self.sim.add_spring(f"front_right_6", f"front_right_7", self.radius_wheel.value(), self.k_tire.value(), 0, False)

            ind_1_bk, ind_2_bk = None, None
            if len(points_bk_left) < len(excel_row_cols["points"][0])//2: # Direct
                ind_1_bk, ind_2_bk = 10, 11
            else: # PR
                ind_1_bk, ind_2_bk = 14, 15
            self.sim.add_spring(f"back_left_{ind_1_bk}", f"back_left_{ind_2_bk}", self.l0_back.value(), self.k_back.value(), self.f_back.value(), True)
            self.sim.add_spring(f"back_right_{ind_1_bk}", f"back_right_{ind_2_bk}", self.l0_back.value(), self.k_back.value(), self.f_back.value(), True)
            self.sim.add_spring(f"back_left_6", f"back_left_7", self.radius_wheel.value(), self.k_tire.value(), 0, False)
            self.sim.add_spring(f"back_right_6", f"back_right_7", self.radius_wheel.value(), self.k_tire.value(), 0, False)

        if front_back_all == "front":
            if len(points_fr_left) < len(excel_row_cols["points"][0])//2: # Direct
                self.sim.add_spring("front_left_10", "front_left_11", self.l0_front.value(), self.k_front.value(), self.f_front.value(), True)
            else: # PR
                self.sim.add_spring("front_left_14", "front_left_15", self.l0_front.value(), self.k_front.value(), self.f_front.value(), True)

            self.sim.add_spring("front_left_6", "front_left_7", self.radius_wheel.value(), self.k_tire.value(), 0, False)

        if front_back_all == "back":
            if len(points_bk_left) < len(excel_row_cols["points"][0])//2: # Direct
                self.sim.add_spring("back_left_10", "back_left_11", self.l0_back.value(), self.k_back.value(), self.f_back.value(), True)
            else: # PR
                self.sim.add_spring("back_left_14", "back_left_15", self.l0_back.value(), self.k_back.value(), self.f_back.value(), True)

            self.sim.add_spring("back_left_6", "back_left_7", self.radius_wheel.value(), self.k_tire.value(), 0, False)

    def add_imposed_conds(self):
        """Add the conditions imposed in a file over time (eg position of one node, force on one node)
        """
        times = self.data_class.get_value("times")
        for key in self.data_class.values.keys():
            if key.split("_")[0] == "f":
                coord_name = key.split("_")[1]
                l_forces = []
                f_values = self.data_class.get_value(key)
                for i in range(len(f_values)):
                    l = [0, 0, 0]
                    for cpt, c_name in enumerate(("x", "y", "z")):
                        if c_name == coord_name:
                            l[cpt] = f_values[i]
                    l_forces.append(l)
                self.sim.add_changing_force(key, times, l_forces)
            elif key.split("_")[0] == "pos":
                coord_name = key.split("_")[1]
                l_dplct = []
                d_values = self.data_class.get_value(key)
                for i in range(len(d_values)):
                    l = [None, None, None] # For external forces, we put zero but the deplacement is not zero here, it is only not known.
                    for cpt, c_name in enumerate(("x", "y", "z")):
                        if c_name == coord_name:
                            l[cpt] = d_values[i]
                    l_dplct.append(l)
                self.sim.add_changing_pos(key, times, l_dplct)

    def get_conns_list(self, points_fr_left: list, points_bk_left: list, front_back_all: str) -> list:
        """

        Args:
            points_fr_left (list): Points of the front left articulation
            points_bk_left (list): Points of the back left articulation
            front_back_all (str): "front", "back" or "all"

        Returns:
            list: List of connections
        """
        
        conns = []

        if front_back_all == "all":
            conns += self.get_conns_quarter(points_fr_left, "front_left")
            conns += self.get_conns_quarter(points_bk_left, "back_left")
            conns += self.get_conns_quarter(points_fr_left, "front_right")
            conns += self.get_conns_quarter(points_bk_left, "back_right")
            for side_prefix in ("left", "right"):
                # for ind_fr, ind_bk in zip(())
                conns += [
                    (f"front_{side_prefix}_{0}", f"back_{side_prefix}_{1}"),
                    (f"front_{side_prefix}_{2}", f"back_{side_prefix}_{3}"),
                    (f"front_{side_prefix}_{2}", f"back_{side_prefix}_{1}")
                ]
            conns += [
                ("front_left_3", "front_right_3"),
                ("front_left_1", "front_right_1"),
                ("front_left_3", "front_right_1"),
                ("back_left_0", "back_right_0"),
                ("back_left_2", "back_right_2"),
                ("back_left_0", "back_right_2"),
            ]

        elif front_back_all == "front":
            conns += self.get_conns_quarter(points_fr_left, "front_left")
        else:
            conns += self.get_conns_quarter(points_bk_left, "back_left")

        return conns
    
    def get_conns_quarter(self, points: list, prefix: str) -> list:
        """Conns on one quarter of the car

        Args:
            points (list): Points of the quarter
            prefix (str): Name of the quarter

        Returns:
            list: List of connections
        """
        conns = []
        if len(points) == len(excel_row_cols["points"][0])//2:# All the points (rocker suspension)
            for c in conns_def["rocker_upright_dyn"]:
                conns.append((
                    f"{prefix}_{c[0]}",
                    f"{prefix}_{c[1]}"
                ))
            for index in (0, 1, 2, 3, 9, 12, 13, 15): # Nodes that are attached to the body of the car
                conns.append((
                    f"{prefix}_{index}",
                    "com"
                ))
        else:
            for c in conns_def["direct_upright_dyn"]:
                conns.append((
                    f"{prefix}_{c[0]}",
                    f"{prefix}_{c[1]}"
                ))
            for index in (0, 1, 2, 3, 9, 11):
                conns.append((
                    f"{prefix}_{index}",
                    "com"
                ))

        return conns
        
        
        


    


