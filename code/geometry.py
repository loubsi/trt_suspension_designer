import numpy as np
from structure import *
from data import *

INF = 1e10
NUGGET = 1e-4

def geometry_analysis(list_options: list, points_front: list, points_back: list, masses: list, conns_list: list) -> dict:
    """Geometrical analysis of the car.

    Args:
        list_options (list): Options to analyse
        points_front (list): List of the points at the front
        points_back (list): List of the points at the back
        masses (list): List of the masses (pos and mass)
        conns_list (list): List of the connections

    Returns:
        dict: key = the option to analyse, value = the result
    """
    dict_ret = {}

    for option in list_options:
        if option == "com":
            com, m_inert, m_tot = get_com_inertia_m_tot(masses)
            dict_ret["com"] = com
            dict_ret["m_inert_c1"] = m_inert[:, 0]
            dict_ret["m_inert_c2"] = m_inert[:, 1]
            dict_ret["m_inert_c3"] = m_inert[:, 2]
            dict_ret["m_tot"] = m_tot
        if option == "h_com":
            com, m_inert, m_tot = get_com_inertia_m_tot(masses)
            dict_ret["h_com"] = com[2]
        if option == "mass_f":
            dict_ret["mass_f"] = get_mass_f(points_front, points_back, masses)
        if option == "camber_f":
            dict_ret["camber_f"] = get_camber(points_front)
        if option == "camber_b":
            dict_ret["camber_b"] = get_camber(points_back)
        if option == "comp_ratio_f":
            dict_ret["comp_ratio_f"] = get_comp_ratio(points_front, conns_list[0])
        if option == "comp_ratio_b":
            dict_ret["comp_ratio_b"] = get_comp_ratio(points_back, conns_list[1])
        if option == "track_width_f":
            dict_ret["track_width_f"] = get_track_width(points_front)
        if option == "track_width_b":
            dict_ret["track_width_b"] = get_track_width(points_back)
        if option == "wheelbase":
            dict_ret["wheelbase"] = get_wheelbase(points_front, points_back)
        if option == "scrub_radius":
            dict_ret["scrub_radius"] = get_scrub_radius(points_front)
        if option == "kpi":
            dict_ret["kpi"] = get_kpi(points_front)
        if option == "caster_f":
            dict_ret["caster_f"] = get_caster(points_front)
        if option == "caster_b":
            dict_ret["caster_b"] = get_caster(points_back)
        if option == "roll_h_f":
            dict_ret["roll_h_f"] = get_roll_h(points_front)
        if option == "roll_h_b":
            dict_ret["roll_h_b"] = get_roll_h(points_back)
        if option == "pitch_h":
            dict_ret["pitch_h"] = get_pitch_h(points_front, points_back)
        if option == "pitch_f":
            dict_ret["pitch_f"] = get_pitch_f(points_front, points_back)
        if option == "d_theta_10":
            dict_ret["d_theta_10"] = get_d_theta(points_front, conns_list[0], 10)
        if option == "d_theta_45":
            dict_ret["d_theta_45"] = get_d_theta(points_front, conns_list[0], 45)
        if option == "anti_dive":
            dict_ret["anti_dive"] = get_anti_percentage(points_front, masses)
        if option == "anti_squat":
            dict_ret["anti_squat"] = get_anti_percentage(points_back, masses)
        if option == "toe_f":
            dict_ret["toe_f"] = get_toe(points_front)
        if option == "toe_b":
            dict_ret["toe_b"] = get_toe(points_back)
        if option == "caster_gain_50":
            dict_ret["caster_gain_50"] = get_caster_gain(points_front, conns_list[0], 50)
        if option == "toe_gain_50":
            dict_ret["toe_gain_50"] = get_toe_gain(points_front, conns_list[0], 50)
        if option == "camber_gain_50":
            dict_ret["camber_gain_50"] = get_camber_gain(points_front, conns_list[0], 50)

    return dict_ret


def get_com_inertia_m_tot(masses: list):
    """Coordinates of the COM and inertia matrix

    Args:
        masses (list): list of 7 values lists rectangle between x_1, y_1, z_1 and x_2, y_2, z_2, the last value is the mass in that 3D rectangle.

    Returns:
        _type_: com, mat_inertia and total mass (np array, np array and float)
    """
    
    masses_np = np.array(masses)
    coms = np.array([0.5* (masses_np[i, 0:3] + masses_np[i, 3:6]) for i in range(masses_np.shape[0])]) # COM of each component
    m_total = np.sum(masses_np[:, 6])
    com = (1/m_total) * np.dot(coms.T, masses_np[:, 6])

    I_tot = np.zeros((3, 3))

    # Inertia of each block
    for i in range(masses_np.shape[0]):
        m = masses_np[i, 6]
        x1, y1, z1, x2, y2, z2 = masses_np[i, 0:6]
        
        a, b, c = abs(x2 - x1), abs(y2 - y1), abs(z2 - z1)
        cx, cy, cz = coms[i]
        dx, dy, dz = cx - com[0], cy - com[1], cz - com[2]

        # Inertia of the cube
        I_c = np.diag([
            (1/12) * m * (b**2 + c**2),
            (1/12) * m * (a**2 + c**2),
            (1/12) * m * (a**2 + b**2)
        ])

        # Huygens
        d2 = np.array([
            [dy**2 + dz**2, -dx*dy, -dx*dz],
            [-dx*dy, dx**2 + dz**2, -dy*dz],
            [-dx*dz, -dy*dz, dx**2 + dy**2]
        ]) * m

        # Total inertia
        I_tot += I_c + d2

    return com, I_tot, m_total



def get_comp_ratio(points: list, conns: list) -> float:
    """Compression / motion ratio, the motion of the spring for a vertical wheel movement of 50 mm

    Args:
        points (list): Points of the suspension quarter
        conns (list): Connections

    Returns:
        float: Compression / motion ratio
    """
    s = Structure()
    for i in range(len(points) -1):
        s.add_node(str(i), points[i])
    
    for conn in conns:
        s.add_bar_connection(str(conn[0]), str(conn[1]))
    
    DEPLCT = 50

    # Fixed nodes
    s.add_displacement("0", points[0])
    s.add_displacement("1", points[1])
    s.add_displacement("2", points[2])
    s.add_displacement("3", points[3])
    s.add_displacement("9", points[9])

    if len(points) == len(excel_row_cols["points"][0])//2:
        s.add_displacement("12", points[12])
        s.add_displacement("13", points[13])
        # s.add_displacement("14", points[14])
    # else:
    #     s.add_displacement("11", points[11])
    
    s.add_displacement("7", [
        None,
        None,
        points[7][2]+DEPLCT,
    ])
    try:
        s.solve_geometry()

        new_l_spring = 0
        old_l_spring = 0

        if len(points) == len(excel_row_cols["points"][0])//2:
            p_1 = np.array(s.nodes["14"].new_coords)
            p_2 = np.array(points[15])
            new_l_spring = float(np.linalg.norm(p_1 - p_2))
            p_3 = np.array(s.nodes["14"].original_coords)
            old_l_spring = float(np.linalg.norm(p_3 - p_2))
            # print(new_l_spring, old_l_spring)
        else:
            p_1 = np.array(s.nodes["10"].new_coords)
            p_2 = np.array(points[11])
            new_l_spring = float(np.linalg.norm(p_1 - p_2))
            p_3 = np.array(s.nodes["10"].original_coords)
            old_l_spring = float(np.linalg.norm(p_3 - p_2))

        dl_spring = abs(new_l_spring - old_l_spring)
        if new_l_spring > old_l_spring:# Spring has to be in compression
            return INF
        return dl_spring/DEPLCT
    except ValueError:# Didn't find solution within tolerances
        return INF


def get_mass_f(points_front: list, points_back: list, masses: list) -> float:
    """Percentage of mass on the front

    Args:
        points_front (list): Points of the front quarter
        points_back (list): Points of the back quarter
        masses (list): Masses (list of 7 emts lists)

    Returns:
        float: Percentage
    """
    
    com, _m_inert, _m = get_com_inertia_m_tot(masses)
    points_front = np.array(points_front)
    points_back = np.array(points_back)

    # On se place sur la plan xz
    wheel_f = points_front[6]
    wheel_b = points_back[6]
    wheel_f[1] = 0
    wheel_b[1] = 0
    com[1] = 0

    l_com_f = np.linalg.norm(wheel_f - com)
    l_f_b = np.linalg.norm(wheel_f - wheel_b)
    return 100 * l_com_f / l_f_b


def get_camber(points: list) -> float:
    """Camber on a suspension quarter

    Args:
        points (list): Points of the suspension quarter

    Returns:
        float: Camber
    """

    pts_np = np.array(points)
    v_45 = pts_np[5] - pts_np[4]
    v_z = np.array([0, 0, 1])
    angle = np.arccos(np.dot(v_45, v_z) / (np.linalg.norm(v_45)))# On trouve l'angle (entre 0 et pi)

    if pts_np[4, 2] > pts_np[5, 2]:#Positif (ATTENTION A L'ORIENTATION Y NEGATIF)
        return np.degrees(angle)
    else:
        return -np.degrees(angle)


def get_track_width(points: list) -> float:
    """Track width (front or back depending on the points inputted)

    Args:
        points (list): Points of the suspension quarter (left)

    Returns:
        float: Track width
    """
    pts_np = np.array(points)
    l = np.abs(pts_np[7, 1])
    return 2*l

def get_wheelbase(points_front: list, points_back: list) -> float:
    """Returns the wheelbase

    Args:
        points_front (list): Points at the front
        points_back (list): Points at the back

    Returns:
        float: Wheelbase
    """
    points_front = np.array(points_front)
    points_back = np.array(points_back)

    # On se place sur la plan xz
    wheel_f = points_front[6]
    wheel_b = points_back[6]
    wheel_f[1] = 0
    wheel_b[1] = 0

    return np.linalg.norm(wheel_f - wheel_b)

def get_scrub_radius(points_front: list) -> float:
    """Returns the scrub radius

    Args:
        points_front (list): Points at the front

    Returns:
        float: Scrub radius
    """

    points_fr = np.array(points_front)
    # Projette sur y z

    p_4 = np.array([points_fr[4][1], points_fr[4][2]])
    p_5 = np.array([points_fr[5][1], points_fr[5][2]])
    p_6 = np.array([points_fr[6][1], points_fr[6][2]])
    p_7 = np.array([points_fr[7][1], points_fr[7][2]])
    
    p_inter = inter_2d(p_4, p_5, p_6, p_7)
    l_inter_7 = np.linalg.norm(p_inter - p_7)
    # p_inter = np.array([p_inter[0], 0, p_inter[1]])

    v_45 = p_5 - p_4
    v_45 = v_45 / np.linalg.norm(v_45)
    v_76 = p_6 - p_7
    v_76 = v_76 / np.linalg.norm(v_76)
    alpha = np.arccos(np.dot(v_45, v_76))
    scrub = l_inter_7 * np.tan(alpha)

    if p_inter[1] > p_7[1]: # Le point d'intersection est au dessus de la surface de contact
        scrub = -scrub

    return scrub
    


def inter_2d(p_1, p_2, p_3, p_4):
    """Intersection in 2D of two lines passing respectively by P1, P2 and P3, P4

    Args:
        p_1 (_type_): P1 (numpy array of two values)
        p_2 (_type_): P2
        p_3 (_type_): P3
        p_4 (_type_): P4

    Returns:
        _type_: Intersection
    """
    # Intersection des droites portées par p_1, p_2 et p_3, p_4
    # Equation de droite c = ax + by
    a_1 = p_2[1] - p_1[1]
    b_1 = p_1[0] - p_2[0]
    c_1 = a_1 * p_1[0] + b_1 * p_1[1]

    a_2 = p_4[1] - p_3[1]
    b_2 = p_3[0] - p_4[0]
    c_2 = a_2 * p_3[0] + b_2 * p_3[1]

    v_sol = [0, 0]
    try:
        v_sol = np.linalg.inv([[a_1, b_1], [a_2, b_2]]) @ np.array([c_1, c_2])
    except:
        v_sol = np.linalg.inv([[a_1+NUGGET, b_1+NUGGET], [a_2+NUGGET, b_2+NUGGET]]) @ np.array([c_1, c_2]) # Doesn't work if the points are parallel
    return v_sol

def get_kpi(points_front: list) -> float:
    """Returns the KPI (king pin inclination)

    Args:
        points_front (list): Points at the front

    Returns:
        float: KPI
    """
    points_f = np.array(points_front)
    # Projette sur yz
    p_4 = np.array([points_f[4][1], points_f[4][2]])
    p_5 = np.array([points_f[5][1], points_f[5][2]])
    v_45 = p_5 - p_4
    v_45 = v_45 / np.linalg.norm(v_45)
    alpha = np.arccos(np.dot(v_45, np.array([0, 1])))
    return np.degrees(alpha)

def get_caster(points: list) -> float:
    """Returns the caster

    Args:
        points (list): Points of the quarter

    Returns:
        float: caster
    """
    points_f = np.array(points)
    # Projette sur xz
    p_4 = np.array([points_f[4][0], points_f[4][2]])
    p_5 = np.array([points_f[5][0], points_f[5][2]])
    v_45 = p_5 - p_4
    v_45 = v_45 / np.linalg.norm(v_45)
    alpha = np.arccos(np.dot(v_45, np.array([0, 1])))
    return np.degrees(alpha)

def get_roll_h(points):
    """Returns the roll height

    Args:
        points (list): Points of the quarter

    Returns:
        float: roll height

    """
    
    pts = np.array(points)
    # projette sur yz
    p_0 = np.array([pts[0][1], pts[0][2]])
    p_2 = np.array([pts[2][1], pts[2][2]])
    p_4 = np.array([pts[4][1], pts[4][2]])
    p_5 = np.array([pts[5][1], pts[5][2]])
    p_7 = np.array([pts[7][1], pts[7][2]])
    p_7_sym = np.array([pts[7][0], -pts[7][0]])

    instant_center = inter_2d(p_0, p_4, p_2, p_5)
    instant_center_sym = np.copy(instant_center)
    instant_center_sym[0] = - instant_center_sym[0]#Symmetrie plan xz

    roll_center = inter_2d(p_7, instant_center, p_7_sym, instant_center_sym)
    return roll_center[1]

    
    

def get_pitch_h(points_f: list, points_b: list) -> float:
    """Pitch height

    Args:
        points_f (list): Points of the front quarter
        points_b (list): Points of the back quarter

    Returns:
        float: Pitch height
    """
    pitch_center = get_pitch_center(points_f, points_b)
    return pitch_center[2]

def get_pitch_f(points_f: list, points_b: list) -> float:
    """Pitch front percentage (how far the pitch center is from the front wheel)

    Args:
        points_f (list): Points of the front quarter
        points_b (list): Points of the back quarter

    Returns:
        float: Pitch front percentage
    """

    pitch_center = get_pitch_center(points_f, points_b)
    x_f = points_f[6][0]
    x_b = points_b[6][0]

    return 100 * np.abs(pitch_center[0] - x_f) / np.abs(x_f - x_b)

def get_pitch_center(points_f: list, points_b: list):
    """Pitch center

    Args:
        points_f (list): Points front
        points_b (list): Points back

    Returns:
        _type_: Pitch center (np array)
    """
    pts_front = np.array(points_f)
    pts_back = np.array(points_b)
    # projette sur xz
    p_0_f = np.array([pts_front[0][0], pts_front[0][2]])
    p_1_f = np.array([pts_front[1][0], pts_front[1][2]])
    p_2_f = np.array([pts_front[2][0], pts_front[2][2]])
    p_3_f = np.array([pts_front[3][0], pts_front[3][2]])
    p_7_f = np.array([pts_front[7][0], pts_front[7][2]])
    p_0_b = np.array([pts_back[0][0], pts_back[0][2]])
    p_1_b = np.array([pts_back[1][0], pts_back[1][2]])
    p_2_b = np.array([pts_back[2][0], pts_back[2][2]])
    p_3_b = np.array([pts_back[3][0], pts_back[3][2]])
    p_7_b = np.array([pts_back[7][0], pts_back[7][2]])

    p_inter_front = inter_2d(p_0_f, p_1_f, p_2_f, p_3_f)
    p_inter_back = inter_2d(p_0_b, p_1_b, p_2_b, p_3_b)

    p_center = inter_2d(p_inter_front, p_7_f, p_inter_back, p_7_b)
    return np.array([p_center[0], 0, p_center[1]])

def get_d_theta(points: list, conns: list, theta: float) -> float:
    """When turning the front left wheel of an angle theta (positive is inwards), both wheel are going to have a different angle.

    Args:
        points (list): Points of the car
        conns (list): Connections
        theta (float): Inwards angle

    Returns:
        float: Difference of theta_int - theta_out (degrees)
    """
    # Finding the 9th point y coordinate
    pts = np.array(points)
    p_4 = np.array([pts[4][0], pts[4][1]])
    p_8 = np.array([pts[8][0], pts[8][1]])
    p_9 = np.array([pts[9][0], pts[9][1]])
    l_48 = np.linalg.norm(p_4 - p_8)
    l_89 = np.linalg.norm(p_9 - p_8)
    y_9_1 = p_4[1] + l_48 * np.cos(np.pi / 2 - np.radians(theta)) + np.sqrt(l_89**2 - (p_4[0] - l_48 * np.sin(np.pi/2 - np.radians(theta)) - p_9[0])**2)
    y_9_2 = p_4[1] + l_48 * np.cos(np.pi/2 - np.radians(theta)) - np.sqrt(l_89**2 - (p_4[0] - l_48 * np.sin(np.pi/2 -np.radians(theta)) - p_9[0])**2)
    real_y_9 = y_9_1
    # y must be closest to previous
    if np.abs(p_9[1] - y_9_1) > np.abs(p_9[1] - y_9_2):
        real_y_9 = y_9_2
    disp_abs_y = np.abs(p_9[1] - real_y_9)
    print(disp_abs_y)
    # Move the car
    s = Structure()
    for i in range(len(points) -1):
        s.add_node(str(i), np.array([points[i][0], -points[i][1], points[i][2]])) # Symmetrie
    
    for conn in conns:
        s.add_bar_connection(str(conn[0]), str(conn[1]))
    

    # Fixed nodes
    s.add_displacement("0", points[0])
    s.add_displacement("1", points[1])
    s.add_displacement("2", points[2])
    s.add_displacement("3", points[3])
    s.add_displacement("9", np.array([points[9][0], points[9][1] - disp_abs_y, points[9][2]]))

    if len(points) == len(excel_row_cols["points"][0])//2:
        s.add_displacement("12", points[12])
        s.add_displacement("13", points[13])
        s.add_displacement("14", points[14]) # We block the suspension
    else: 
        s.add_displacement("11", points[11])
    
    try:
        s.solve_geometry()

        p_8_right = np.array(s.nodes["8"].new_coords)
        p_4_right = np.array(s.nodes["4"].new_coords)

        v_unit = p_8_right - p_4_right
        v_unit = v_unit/np.linalg.norm(v_unit)
        angle = np.arccos(np.dot(v_unit, np.array([-1, 0, 0])))
        print(angle)
        
        return np.degrees(np.pi/2 -np.radians(theta) - angle)
    except ValueError:# Didn't find solution within tolerances
        return INF

def get_anti_percentage(points: list, masses: list) -> float:
    """Returns the anti percentage

    Args:
        points (list): Points of the car
        masses (list): Masses of the car

    Returns:
        float: Anti percentage
    """

    pts = np.array(points)
    com, _inertia, _m = get_com_inertia_m_tot(masses)
    # projette sur xz
    p_0 = np.array([pts[0][0], pts[0][2]])
    p_1 = np.array([pts[1][0], pts[1][2]])
    p_2 = np.array([pts[2][0], pts[2][2]])
    p_3 = np.array([pts[3][0], pts[3][2]])
    p_7 = np.array([pts[7][0], pts[7][2]])
    com = np.array([com[0], com[2]])

    instant_center = inter_2d(p_0, p_1, p_2, p_3)

    com_ground = np.copy(com)
    com_ground[1] = 0

    p_inter = inter_2d(p_7, instant_center, com_ground, com)
    l_anti = np.linalg.norm(p_inter - com_ground)
    l_com = np.linalg.norm(com_ground - com)

    return (l_anti / l_com) * 100

def get_toe(points: list) -> float:
    """Toe angle (positive when wheels are inwards)

    Args:
        points (list): Front or back quarter

    Returns:
        float: Toe angle (degrees)
    """
    # Toe is positive when wheels are inwards
    pts = np.array(points)
    p_4 = pts[4]
    p_5 = pts[5]
    p_6 = pts[6]
    p_7 = pts[7]
    p_8 = pts[8]

    v_normal = np.cross(p_5 - p_4, p_5 - p_8)
    v_normal_proj = np.array([v_normal[0], v_normal[1]]) # Projection on xy
    v_normal_proj = v_normal_proj / np.linalg.norm(v_normal_proj)

    minus_y = np.array([0, -1])

    alpha = np.arccos(np.dot(v_normal_proj, minus_y))

    if v_normal_proj[0] > 0:
        alpha = - alpha

    return np.degrees(alpha)


def get_caster_gain(points: list, conns: list, disp: float) -> float:
    """Computes the caster gain when the front suspension is moved upwards

    Args:
        points (list): Points of the suspension
        conns (list): Connexions
        disp (float): displacement

    Returns:
        float:Caster gain
    """
    caster_normal = get_caster(points)

    s = Structure()
    for i in range(len(points) -1):
        s.add_node(str(i), points[i])
    
    for conn in conns:
        s.add_bar_connection(str(conn[0]), str(conn[1]))
    
    # Fixed nodes
    s.add_displacement("0", points[0])
    s.add_displacement("1", points[1])
    s.add_displacement("2", points[2])
    s.add_displacement("3", points[3])
    s.add_displacement("9", points[9])

    if len(points) == len(excel_row_cols["points"][0])//2:
        s.add_displacement("12", points[12])
        s.add_displacement("13", points[13])
        # s.add_displacement("14", points[14])
    # else:
    #     s.add_displacement("11", points[11])
    
    s.add_displacement("7", [
        None,
        None,
        points[7][2]+disp,
    ])
    try:
        s.solve_geometry()

        new_pts = []

        for i in range(10):
            new_pts.append(np.array(s.nodes[str(i)].new_coords))
        
        

        caster_new = get_caster(new_pts)

        return caster_new - caster_normal
    except ValueError:# Didn't find solution within tolerances
        return INF

def get_toe_gain(points: list, conns: list, disp: float) -> float:
    """Computes the toe gain when the front suspension is moved upwards

    Args:
        points (list): Points of the suspension
        conns (list): Connexions
        disp (float): displacement

    Returns:
        float:Toe gain
    """
    toe_normal = get_toe(points)

    s = Structure()
    for i in range(len(points) -1):
        s.add_node(str(i), points[i])
    
    for conn in conns:
        s.add_bar_connection(str(conn[0]), str(conn[1]))
    
    # Fixed nodes
    s.add_displacement("0", points[0])
    s.add_displacement("1", points[1])
    s.add_displacement("2", points[2])
    s.add_displacement("3", points[3])
    s.add_displacement("9", points[9])

    if len(points) == len(excel_row_cols["points"][0])//2:
        s.add_displacement("12", points[12])
        s.add_displacement("13", points[13])
        # s.add_displacement("14", points[14])
    # else:
    #     s.add_displacement("11", points[11])
    
    s.add_displacement("7", [
        None,
        None,
        points[7][2]+disp,
    ])
    try:
        s.solve_geometry()

        new_pts = []

        for i in range(10):
            new_pts.append(np.array(s.nodes[str(i)].new_coords))
        
        

        toe_new = get_toe(new_pts)

        return toe_new - toe_normal
    except ValueError:# Didn't find solution within tolerances
        return INF

def get_camber_gain(points: list, conns: list, disp: float) -> float:
    """Computes the camber gain when the front suspension is moved upwards

    Args:
        points (list): Points of the suspension
        conns (list): Connexions
        disp (float): displacement

    Returns:
        float:Camber gain
    """
    camber_normal = get_camber(points)

    s = Structure()
    for i in range(len(points) -1):
        s.add_node(str(i), points[i])
    
    for conn in conns:
        s.add_bar_connection(str(conn[0]), str(conn[1]))
    
    # Fixed nodes
    s.add_displacement("0", points[0])
    s.add_displacement("1", points[1])
    s.add_displacement("2", points[2])
    s.add_displacement("3", points[3])
    s.add_displacement("9", points[9])

    if len(points) == len(excel_row_cols["points"][0])//2:
        s.add_displacement("12", points[12])
        s.add_displacement("13", points[13])
        # s.add_displacement("14", points[14])
    # else:
    #     s.add_displacement("11", points[11])
    
    s.add_displacement("7", [
        None,
        None,
        points[7][2]+disp,
    ])
    try:
        s.solve_geometry()

        new_pts = []

        for i in range(10):
            new_pts.append(np.array(s.nodes[str(i)].new_coords))
        
        

        camber_new = get_camber(new_pts)

        return camber_new - camber_normal
    except ValueError:# Didn't find solution within tolerances
        return INF


def get_point_inter(points: list):
    """Intermediary point on Upright

    Args:
        points (list): Points of front or back quarter

    Returns:
        _type_: np array
    """
    pts = np.array(points)
    p_4 = pts[4]
    p_5 = pts[5]
    p_6 = pts[6]
    p_7 = pts[7]
    p_8 = pts[8]

    normal = np.cross(p_4 - p_5, p_5 - p_8)
    normal = normal / np.linalg.norm(normal)

    v_droite = np.cross(p_6 - p_7, np.array([1, 0, 0]))

    # Intersection plan droite
    a, b, c = normal[0], normal[1], normal[2]
    x_0, y_0, z_0 = p_4[0], p_4[1], p_4[2]
    x_1, y_1, z_1 = p_6[0], p_6[1], p_6[2]
    x_2, y_2, z_2 = p_6[0] + v_droite[0], p_6[1] + v_droite[1], p_6[2] + v_droite[2]

    t = ((a*(x_1-x_0)+b*(y_1-y_0)+c*(z_1-z_0)) / (a*(x_1-x_2)+b*(y_1-y_2)+c*(z_1-z_2)))
    x = x_1 + t * (x_2 - x_1)
    y = y_1 + t * (y_2 - y_1)
    z = z_1 + t * (z_2 - z_1)

    return np.array([x, y, z])
    

