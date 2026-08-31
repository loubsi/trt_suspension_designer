import numpy as np
from random import randint
from geometry import inter_2d, geometry_analysis
from data import *

FACTOR = 0.1
N_PER_GEN = 1000
N_GEN = 30
PERCENTAGE_BEST = 10
TOL_EARLY_STOP = 1e-4
N_PTS = len(excel_row_cols["points"][0]) // 2


def random_point_in_sphere(center, radius):
    """Random point in sphere with uniform density"""
    phi = np.random.uniform(0, 2 * np.pi)
    costheta = np.random.uniform(-1, 1)
    theta = np.arccos(costheta)

    r = radius * np.random.random() ** (1 / 3)

    x = center[0] + r * np.sin(theta) * np.cos(phi)
    y = center[1] + r * np.sin(theta) * np.sin(phi)
    z = center[2] + r * np.cos(theta)

    return np.array([x, y, z])


def cost(points_front, points_back, masses, values_names, targets, tolerances, weights, conns_list):
    """Cost function (assembled for all the values that we want to optimize)"""
    points_fr = points_front
    points_bk = points_back

    if np.allclose(points_front[12:], 0):
        points_fr = points_fr[0:12]
    if np.allclose(points_back[12:], 0):
        points_bk = points_bk[0:12]

    dict_analysis = geometry_analysis(values_names, points_fr, points_bk, masses, conns_list)

    values = []
    for value_name in values_names:
        values.append(dict_analysis[value_name])

    values = np.array(values)
    return np.sum(weights * np.abs(values - targets) / tolerances)


def mutate(point, p_1, p_2):
    """Mutate the point using a random vector from p_1 to p_2"""
    return point + FACTOR * (p_1 - p_2)


def project_point_dist(p_1, p_2, dist):
    """Project a point at a fixed distance along a direction"""
    point_1 = np.array(p_1)
    point_2 = np.array(p_2)
    v_12 = point_2 - point_1
    v_12 = v_12 / np.linalg.norm(v_12)
    return point_1 + dist * v_12


def project_point_plane(p_1, p_2, p_3, p_4):
    """Project the point p_4 on the plane defined by p_1, p_2 and p_3"""
    p_1 = np.array(p_1)
    p_2 = np.array(p_2)
    p_3 = np.array(p_3)
    p_4 = np.array(p_4)

    v_n = np.cross(p_2 - p_1, p_3 - p_1)
    a, b, c = v_n
    d = -a * p_1[0] - b * p_1[1] - c * p_1[2]
    t = (a * p_4[0] + b * p_4[1] + c * p_4[2] + d) / (a ** 2 + b ** 2 + c ** 2)
    return p_4 - t * v_n


def project_convergent(p_1, p_2, p_3, p_4, p_5, p_6):
    """Force convergence of three segments in the YZ plane"""

    n_p_1 = np.array([p_1[1], p_1[2]])
    n_p_2 = np.array([p_2[1], p_2[2]])
    n_p_3 = np.array([p_3[1], p_3[2]])
    n_p_4 = np.array([p_4[1], p_4[2]])
    n_p_5 = np.array([p_5[1], p_5[2]])
    n_p_6 = np.array([p_6[1], p_6[2]])

    p_inter = inter_2d(n_p_1, n_p_2, n_p_3, n_p_4)

    l_56 = np.linalg.norm(n_p_5 - n_p_6)

    v_5inter = p_inter - n_p_5
    v_5inter = v_5inter / np.linalg.norm(v_5inter)

    n_p_6 = n_p_5 + l_56 * v_5inter
    return np.array([p_6[0], n_p_6[0], n_p_6[1]])


def valid_solution(points, options_constraints):
    """Apply geometric constraints to make a solution valid"""
    pts = np.copy(np.array(points))

    if options_constraints["fixed_spring"]:
        if np.allclose(points[12:], 0):
            pts[11] = project_point_dist(pts[10], pts[11], np.linalg.norm(pts[10] - pts[11]))
        else:
            pts[14] = project_point_dist(pts[13], pts[14], np.linalg.norm(pts[13] - pts[14]))

    if options_constraints["fixed_tire"]:
        pts[7] = project_point_dist(pts[6], pts[7], np.linalg.norm(pts[6] - pts[7]))

    if options_constraints["chassis_plane"]:
        pts[3] = project_point_plane(pts[0], pts[1], pts[2], pts[3])

    if options_constraints["converging"]:
        pts[9] = project_convergent(pts[1], pts[4], pts[3], pts[5], pts[8], pts[9])

    return pts


def first_gen(points, radiuses, masses, values_names, targets, tolerances, weights, options_constraints, conns_list):
    """Generate the first generation"""
    geometries = np.zeros((N_PER_GEN, 2 * N_PTS, 3), dtype=np.float32)
    costs = np.zeros(N_PER_GEN, dtype=np.float32)

    for i in range(N_PER_GEN):
        rand_geometries = np.array([
            random_point_in_sphere(point, radius)
            if not np.array_equal(point, np.array([0, 0, 0]))
            else np.array([0, 0, 0])
            for point, radius in zip(points, radiuses)
        ])

        geometries[i, 0:N_PTS] = valid_solution(rand_geometries[0:N_PTS], options_constraints)
        geometries[i, N_PTS:] = valid_solution(rand_geometries[N_PTS:], options_constraints)

        costs[i] = cost(
            geometries[i, 0:N_PTS],
            geometries[i, N_PTS:],
            masses,
            values_names,
            targets,
            tolerances,
            weights,
            conns_list,
        )

    return geometries, costs


def next_gen(geometries, costs, masses, values_names, targets, tolerances, weights, options_constraints, conns_list):
    """Generate the next generation"""
    ind_cr = np.argsort(costs)
    best_indices = ind_cr[:int(N_PER_GEN * PERCENTAGE_BEST / 100)]

    next_geometries = np.zeros((N_PER_GEN, 2 * N_PTS, 3), dtype=np.float32)
    next_costs = np.zeros(N_PER_GEN, dtype=np.float32)

    for i in range(N_PER_GEN):
        best_fit = geometries[np.random.choice(best_indices)]
        parent_1 = geometries[np.random.choice(ind_cr)]
        parent_2 = geometries[np.random.choice(ind_cr)]

        mutated_geometry = np.array([
            mutate(best_fit[k], parent_1[k], parent_2[k])
            for k in range(2 * N_PTS)
        ])

        next_geometries[i, 0:N_PTS] = valid_solution(mutated_geometry[0:N_PTS], options_constraints)
        next_geometries[i, N_PTS:] = valid_solution(mutated_geometry[N_PTS:], options_constraints)

        next_costs[i] = cost(
            next_geometries[i, 0:N_PTS],
            next_geometries[i, N_PTS:],
            masses,
            values_names,
            targets,
            tolerances,
            weights,
            conns_list,
        )

    return next_geometries, next_costs


def optimize(points, radiuses, masses, values_names, targets, tolerances, weights, options_constraints, conns_list):
    """Optimize the geometry"""
    geometries, costs = first_gen(
        points, radiuses, masses, values_names,
        targets, tolerances, weights,
        options_constraints, conns_list
    )

    print("first")
    costs_history = [np.min(costs)]

    for i in range(N_GEN):
        print(f"Generation {i}")
        geometries, costs = next_gen(
            geometries, costs, masses, values_names,
            targets, tolerances, weights,
            options_constraints, conns_list
        )

        print(np.min(costs))
        costs_history.append(np.min(costs))

        if (
            len(costs_history) >= 3
            and abs(costs_history[-1] - costs_history[-2]) < TOL_EARLY_STOP
            and abs(costs_history[-2] - costs_history[-3]) < TOL_EARLY_STOP
        ):
            break

        if len(costs_history) >= 2 and costs_history[-1] >= costs_history[-2]:
            print("Not working")
            break

    return geometries[np.argmin(costs)], costs_history