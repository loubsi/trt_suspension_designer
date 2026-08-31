import numpy as np
import matplotlib.pyplot as plt

def get_spring_length(wheel_deplct):
    d = DataClass()
    d.get_from_file("points.csv")
    d.get_from_file("points_deplacement.csv")
    prefix = "front"
    d.set_value(f"new_{prefix}_7", [np.nan, np.nan, wheel_deplct])


    struct = Structure()

    n_points = 0
    for i in range(len(excel_row_cols["points"][0])//2):
        v = d.get_value(f"{prefix}_{i}")[0:3]
        if not np.isnan(v[0]):
            n_points += 1
        else:
            break
        

    for i in range(n_points-1):#Le dernier est lié au ressort
        v = d.get_value(f"{prefix}_{i}")[0:3]
        struct.add_node(f"{i}", v)
        v_n = d.get_value(f"new_{prefix}_{i}")[0:3]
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

    prefix_link = "top_arm"
        
    conns = conns_def[f"{prefix_type_susp}_{prefix_link}"][:-1] # The last connection is the spring. Making it rigid would block the movment 

    for c in conns:
        struct.add_bar_connection(f"{c[0]}", f"{c[1]}")

    struct.solve_geometry()

    labels = []

    new_p_14 = np.array(struct.nodes["14"].new_coords)
    p_15 = np.array(d.get_value("front_15")[0:3])

    return np.linalg.norm(new_p_14 - p_15)


wheel_deplacements = np.linspace(0, 50, 50)
spring_lengths = [get_spring_length(wheel_deplct) for wheel_deplct in wheel_deplacements]

plt.plot(wheel_deplacements, spring_lengths)
plt.title("Spring length in function of front wheel vertical movement")
plt.xlabel("Front wheel vertical movement (mm)")
plt.ylabel("Spring length (mm)")
plt.show()
