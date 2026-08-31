import sys
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QPushButton, QCheckBox, QGridLayout, QHBoxLayout
from PyQt5.QtCore import Qt, QTimer
import pyvista as pv
from pyvistaqt import QtInteractor
import numpy as np
from geometry import *
from data import *
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.cm as cm
import matplotlib.colors as mcolors


class PyVistaWidget(QWidget):
    
    def __init__(self, parent=None):
        """Constructor

        Args:
            parent (_type_, optional): Parent Widget. Defaults to None.
        """
        super().__init__(parent)

        self.points_front = None
        self.points_back = None
        self.points_front_right = None
        self.points_back_right = None
        self.radius_front = None
        self.radius_back = None
        self.masses = None
        self.forces = None
        self.new_front = None
        self.new_back = None
        self.get_color = None

        self.objects = {}

        self.to_be_drawn = True # Do we need to draw the scene from scratch or just update the points

        # Layout
        layout = QVBoxLayout(self)
        self.plotter = QtInteractor(self)
        layout.addWidget(self.plotter.interactor)
        self.setLayout(layout)

        # Apparence de la scène
        self.plotter.set_background("paleturquoise")
        # self.plotter.enable_shadows()
        self.plotter.add_axes()
    

    def closeEvent(self, event):
        """Handles the closing

        Args:
            event (_type_): Qt event
        """
        try:
            self.plotter.close()  # PyVista Plotter
            self.plotter = None
        except Exception:
            pass
        event.accept()

    def update_points(self, points_front=None, points_back=None, radius_front=None, points_front_right=None, points_back_right=None, radius_back=None, masses=None, forces=None, new_front=None, new_back=None):
        """Updates the points in the class before displaying

        Args:
            points_front (_type_, optional): List of the points at the front. Defaults to None.
            points_back (_type_, optional): List of the points at the back. Defaults to None.
            radius_front (_type_, optional): List of the radiuses around the points. Defaults to None.
            points_front_right (_type_, optional): Idem. Defaults to None.
            points_back_right (_type_, optional): Can be specified if different from the symmetry. Defaults to None.
            radius_back (_type_, optional): Idem. Defaults to None.
            masses (_type_, optional): List of the masses. Defaults to None.
            forces (_type_, optional): Forces on the bars. Defaults to None.
            new_front (_type_, optional): New front to show before / after. Defaults to None.
            new_back (_type_, optional): Idem. Defaults to None.
        """
        for value, class_value in zip((points_front, points_back, radius_front, radius_back, masses, new_front, new_back), (self.points_front, self.points_back, self.radius_front, self.radius_back, self.masses, self.new_front, self.new_back)):
            if value is not None and class_value is not None:
                if len(value) != len(class_value):
                    self.to_be_drawn = True
            elif value is None and class_value is not None:
                self.to_be_drawn = True

        self.points_front = points_front
        self.points_back = points_back
        self.radius_front = radius_front
        self.radius_back = radius_back
        self.masses = masses
        self.forces = forces
        self.new_front = new_front
        self.new_back = new_back
        self.points_front_right = points_front_right
        self.points_back_right = points_back_right
        

    def clear_scene(self):
        """Clears the scene"""
        self.plotter.clear() 

    def reset_camera(self):
        """Resets the camera"""
        self.plotter.reset_camera()


    def update_graphics(self, options, get_color=None, graphics_options_changed=True):
        """Updates the graphics of the 3D window. Reset and redrawn if necessary (to_be_drawn or graphics options changed). Else, we just move the points for smoother animation.

        Args:
            options (dict): Options for the graphics
            get_color (function, optional): Function to get the color of the bars. Defaults to None.
            graphics_options_changed (bool, optional): Whether the graphics options have changed. Defaults to True.
        """
        if graphics_options_changed == True or self.to_be_drawn == True:
            self.clear_scene()
            self.to_be_drawn = True
            self.objects = {}
        self.get_color = get_color

        if self.points_front_right is not None and self.points_back_right is not None:
            self.draw_suspension(self.points_front, self.radius_front, options, to_be_drawn=self.to_be_drawn)
            self.draw_suspension(self.points_front_right, self.radius_front, options, to_be_drawn=self.to_be_drawn)
            self.draw_suspension(self.points_back, self.radius_back, options, to_be_drawn=self.to_be_drawn)
            self.draw_suspension(self.points_back_right, self.radius_back, options, to_be_drawn=self.to_be_drawn)
        else:
            pts_to_draw_front = self.new_front if options.get("old_new", False) else self.points_front
            pts_to_draw_back  = self.new_back if options.get("old_new", False) else self.points_back

            if options["front"] == True:
                self.draw_suspension(pts_to_draw_front, self.radius_front, options, to_be_drawn=self.to_be_drawn)
            if options["back"] == True:
                self.draw_suspension(pts_to_draw_back, self.radius_back, options, to_be_drawn=self.to_be_drawn)
            self.draw_masses(self.masses, options)            
            
        self.reset_camera()

    def draw_masses(self, masses: list, options: dict, to_be_drawn: bool=True):
        """Draws the masses of the suspension (Big transparent cubes)

        Args:
            masses (list): List of the masses
            options (dict): Options for the graphics
            to_be_drawn (bool, optional): Whether to draw the masses. Defaults to True.
        """
        if options["masses"] == True:
            for cpt, mass in enumerate(masses):
                p_1, p_2 = np.array(mass)[0:3], np.array(mass)[3:6]
                self.draw_rect(p_1, p_2, to_be_drawn=to_be_drawn, obj_name=f"mass_{cpt}")
        if options["com"] == True:
            com, _inertia, _m = get_com_inertia_m_tot(masses)
            self.draw_sphere(com, 50, color="red", to_be_drawn=to_be_drawn, obj_name="com")

    def draw_wheel(self, point, normal, radius: float, width: float, thickness, color="black", to_be_drawn=True, obj_name=None):
        """Draws a wheel. NEEDS TO BE MODIFIED for animation and inner void

        Args:
            point (_type_): _description_
            normal (_type_): _description_
            radius (float): _description_
            width (float): _description_
            thickness (_type_): _description_
            color (str, optional): _description_. Defaults to "black".
            to_be_drawn (bool, optional): _description_. Defaults to True.
            obj_name (_type_, optional): _description_. Defaults to None.
        """

        outer = pv.Cylinder(center=point, direction=normal, radius=radius, height=width, resolution=20)
        # inner = pv.Cylinder(center=point - normal*1e-3, direction=normal, radius=radius - thickness, height=width+1e-3, resolution=20)
        # wheel = outer.boolean_difference(inner)
        self.plotter.add_mesh(outer, color=color, opacity=0.5)

    def get_force_or_none(self, index, options):
        """Force corresponding to an index or none
        

        Args:
            index (_type_): _description_
            options (_type_): _description_

        Returns:
            _type_: _description_
        """
        if options["forces"] == True:
            return self.forces[index]
        else:
            return None

    def draw_suspension(self, points, radius, options, forces=None, to_be_drawn=True, front_back="front", left_right="left"):
        """Displays a suspension

        Args:
            points (_type_): _description_
            radius (_type_): _description_
            options (_type_): _description_
            forces (_type_, optional): _description_. Defaults to None.
            to_be_drawn (bool, optional): _description_. Defaults to True.
            front_back (str, optional): _description_. Defaults to "front".
            left_right (str, optional): _description_. Defaults to "left".
        """
        if options["perspective"] == False:
            self.plotter.camera.parallel_projection = True
        else:
            self.plotter.camera.parallel_projection = False
        
        if options["beams"] == True:
            self.draw_bar_between_points(points[0], points[4], color="blue", radius=10, force=self.get_force_or_none("0-4", options), to_be_drawn=to_be_drawn, obj_name=f"{front_back}_{left_right}_0-4")
            self.draw_bar_between_points(points[1], points[4], color="blue", radius=10, force=self.get_force_or_none("1-4", options), to_be_drawn=to_be_drawn, obj_name=f"{front_back}_{left_right}_1-4")
            self.draw_bar_between_points(points[2], points[5], color="blue", radius=10, force=self.get_force_or_none("2-5", options), to_be_drawn=to_be_drawn, obj_name=f"{front_back}_{left_right}_2-5")
            self.draw_bar_between_points(points[3], points[5], color="blue", radius=10, force=self.get_force_or_none("3-5", options), to_be_drawn=to_be_drawn, obj_name=f"{front_back}_{left_right}_3-5")
            self.draw_bar_between_points(points[4], points[5], color="blue", radius=10, force=self.get_force_or_none("4-5", options), to_be_drawn=to_be_drawn, obj_name=f"{front_back}_{left_right}_4-5")
            self.draw_bar_between_points(points[8], points[9], color="green", radius=10, force=self.get_force_or_none("8-9", options), to_be_drawn=to_be_drawn, obj_name=f"{front_back}_{left_right}_8-9")
        # Trouve point intermédiaire situé sur 45, perpendiculaire à cette barre (porte-moyeu) et passant par 6
        
        p_6 = np.array(points[6])
        p_7 = np.array(points[7])
        # v_45_unit = (p_5 - p_4) / np.linalg.norm(p_5 - p_4)
        # v_46 = p_6 - p_4
        # t = np.dot(v_46, v_45_unit)
        p_inter = get_point_inter(points)
        wheel_axis = p_6 - p_inter
        wheel_axis = wheel_axis / np.linalg.norm(wheel_axis)
        if options["beams"] == True:            
            self.draw_bar_between_points(p_inter, p_6, color="blue", radius=30, to_be_drawn=to_be_drawn, obj_name=f"{front_back}_{left_right}_inter-6")  # todo changer

        if options["wheels"] == True:
            wheel_radius = np.linalg.norm(p_7 - p_6)
            self.draw_wheel(p_inter, wheel_axis, wheel_radius, 150, 50, color="black", to_be_drawn=to_be_drawn, obj_name=f"{front_back}_{left_right}_wheel")

        if len(points) == len(excel_row_cols["points"][0])//2:#Suspension avec rocker
            self.draw_rocker(points[11], points[12], points[14])
            if options["beams"] == True:
                self.draw_bar_between_points(points[10], points[11], color="blue", radius=10, force=self.get_force_or_none("10-11", options), to_be_drawn=to_be_drawn, obj_name=f"{front_back}_{left_right}_10-11")
                self.draw_bar_between_points(points[14], points[15], color="red", radius=10, force=self.get_force_or_none("13-14", options), to_be_drawn=to_be_drawn, obj_name=f"{front_back}_{left_right}_13-14")

        else:
            if options["beams"] == True:
                self.draw_bar_between_points(points[10], points[11], color="red", radius=10, force=self.get_force_or_none("10-11", options), to_be_drawn=to_be_drawn, obj_name=f"{front_back}_{left_right}_10-11")

        if options["approximate_spheres"] == True:
            for i in range(len(points)):
                self.draw_sphere(points[i], radius[i], to_be_drawn=to_be_drawn, obj_name=f"{front_back}_{left_right}_sphere_{i}")
        
        if options["symmetry"] == True:
            p_copy = np.copy(points)
            n_p, _dim = p_copy.shape
            for i in range(n_p):
                p_copy[i, 1] = -p_copy[i, 1]
            
            opt_cpy = dict(options)
            opt_cpy["symmetry"] = False
            self.draw_suspension(p_copy, radius, opt_cpy, front_back=front_back, left_right="right", to_be_drawn=to_be_drawn)

        

    def change_view(self, view: str):
        """Changes the view according to the parameter

        Args:
            view (str): "side" "top" or "front
        """
        if view == "side":
            self.plotter.view_xz()
        elif view == "top":
            self.plotter.view_xy()
        elif view == "front":
            self.plotter.view_yz()

    def draw_rocker(self, p_8, p_9, p_10, thickness=20.0, color="orange", to_be_drawn=True, obj_name=None):
        """Draws a rocker (triangular prism)

        Args:
            p_8 (_type_): _description_
            p_9 (_type_): _description_
            p_10 (_type_): _description_
            thickness (float, optional): _description_. Defaults to 20.0.
            color (str, optional): _description_. Defaults to "orange".
            to_be_drawn (bool, optional): _description_. Defaults to True.
            obj_name (_type_, optional): _description_. Defaults to None.
        """
        p_8, p_9, p_10 = np.array(p_8), np.array(p_9), np.array(p_10)
        v_normal = np.cross(p_9 - p_8, p_10 - p_8)
        v_normal = v_normal / np.linalg.norm(v_normal)
        points = np.array([p_8 - 0.5*thickness*v_normal, p_9 - 0.5*thickness*v_normal, p_10 - 0.5*thickness*v_normal, p_8 + 0.5*thickness*v_normal, p_9 + 0.5*thickness*v_normal, p_10 + 0.5*thickness*v_normal])
        faces = [
            3, 0, 1, 2,        # triangle bas
            3, 3, 5, 4,        # triangle haut (attention à l'ordre pour la normale)
            4, 0, 3, 4, 1,     # face latérale 1
            4, 1, 4, 5, 2,     # face latérale 2
            4, 2, 5, 3, 0 
        ]
        if to_be_drawn:
            self.objects[obj_name] = [None, None]
            self.objects[obj_name][0] = pv.PolyData(points, faces)
            self.objects[obj_name][1] = self.plotter.add_mesh(self.objects[obj_name][0], color=color)            
        else:
            self.objects[obj_name][0].points[:] = pv.PolyData(points, faces).points
            self.objects[obj_name][1].mapper.SetInputData(self.objects[obj_name][0])
        # mesh = pv.PolyData(points, faces)
        # self.plotter.add_mesh(mesh, color=color)

    def draw_bar_between_points(self, p1, p2, color="red", radius=30.0, force=None, to_be_drawn=True, obj_name=None):
        """Cylinder between two points

        Args:
            p1 (_type_): _description_
            p2 (_type_): _description_
            color (str, optional): _description_. Defaults to "red".
            radius (float, optional): _description_. Defaults to 30.0.
            force (_type_, optional): _description_. Defaults to None.
            to_be_drawn (bool, optional): _description_. Defaults to True.
            obj_name (_type_, optional): _description_. Defaults to None.
        """
        p1, p2 = np.array(p1), np.array(p2)
        height = np.linalg.norm(p2 - p1)
        center = (p1 + p2) / 2
        direction = p2 - p1
        cylinder = pv.Cylinder(center=center, direction=direction, radius=radius, height=height)
        col = color
        if force is not None:
            col = self.get_color(float(force))

        if to_be_drawn:
            self.objects[obj_name] = [None, None]
            self.objects[obj_name][0] = cylinder
            self.objects[obj_name][1] = self.plotter.add_mesh(self.objects[obj_name][0], color=col)
        else:
            self.objects[obj_name][0].points[:] = cylinder.points
            self.objects[obj_name][1].mapper.SetInputData(self.objects[obj_name][0])


    def draw_sphere(self, point, radius, color="yellow", to_be_drawn=True, obj_name=None):
        """Draws a sphere

        Args:
            point (_type_): _description_
            radius (_type_): _description_
            color (str, optional): _description_. Defaults to "yellow".
            to_be_drawn (bool, optional): _description_. Defaults to True.
            obj_name (_type_, optional): _description_. Defaults to None.
        """
        sphere = pv.Sphere(center=point, radius=radius)
        if to_be_drawn:
            self.objects[obj_name] = [None, None]
            self.objects[obj_name][0] = sphere
            self.objects[obj_name][1] = self.plotter.add_mesh(self.objects[obj_name][0], color=color, opacity=0.5)
        else:
            self.objects[obj_name][0].points[:] = sphere.points
            self.objects[obj_name][1].mapper.SetInputData(self.objects[obj_name][0])

    def draw_rect(self, p_1, p_2, color="green", to_be_drawn=True, obj_name=None):
        """Draws a 3D rectangle

        Args:
            p_1 (_type_): _description_
            p_2 (_type_): _description_
            color (str, optional): _description_. Defaults to "green".
            to_be_drawn (bool, optional): _description_. Defaults to True.
            obj_name (_type_, optional): _description_. Defaults to None.
        """
        p_1 = np.array(p_1)
        p_2 = np.array(p_2)

        x_min, y_min, z_min = np.minimum(p_1, p_2)
        x_max, y_max, z_max = np.maximum(p_1, p_2)
        dx, dy, dz = x_max - x_min, y_max - y_min, z_max - z_min

        cube = pv.Cube(center=(0, 0, 0), x_length=dx, y_length=dy, z_length=dz)

        center = (x_min + dx / 2, y_min + dy / 2, z_min + dz / 2)
        cube.translate(center, inplace=True)

        if to_be_drawn:
            self.objects[obj_name] = [None, None]
            self.objects[obj_name][0] = cube
            self.objects[obj_name][1] = self.plotter.add_mesh(self.objects[obj_name][0], color=color, opacity=0.5)
        else:
            self.objects[obj_name][0].points[:] = cube.points
            self.objects[obj_name][1].mapper.SetInputData(self.objects[obj_name][0])



class ColorbarWidget(QWidget):
    def __init__(self, parent=None):
        """Colorbar for the forces on the side of the 3D view

        Args:
            parent (_type_, optional): _description_. Defaults to None.
        """
        super().__init__(parent)
        self.vmin = None
        self.vmax = None
        self.norm = None
        self.cmap = cm.viridis  # colormap par défaut
        self.colorbar = None

        # Figure matplotlib
        bg_rgb = [249/255, 249/255, 249/255]
        self.figure = Figure(figsize=(1, 3), facecolor=bg_rgb)
        self.canvas = FigureCanvas(self.figure)
        # self.canvas.setAttribute(Qt.WA_TranslucentBackground)
        # self.setAttribute(Qt.WA_TranslucentBackground)

        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        self.setLayout(layout)

        # vide au départ
        self.clear()

    def clear(self):
        """Clears the colorbar
        """
        self.figure.clear()
        self.canvas.draw()
        self.vmin = None
        self.vmax = None
        self.norm = None
        self.colorbar = None

    def set_colorbar(self, vmin, vmax, cmap_name='jet'):
        """Sets colorbar for given values

        Args:
            vmin (_type_): Min value
            vmax (_type_): Max value
            cmap_name (str, optional): Name of the color. Defaults to 'jet'.
        """
        self.figure.clear()
        self.vmin = vmin
        self.vmax = vmax
        self.cmap = cm.get_cmap(cmap_name)
        self.norm = mcolors.Normalize(vmin=self.vmin, vmax=self.vmax)

        ax = self.figure.add_axes([0.05, 0.05, 0.3, 0.9])
        self.colorbar = self.figure.colorbar(
            cm.ScalarMappable(norm=self.norm, cmap=self.cmap),
            cax=ax
        )
        self.canvas.draw()

    def get_color(self, value):
        """Returns RGBA for value

        Args:
            value (_type_): Value for which we want the color

        Returns:
            _type_: color
        """

        return self.cmap(self.norm(value))


class Viewer(QWidget):
    def __init__(self, checkboxes, parent=None, is_animated=False):
        """Viewer (contains 3D plotting, colorbar and checkboxes)

        Args:
            checkboxes (_type_): dict of checkboxes
            parent (_type_, optional): _description_. Defaults to None.
            is_animated (bool, optional): _description_. Defaults to False.
        """
        super().__init__(parent)

        self.checkboxes_names = {
            "approximate_spheres": "Approximate spheres",
            "beams": "Beams",
            "masses": "Masses",
            "com": "Center of Mass",
            "roll_axis": "Roll axis",
            "symmetry": "Symmetry",
            "wheels": "Wheels",
            "perspective": "Perspective",
            "front": "Front",
            "back": "Back",
            "pitch_axis": "Pitch axis",
            "forces": "Forces",
            "old_new": "Old/New geometry",
            "ground": "Ground",
        }
        self.options = {}

        for key, value in self.checkboxes_names.items():
            self.options[key] = False


        self.layout = QHBoxLayout(self)
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        left_widget.setLayout(left_layout)

        self.widget = PyVistaWidget(self)
        left_layout.addWidget(self.widget)

        views_widget = QWidget()
        views_layout = QHBoxLayout()
        views_layout.addWidget(QPushButton("Side", clicked=lambda: self.widget.change_view("side")))
        views_layout.addWidget(QPushButton("Top", clicked=lambda: self.widget.change_view("top")))
        views_layout.addWidget(QPushButton("Front", clicked=lambda: self.widget.change_view("front")))
        views_widget.setLayout(views_layout)
        left_layout.addWidget(views_widget)

        self.frame = None
        self.time = None
        self.timer = None
        self.is_playing = None
        self.list_front_left = None
        self.list_front_right = None
        self.list_back_left = None
        self.list_back_right = None
        self.list_time = None

        if is_animated:
            self.frame = 0
            self.time = 0
            self.timer = QTimer()
            self.timer.timeout.connect(lambda: self.show_frame("next"))
            self.is_playing = False

            anim_widget = QWidget()
            anim_layout = QHBoxLayout()
            anim_layout.addWidget(QPushButton("|<", clicked=lambda: self.show_frame("first")))
            anim_layout.addWidget(QPushButton("<", clicked=lambda: self.show_frame("prev")))
            anim_layout.addWidget(QPushButton("|>", clicked=lambda: self.play_pause()))
            anim_layout.addWidget(QPushButton(">", clicked=lambda: self.show_frame("next")))
            anim_layout.addWidget(QPushButton(">|", clicked=lambda: self.show_frame("last")))
            anim_widget.setLayout(anim_layout)
            left_layout.addWidget(anim_widget)
            self.label_time = QLabel("Time: 0")
            left_layout.addWidget(self.label_time)




        grid_widget = QWidget()
        grid_layout = QGridLayout()

        cpt_line = 0
        cpt_col = 0
        self.checkboxes = {}
        for key, value in checkboxes.items():
            self.checkboxes[key] = QCheckBox(self.checkboxes_names[key], checked=value)
            self.checkboxes[key].clicked.connect(lambda:self.options_changed())
            grid_layout.addWidget(self.checkboxes[key], cpt_line, cpt_col)
            cpt_col += 1
            if cpt_col == 3:
                cpt_line += 1
                cpt_col = 0

        grid_widget.setLayout(grid_layout)
        left_layout.addWidget(grid_widget)
        self.layout.addWidget(left_widget)
        self.color_bar = ColorbarWidget()
        self.layout.addWidget(self.color_bar)
        self.setLayout(self.layout)

    def add_list_points(self, list_times, list_points_front_left=None, list_points_front_right=None, list_points_back_left=None, list_points_back_right=None):
        """Adds lists of points for animation

        Args:
            list_times (_type_): _description_
            list_points_front_left (_type_, optional): _description_. Defaults to None.
            list_points_front_right (_type_, optional): _description_. Defaults to None.
            list_points_back_left (_type_, optional): _description_. Defaults to None.
            list_points_back_right (_type_, optional): _description_. Defaults to None.
        """
        self.list_time = list_times
        self.list_front_left = list_points_front_left
        self.list_front_right = list_points_front_right
        self.list_back_left = list_points_back_left
        self.list_back_right = list_points_back_right

    def update_points(self, points_front=None, points_back=None, radius_front=None, radius_back=None, masses=None, forces=None, new_front=None, new_back=None):
        """Updates the points

        Args:
            points_front (_type_, optional): _description_. Defaults to None.
            points_back (_type_, optional): _description_. Defaults to None.
            radius_front (_type_, optional): _description_. Defaults to None.
            radius_back (_type_, optional): _description_. Defaults to None.
            masses (_type_, optional): _description_. Defaults to None.
            forces (_type_, optional): _description_. Defaults to None.
            new_front (_type_, optional): _description_. Defaults to None.
            new_back (_type_, optional): _description_. Defaults to None.
        """
        self.widget.update_points(points_front=points_front, points_back=points_back, radius_front=radius_front, radius_back=radius_back, masses=masses, forces=forces, new_front=new_front, new_back=new_back)

    def show_frame(self, direction):
        """For animation next, previous frame etc

        Args:
            direction (_type_): _description_
        """
        if self.list_front_left is None or self.list_back_left is None or self.list_front_right is None or self.list_back_right is None or self.list_time is None:
            return
        n_frames = len(self.list_time)

        if direction == "first":
            self.frame = 0
        elif direction == "prev":
            self.frame = (self.frame - 1) % n_frames
        elif direction == "next":
            self.frame = (self.frame + 1) % n_frames
        elif direction == "last":
            self.frame = n_frames - 1

        self.time = self.list_time[self.frame]  

        self.label_time.setText(f"Time: {self.list_time[self.frame]}")
        self.widget.update_points(
            points_front_left=self.list_front_left[self.frame],
            points_front_right=self.list_front_right[self.frame],
            points_back_left=self.list_back_left[self.frame],
            points_back_right=self.list_back_right[self.frame],
        )

    def play_pause(self):
        """For animation (not tested)
        """
        if self.is_playing:
            self.timer.stop()
            self.is_playing = False
        else:
            self.timer.start(100)
            self.is_playing = True

    def options_changed(self, non_checkbox_options=None):

        for key, value in self.checkboxes.items():
            self.options[key] = value.isChecked()

        if non_checkbox_options is not None:
            for key, value in non_checkbox_options.items():
                self.options[key] = value

        if self.options["forces"] == True:
            f_min = min(self.widget.forces.values())
            f_max = max(self.widget.forces.values())
            self.color_bar.set_colorbar(f_min, f_max)
            self.widget.update_graphics(self.options, get_color=self.color_bar.get_color)
        else:
            self.widget.update_graphics(self.options)