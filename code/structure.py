import sympy as sp
import numpy as np
from scipy.optimize import least_squares

TOLERANCE = 1e-6
class Node:
    def __init__(self, original_coords: list):
        """Constructor

        Args:
            original_coords (list): Coordinates of the node
        """
        self.original_coords = original_coords
        self.new_coords = [None, None, None]
        self.external_force = [None, None, None]
        self.is_linked_to_frame = False

    def set_displacement(self, new_coords: list):
        """Sets the new coordinates of the node

        Args:
            new_coords (list): New coordinates of the node
        """
        self.new_coords = new_coords

    def add_external_force(self, force: list):
        """Adds an external force to the node

        Args:
            force (list): External force
        """
        self.external_force = force

    def set_linked_to_frame(self, value: bool):
        """Sets whether the node is linked to the frame or not

        Args:
            value (bool): Whether the node is linked to the frame or not
        """
        self.is_linked_to_frame = value



class Structure:
    def __init__(self):
        """Constructor
        """
        self.bars_connections = []
        self.nodes = {} # Clé : nom du node, valeur : Node

    def add_node(self, node_name: str, original_coords: list):
        """Adds a node to the structure

        Args:
            node_name (str): Name of the node
            original_coords (list): Coordinates of the node
        """
        self.nodes[node_name] = Node(original_coords)

    def add_bar_connection(self, name_1: str, name_2: str):
        """Adds a bar connection to the structure

        Args:
            name_1 (str): Name of the first node
            name_2 (str): Name of the second node
        """
        l = np.linalg.norm(np.array(self.nodes[name_1].original_coords) - np.array(self.nodes[name_2].original_coords))
        self.bars_connections.append((name_1, name_2, l))

    def add_displacement(self, node_name: str, new_coords: list):
        """Adds a displacement to a node

        Args:
            node_name (str): Name of the node
            new_coords (list): New coordinates of the node
        """
        self.nodes[node_name].set_displacement(new_coords)

    def add_external_force(self, node_name: str, force: list):
        """Adds an external force to a node 

        Args:
            node_name (str): Name of the node
            force (list): External force
        """
        self.nodes[node_name].add_external_force(force)

    def add_link_to_frame(self, node_name: str):
        """Links a node to the frame

        Args:
            node_name (str): Name of the node
        """
        self.nodes[node_name].set_linked_to_frame(True)
    
    def clear(self):
        """Clears the structure
        """
        self.bars_connections = []
        self.nodes = {}


    def solve_geometry(self):
        """Resolves the geometry of the structure with specified displacements (quadratic system)
        """
        unknown_index = {} 
        x0 = [] # guess initial
        for node_name, node in self.nodes.items():
            for i in range(3):
                if node.new_coords[i] is None:
                    unknown_index[(node_name, i)] = len(x0)
                    x0.append(node.original_coords[i])  # guess = original
        x0 = np.array(x0, dtype=float)

        def build_coords(x):
            coords = {}
            for name, node in self.nodes.items():
                c = [0.0, 0.0, 0.0]
                for i in range(3):
                    if node.new_coords[i] is not None:
                        c[i] = node.new_coords[i]
                    else:
                        c[i] = x[unknown_index[(name, i)]]
                coords[name] = np.array(c)
            return coords

        def residuals(x):
            coords = build_coords(x)
            res = []
            for n1, n2, L in self.bars_connections:
                p1 = coords[n1]
                p2 = coords[n2]
                res.append(np.linalg.norm(p1 - p2) - L)
            return np.array(res)

        sol = least_squares(residuals, x0, xtol=TOLERANCE, ftol=TOLERANCE)

        x = sol.x
        for (name, i), idx in unknown_index.items():
            self.nodes[name].new_coords[i] = float(x[idx])


    def solve_forces(self):
        """Resolves the forces of the structure (all the forces are along the directions of the bars)
        """
        # Linear system
        n_fixed_nodes = 0
        for node_name in self.nodes.keys():
            if self.nodes[node_name].is_linked_to_frame:
                n_fixed_nodes += 1

        a_matrix = np.zeros((3*len(self.nodes), len(self.bars_connections)+3*n_fixed_nodes), dtype=np.float32)
        b_matrix = np.zeros(3*len(self.nodes), dtype=np.float32)

        cpt_fixed_nodes = 0

        for cpt_node, node_name in enumerate(self.nodes.keys()):#Iterate over nodes
            for cpt_conn, conn in enumerate(self.bars_connections):#Iterate over bars
                node_1, node_2, l = conn
                v_force = np.array(self.nodes[node_2].original_coords) - np.array(self.nodes[node_1].original_coords)
                v_force = v_force / np.linalg.norm(v_force)
                if node_1 == node_name:
                    v_force = -v_force
                elif node_2 == node_name:
                    pass
                else:
                    continue
                a_matrix[3*cpt_node, cpt_conn] = v_force[0]
                a_matrix[3*cpt_node+1, cpt_conn] = v_force[1]
                a_matrix[3*cpt_node+2, cpt_conn] = v_force[2]

            if self.nodes[node_name].is_linked_to_frame:
                a_matrix[3*cpt_node, len(self.bars_connections) + 3*cpt_fixed_nodes] = 1
                a_matrix[3*cpt_node+1, len(self.bars_connections) + 3*cpt_fixed_nodes + 1] = 1
                a_matrix[3*cpt_node+2, len(self.bars_connections) + 3*cpt_fixed_nodes + 2] = 1
                cpt_fixed_nodes += 1

            if self.nodes[node_name].external_force[0] != None:
                b_matrix[3*cpt_node] = self.nodes[node_name].external_force[0]
            if self.nodes[node_name].external_force[1] != None:
                b_matrix[3*cpt_node+1] = self.nodes[node_name].external_force[1]
            if self.nodes[node_name].external_force[2] != None:
                b_matrix[3*cpt_node+2] = self.nodes[node_name].external_force[2]

        sol, residuals, rank, s = np.linalg.lstsq(a_matrix, b_matrix, rcond=None)

        ret = {}

        cpt_fixed_nodes = 0

        for cpt_conn, conn in enumerate(self.bars_connections):
            node_1, node_2, l = conn
            ret[f"F_{node_1}_{node_2}"] = float(sol[cpt_conn])
        
        for node_name in self.nodes.keys():
            if self.nodes[node_name].is_linked_to_frame:
                ret[f"Fframe_{node_name}_x"] = float(sol[len(self.bars_connections) + 3*cpt_fixed_nodes])
                ret[f"Fframe_{node_name}_y"] = float(sol[len(self.bars_connections) + 3*cpt_fixed_nodes + 1])
                ret[f"Fframe_{node_name}_z"] = float(sol[len(self.bars_connections) + 3*cpt_fixed_nodes + 2])
                cpt_fixed_nodes += 1

        return ret

        
            
        

# stru = Structure()
# stru.add_node("0", [0, 0, 0])
# stru.add_node("1", [300, 0, 0])
# stru.add_node("2", [0, 300, 0])
# stru.add_node("3", [0, 0, 300])

# stru.add_link_to_frame("0")
# stru.add_link_to_frame("1")
# stru.add_link_to_frame("2")

# stru.add_bar_connection("0", "3")
# stru.add_bar_connection("1", "3")
# stru.add_bar_connection("2", "3")

# stru.add_external_force("3", [0, 0, -1000])

# sol = stru.solve_forces()
# print(sol)


# stru.add_node("0", [300, 0, 0])
# stru.add_node("1", [0, 0, 0])
# stru.add_node("2", [300, 300, 0])
# stru.add_node("3", [0, 300, 0])
# stru.add_node("4", [150, 0, 300])
# stru.add_node("5", [150, 300, 300])

# stru.add_displacement("0", [300, 0, 0])
# stru.add_displacement("1", [0, 0, 0])
# stru.add_displacement("2", [300, 300, 0])
# stru.add_displacement("3", [0, 300, 0])
# stru.add_displacement("4", [None, 10, None])


# stru.add_bar_connection("0", "4")
# stru.add_bar_connection("1", "4")
# stru.add_bar_connection("2", "5")
# stru.add_bar_connection("3", "5")
# stru.add_bar_connection("4", "5")


# stru.solve_geometry()


        

        