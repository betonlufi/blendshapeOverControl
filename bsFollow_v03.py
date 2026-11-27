import maya.cmds as cmds

# ------------------------------------------------------------
# BUILD FUNCTION
# ------------------------------------------------------------

def build_single_control(
    CONTROL_NAME,
    vertex,
    HEAD_JOINT,
    CONTROL_SHAPE,
    CONTROL_SIZE,
    CONTROL_COLOR,
    MAIN_CONTROL
):
    # ------------------------------------------------------------
    # SETTINGS
    # ------------------------------------------------------------

    # ------------------------------------------------------------
    # GET SELECTED VERTEX
    # ------------------------------------------------------------

    if ".vtx[" not in vertex or not cmds.objExists(vertex):
        cmds.error("Surface Vertex is not a valid polygon vertex: {}".format(vertex))


    # ------------------------------------------------------------
    # CHECK HEAD JOINT
    # ------------------------------------------------------------

    if not cmds.objExists(HEAD_JOINT):
        cmds.error(
            "Head joint does not exist: {}".format(HEAD_JOINT)
        )


    # ------------------------------------------------------------
    # GET VERTEX WORLD POSITION
    # ------------------------------------------------------------

    vertex_pos = cmds.pointPosition(
        vertex,
        world=True
    )


    # ------------------------------------------------------------
    # GET UV FROM SELECTED VERTEX
    # ------------------------------------------------------------

    uv_components = cmds.polyListComponentConversion(
        vertex,
        fromVertex=True,
        toUV=True
    )

    uv_components = cmds.ls(
        uv_components,
        flatten=True
    )

    if not uv_components:
        cmds.error(
            "Could not find UV coordinates for selected vertex."
        )

    # For this workflow we use the first UV associated with the vertex.
    uv = cmds.polyEditUV(
        uv_components[0],
        query=True
    )

    vertex_u = uv[0]
    vertex_v = uv[1]

    print("Vertex UV: U={} V={}".format(
        vertex_u,
        vertex_v
    ))


    # ------------------------------------------------------------
    # NAMES
    # ------------------------------------------------------------

    joint_name = CONTROL_NAME + "_jnt"
    ctrl_name = CONTROL_NAME + "_Ctrl"
    off_grp_name = CONTROL_NAME + "_Off_grp"
    pin_grp_name = CONTROL_NAME + "_Pin_grp"

    connect_ctrl_grp_name = CONTROL_NAME + "_Connect_Ctrl_grp"
    rig_connect_grp_name = CONTROL_NAME + "_Rig_Connect_grp"


    # ------------------------------------------------------------
    # SAFETY CHECK
    # ------------------------------------------------------------

    nodes_to_create = [
        joint_name,
        ctrl_name,
        off_grp_name,
        pin_grp_name,
        connect_ctrl_grp_name,
        rig_connect_grp_name
    ]

    for node in nodes_to_create:

        if cmds.objExists(node):

            cmds.error(
                "Node already exists: {}. Build cancelled.".format(
                    node
                )
            )


    # ------------------------------------------------------------
    # STEP 1
    # CREATE TEMP POSITION LOCATOR AT SELECTED VERTEX
    # ------------------------------------------------------------

    temp_locator = cmds.spaceLocator(
        name=CONTROL_NAME + "_TEMP_pos_loc"
    )[0]

    cmds.xform(
        temp_locator,
        worldSpace=True,
        translation=vertex_pos
    )


    # ------------------------------------------------------------
    # CREATE JOINT
    # ------------------------------------------------------------

    cmds.select(clear=True)

    joint = cmds.joint(
        name=joint_name
    )


    # Snap joint to locator
    temp_constraint = cmds.pointConstraint(
        temp_locator,
        joint,
        maintainOffset=False
    )[0]

    cmds.delete(temp_constraint)


    # ------------------------------------------------------------
    # CREATE CONTROL CURVE
    # ------------------------------------------------------------

    # Create CTRL at world origin.
    # Do NOT move it to the vertex here.
    if CONTROL_SHAPE == "Circle":
        ctrl = cmds.circle(
            name=ctrl_name,
            normal=(0, 0, 1),
            radius=CONTROL_SIZE,
            constructionHistory=False
        )[0]

    elif CONTROL_SHAPE == "Sphere":
        ctrl = cmds.circle(
            name=ctrl_name,
            normal=(1, 0, 0),
            radius=CONTROL_SIZE,
            constructionHistory=False
        )[0]

        sphere_y = cmds.circle(
            normal=(0, 1, 0),
            radius=CONTROL_SIZE,
            constructionHistory=False
        )[0]

        sphere_z = cmds.circle(
            normal=(0, 0, 1),
            radius=CONTROL_SIZE,
            constructionHistory=False
        )[0]

        for temp_curve in [sphere_y, sphere_z]:
            shapes = cmds.listRelatives(
                temp_curve,
                shapes=True,
                fullPath=True
            ) or []

            for shape in shapes:
                cmds.parent(
                    shape,
                    ctrl,
                    shape=True,
                    relative=True
                )

            cmds.delete(temp_curve)

    elif CONTROL_SHAPE == "Cube":
        points = [
            (-1 * CONTROL_SIZE, -1 * CONTROL_SIZE, -1 * CONTROL_SIZE), (-1 * CONTROL_SIZE, -1 * CONTROL_SIZE,  1 * CONTROL_SIZE),
            (-1 * CONTROL_SIZE,  1 * CONTROL_SIZE,  1 * CONTROL_SIZE), (-1 * CONTROL_SIZE,  1 * CONTROL_SIZE, -1 * CONTROL_SIZE),
            (-1 * CONTROL_SIZE, -1 * CONTROL_SIZE, -1 * CONTROL_SIZE), ( 1 * CONTROL_SIZE, -1 * CONTROL_SIZE, -1 * CONTROL_SIZE),
            ( 1 * CONTROL_SIZE, -1 * CONTROL_SIZE,  1 * CONTROL_SIZE), (-1 * CONTROL_SIZE, -1 * CONTROL_SIZE,  1 * CONTROL_SIZE),
            (-1 * CONTROL_SIZE,  1 * CONTROL_SIZE,  1 * CONTROL_SIZE), ( 1 * CONTROL_SIZE,  1 * CONTROL_SIZE,  1 * CONTROL_SIZE),
            ( 1 * CONTROL_SIZE, -1 * CONTROL_SIZE,  1 * CONTROL_SIZE), ( 1 * CONTROL_SIZE, -1 * CONTROL_SIZE, -1 * CONTROL_SIZE),
            ( 1 * CONTROL_SIZE,  1 * CONTROL_SIZE, -1 * CONTROL_SIZE), ( 1 * CONTROL_SIZE,  1 * CONTROL_SIZE,  1 * CONTROL_SIZE),
            (-1 * CONTROL_SIZE,  1 * CONTROL_SIZE,  1 * CONTROL_SIZE), (-1 * CONTROL_SIZE,  1 * CONTROL_SIZE, -1 * CONTROL_SIZE),
            ( 1 * CONTROL_SIZE,  1 * CONTROL_SIZE, -1 * CONTROL_SIZE)
        ]

        ctrl = cmds.curve(
            name=ctrl_name,
            degree=1,
            point=points
        )

    else:
        cmds.error("Unsupported Control Shape: {}".format(CONTROL_SHAPE))

    # Control display color.
    color_indices = {
        "Yellow": 17,
        "Red": 13,
        "Blue": 6,
        "Green": 14,
        "Cyan": 18,
        "Magenta": 9,
        "White": 16
    }

    ctrl_shapes = cmds.listRelatives(
        ctrl,
        shapes=True,
        fullPath=True
    ) or []

    for shape in ctrl_shapes:
        cmds.setAttr(shape + ".overrideEnabled", 1)
        cmds.setAttr(
            shape + ".overrideColor",
            color_indices.get(CONTROL_COLOR, 17)
        )

    # Keep CTRL clean.
    cmds.makeIdentity(
        ctrl,
        apply=True,
        translate=True,
        rotate=True,
        scale=True,
        normal=False
    )

    # ------------------------------------------------------------
    # STEP 2
    # CREATE OFFSET GROUP
    # ------------------------------------------------------------

    off_grp = cmds.group(
        empty=True,
        name=off_grp_name
    )

    # Snap offset group to Ctrl position.
    cmds.xform(
        off_grp,
        worldSpace=True,
        translation=vertex_pos
    )

    cmds.parent(
        ctrl,
        off_grp,
        relative=True
    )

    cmds.parent(
        joint,
        ctrl
    )


    # ------------------------------------------------------------
    # STEP 3
    # CREATE EMPTY PIN GROUP
    # ------------------------------------------------------------

    pin_grp = cmds.group(
        empty=True,
        name=pin_grp_name
    )

    # IMPORTANT:
    # Do NOT move Pin_grp to the vertex.
    # It must remain at world origin before PointOnPoly Constraint.

    # ------------------------------------------------------------
    # STEP 4
    # POINT ON POLY CONSTRAINT
    # Maintain Offset = ON
    # ------------------------------------------------------------

    pop_constraint = cmds.pointOnPolyConstraint(
        vertex,
        pin_grp,
        maintainOffset=True
    )[0]


    # ------------------------------------------------------------
    # SET POINT ON POLY U/V
    # ------------------------------------------------------------

    mesh_name = vertex.split(".vtx[")[0]
    mesh_short_name = mesh_name.split("|")[-1].split(":")[-1]

    u_attr = pop_constraint + "." + mesh_short_name + "U0"
    v_attr = pop_constraint + "." + mesh_short_name + "V0"

    if not cmds.objExists(u_attr):
        cmds.error(
            "PointOnPoly U attribute not found: {}".format(u_attr)
        )

    if not cmds.objExists(v_attr):
        cmds.error(
            "PointOnPoly V attribute not found: {}".format(v_attr)
        )

    cmds.setAttr(
        u_attr,
        vertex_u
    )

    cmds.setAttr(
        v_attr,
        vertex_v
    )

    print(
        "PointOnPoly UV set: U={} V={}".format(
            vertex_u,
            vertex_v
        )
    )

    # ------------------------------------------------------------
    # STEP 5
    # BREAK ROTATION CONNECTIONS FROM POINT ON POLY
    # ------------------------------------------------------------

    for axis in ["X", "Y", "Z"]:

        attr = pin_grp + ".rotate" + axis

        incoming = cmds.listConnections(
            attr,
            source=True,
            destination=False,
            plugs=True
        ) or []

        for source_plug in incoming:

            if cmds.isConnected(
                source_plug,
                attr
            ):

                cmds.disconnectAttr(
                    source_plug,
                    attr
                )


    # ------------------------------------------------------------
    # FREEZE PIN GROUP ROTATION
    # ------------------------------------------------------------

    cmds.makeIdentity(
        pin_grp,
        apply=True,
        translate=False,
        rotate=True,
        scale=False,
        normal=False
    )


    # ------------------------------------------------------------
    # STEP 6
    # HEAD JOINT -> ORIENT CONSTRAINT -> PIN GROUP
    # Maintain Offset = ON
    # ------------------------------------------------------------

    orient_constraint = cmds.orientConstraint(
        HEAD_JOINT,
        pin_grp,
        maintainOffset=True
    )[0]


    # ------------------------------------------------------------
    # STEP 7
    # OFF GROUP -> PIN GROUP
    # ------------------------------------------------------------

    cmds.parent(
        off_grp,
        pin_grp
    )

    # ------------------------------------------------------------
    # STEP 8
    # GROUP JOINT TWICE
    #
    # Reproduce manual Ctrl+G behavior explicitly.
    # Preserve the joint world transform.
    # ------------------------------------------------------------

    # Store current joint world matrix
    joint_world_matrix = cmds.xform(
        joint,
        query=True,
        worldSpace=True,
        matrix=True
    )

    # Get current parent of joint
    joint_parent = cmds.listRelatives(
        joint,
        parent=True,
        fullPath=True
    )

    joint_parent = joint_parent[0] if joint_parent else None


    # ------------------------------------------------------------
    # CREATE CONNECT_CTRL_GRP
    # ------------------------------------------------------------

    connect_ctrl_grp = cmds.group(
        empty=True,
        name=connect_ctrl_grp_name
    )

    # Put group exactly at joint
    cmds.xform(
        connect_ctrl_grp,
        worldSpace=True,
        matrix=joint_world_matrix
    )

    # Put group into joint's current hierarchy
    if joint_parent:
        cmds.parent(
            connect_ctrl_grp,
            joint_parent
        )

        # Parenting can alter local transforms,
        # restore exact world transform.
        cmds.xform(
            connect_ctrl_grp,
            worldSpace=True,
            matrix=joint_world_matrix
        )


    # Parent joint under Connect group
    cmds.parent(
        joint,
        connect_ctrl_grp
    )

    # Restore joint exact world transform
    cmds.xform(
        joint,
        worldSpace=True,
        matrix=joint_world_matrix
    )


    # ------------------------------------------------------------
    # CREATE RIG_CONNECT_GRP
    # ------------------------------------------------------------

    rig_connect_grp = cmds.group(
        empty=True,
        name=rig_connect_grp_name
    )

    # Same transform as Connect group / joint
    cmds.xform(
        rig_connect_grp,
        worldSpace=True,
        matrix=joint_world_matrix
    )

    # Put Rig group where Connect group currently lives
    connect_parent = cmds.listRelatives(
        connect_ctrl_grp,
        parent=True,
        fullPath=True
    )

    connect_parent = connect_parent[0] if connect_parent else None

    if connect_parent:
        cmds.parent(
            rig_connect_grp,
            connect_parent
        )

        cmds.xform(
            rig_connect_grp,
            worldSpace=True,
            matrix=joint_world_matrix
        )


    # Parent Connect group under Rig group
    cmds.parent(
        connect_ctrl_grp,
        rig_connect_grp
    )

    # Preserve transforms explicitly
    cmds.xform(
        connect_ctrl_grp,
        worldSpace=True,
        matrix=joint_world_matrix
    )

    cmds.xform(
        joint,
        worldSpace=True,
        matrix=joint_world_matrix
    )


    # ------------------------------------------------------------
    # RESTORE JOINT POSITION FROM TEMP LOCATOR
    # ------------------------------------------------------------

    temp_constraint = cmds.pointConstraint(
        temp_locator,
        joint,
        maintainOffset=False
    )[0]

    cmds.delete(temp_constraint)

    # ------------------------------------------------------------
    # STEP 9
    # UNPARENT RIG_CONNECT_GRP TO WORLD
    # ------------------------------------------------------------

    rig_connect_grp = cmds.ls(
        rig_connect_grp_name,
        long=True
    )[0]

    cmds.parent(
        rig_connect_grp,
        world=True
    )

    # Refresh names after hierarchy change.

    rig_connect_grp = cmds.ls(
        rig_connect_grp_name,
        long=True
    )[0]

    connect_ctrl_grp = cmds.ls(
        connect_ctrl_grp_name,
        long=True
    )[0]

    joint = cmds.ls(
        joint_name,
        long=True
    )[0]


    # ------------------------------------------------------------
    # SNAP JOINT BACK TO TEMP LOCATOR
    # ------------------------------------------------------------

    snap_constraint = cmds.parentConstraint(
        temp_locator,
        joint,
        maintainOffset=False
    )[0]

    cmds.delete(snap_constraint)


    # ------------------------------------------------------------
    # ZERO CONNECT HIERARCHY
    # ------------------------------------------------------------

    # Snap Rig_Connect_grp to our reference locator.
    snap_constraint = cmds.parentConstraint(
        temp_locator,
        rig_connect_grp,
        maintainOffset=False
    )[0]

    cmds.delete(snap_constraint)


    # Connect_Ctrl_grp must be zero relative to Rig_Connect_grp.
    cmds.setAttr(connect_ctrl_grp + ".translateX", 0)
    cmds.setAttr(connect_ctrl_grp + ".translateY", 0)
    cmds.setAttr(connect_ctrl_grp + ".translateZ", 0)

    cmds.setAttr(connect_ctrl_grp + ".rotateX", 0)
    cmds.setAttr(connect_ctrl_grp + ".rotateY", 0)
    cmds.setAttr(connect_ctrl_grp + ".rotateZ", 0)


    # Joint must be zero relative to Connect_Ctrl_grp.
    cmds.setAttr(joint + ".translateX", 0)
    cmds.setAttr(joint + ".translateY", 0)
    cmds.setAttr(joint + ".translateZ", 0)

    cmds.setAttr(joint + ".rotateX", 0)
    cmds.setAttr(joint + ".rotateY", 0)
    cmds.setAttr(joint + ".rotateZ", 0)

    # ------------------------------------------------------------
    # STEP 10
    # HEAD JOINT -> PARENT CONSTRAINT -> RIG_CONNECT_GRP
    # Maintain Offset = ON
    # ------------------------------------------------------------

    parent_constraint = cmds.parentConstraint(
        HEAD_JOINT,
        rig_connect_grp,
        maintainOffset=True
    )[0]
    
# ------------------------------------------------------------
# GLOBAL SCALE GROUP
# ------------------------------------------------------------

    global_grp = "BlendshapeControls_grp"
    if not cmds.objExists(global_grp):

        global_grp = cmds.group(
            empty=True,
            name=global_grp
        )

        # Keep it exactly at world origin.
        cmds.setAttr(global_grp + ".translateX", 0)
        cmds.setAttr(global_grp + ".translateY", 0)
        cmds.setAttr(global_grp + ".translateZ", 0)

        cmds.setAttr(global_grp + ".rotateX", 0)
        cmds.setAttr(global_grp + ".rotateY", 0)
        cmds.setAttr(global_grp + ".rotateZ", 0)

        cmds.setAttr(global_grp + ".scaleX", 1)
        cmds.setAttr(global_grp + ".scaleY", 1)
        cmds.setAttr(global_grp + ".scaleZ", 1)

        # Main Control scale -> Global Group scale
        for axis in ["X", "Y", "Z"]:
            cmds.connectAttr(
                MAIN_CONTROL + ".scale" + axis,
                global_grp + ".scale" + axis,
                force=True
            )


    # Parent this Rig_Connect_grp under the common Global Group.
    cmds.parent(
        rig_connect_grp,
        global_grp
    )

    cmds.parent(
        pin_grp,
        global_grp
    )

# Refresh DAG paths after parenting.
    rig_connect_grp = cmds.ls(
        rig_connect_grp_name,
        long=True
    )[0]

    connect_ctrl_grp = cmds.ls(
        connect_ctrl_grp_name,
        long=True
    )[0]

    joint = cmds.ls(
        joint_name,
        long=True
    )[0]

    pin_grp = cmds.ls(
        pin_grp_name,
        long=True
    )[0]

    # ------------------------------------------------------------
    # STEP 11
    # CTRL -> CONNECT_CTRL_GRP
    # ------------------------------------------------------------

    channels = [
        "translateX",
        "translateY",
        "translateZ",
        "rotateX",
        "rotateY",
        "rotateZ"
    ]

    for channel in channels:

        source_attr = ctrl + "." + channel
        destination_attr = connect_ctrl_grp + "." + channel

        cmds.connectAttr(
            source_attr,
            destination_attr,
            force=True
        )

    # ------------------------------------------------------------
    # CLEANUP TEMP LOCATOR
    # ------------------------------------------------------------

    if cmds.objExists(temp_locator):
        cmds.delete(temp_locator)

    # ------------------------------------------------------------
    # FINISH
    # ------------------------------------------------------------

    cmds.select(
        ctrl,
        replace=True
    )


    print("")
    print("========================================")
    print(" BLENDSHAPE FOLLOW CONTROL - COMPLETE")
    print("========================================")

    print("Vertex:")
    print("  {}".format(vertex))

    print("Vertex UV:")
    print(
        "  U={}  V={}".format(
            vertex_u,
            vertex_v
        )
    )

    print("Head joint:")
    print("  {}".format(HEAD_JOINT))

    print("")
    print("Control setup:")
    print("  {}".format(pin_grp))
    print("  {}".format(off_grp))
    print("  {}".format(ctrl))

    print("")
    print("Rig connection:")
    print("  {}".format(rig_connect_grp))
    print("  {}".format(connect_ctrl_grp))
    print("  {}".format(joint))

    print("")
    print("Build complete.")
    print("========================================")


# ------------------------------------------------------------
# BUILD WRAPPER / SIMPLE X MIRROR
# ------------------------------------------------------------

def get_mirrored_vertex(source_vertex):
    mesh = source_vertex.split(".vtx[")[0]

    source_pos = cmds.pointPosition(
        source_vertex,
        world=True
    )

    target_pos = (
        -source_pos[0],
        source_pos[1],
        source_pos[2]
    )

    vertices = cmds.ls(
        mesh + ".vtx[*]",
        flatten=True
    ) or []

    if not vertices:
        cmds.error("Could not read vertices from mesh: {}".format(mesh))

    best_vertex = None
    best_distance_sq = None

    for candidate in vertices:
        pos = cmds.pointPosition(
            candidate,
            world=True
        )

        dx = pos[0] - target_pos[0]
        dy = pos[1] - target_pos[1]
        dz = pos[2] - target_pos[2]

        distance_sq = dx * dx + dy * dy + dz * dz

        if best_distance_sq is None or distance_sq < best_distance_sq:
            best_distance_sq = distance_sq
            best_vertex = candidate

    return best_vertex, best_distance_sq ** 0.5


def build_control(*args):
    base_name = cmds.textField(
        control_name_field,
        query=True,
        text=True
    ).strip()

    if not base_name:
        cmds.error("Please enter a Control Name.")

    vertex = cmds.textField(
        surface_vertex_field,
        query=True,
        text=True
    ).strip()

    if not vertex:
        cmds.error("Please select a Surface Vertex.")

    if ".vtx[" not in vertex or not cmds.objExists(vertex):
        cmds.error("Surface Vertex is not a valid polygon vertex: {}".format(vertex))

    head_joint = cmds.textField(
        head_joint_field,
        query=True,
        text=True
    ).strip()

    if not head_joint:
        cmds.error("Please select a Head Joint.")
        
    main_control = cmds.textField(
        main_control_field,
        query=True,
        text=True
    ).strip()

    if not main_control:
        cmds.error("Please select a Main Control.")

    if not cmds.objExists(main_control):
        cmds.error(
            "Main Control does not exist: {}".format(main_control)
    )

    control_shape = cmds.optionMenu(
        control_shape_menu,
        query=True,
        value=True
    )

    control_size = cmds.floatField(
        control_size_field,
        query=True,
        value=True
    )

    if control_size <= 0:
        cmds.error("Control Size must be greater than 0.")

    control_color = selected_control_color

    mirror_enabled = cmds.checkBox(
        mirror_checkbox,
        query=True,
        value=True
    )

    if not mirror_enabled:
        build_single_control(
            base_name,
            vertex,
            head_joint,
            control_shape,
            control_size,
            control_color,
            main_control
        )
        return True

    source_x = cmds.pointPosition(
        vertex,
        world=True
    )[0]

    if abs(source_x) < 0.0001:
        cmds.error("Mirror requires a vertex away from the X=0 center line.")

    if source_x > 0:
        source_suffix = "_L"
        mirror_suffix = "_R"
    else:
        source_suffix = "_R"
        mirror_suffix = "_L"

    mirrored_vertex, mirror_distance = get_mirrored_vertex(vertex)

    print("")
    print("Mirror vertex:")
    print("  Source:   {}".format(vertex))
    print("  Mirrored: {}".format(mirrored_vertex))
    print("  Distance from exact X mirror: {:.6f}".format(mirror_distance))

    build_single_control(
        base_name + source_suffix,
        vertex,
        head_joint,
        control_shape,
        control_size,
        control_color,
        main_control
    )

    build_single_control(
        base_name + mirror_suffix,
        mirrored_vertex,
        head_joint,
        control_shape,
        control_size,
        control_color,
        main_control
    )
    return True


# ------------------------------------------------------------
# GUI CALLBACK - USE SELECTED SURFACE VERTEX
# ------------------------------------------------------------

def use_selected_surface_vertex(*args):
    selection = cmds.ls(selection=True, flatten=True)

    if len(selection) != 1:
        warn_status("Please select exactly ONE polygon vertex.")
        return

    vertex = selection[0]

    if ".vtx[" not in vertex:
        warn_status("Selection must be a polygon vertex.")
        return

    cmds.textField(
        surface_vertex_field,
        edit=True,
        text=vertex
    )


# ------------------------------------------------------------
# GUI CALLBACK - USE SELECTED HEAD JOINT
# ------------------------------------------------------------

def use_selected_head_joint(*args):
    selection = cmds.ls(selection=True, type="joint")

    if len(selection) != 1:
        warn_status("Please select exactly ONE joint.")
        return

    cmds.textField(
        head_joint_field,
        edit=True,
        text=selection[0]
    )

def use_selected_main_control(*args):
    selection = cmds.ls(selection=True)

    if len(selection) != 1:
        warn_status("Please select exactly ONE Main Control.")
        return

    cmds.textField(
        main_control_field,
        edit=True,
        text=selection[0]
    )
 

# ------------------------------------------------------------
# SKIN WEIGHT PREVIEW
# ------------------------------------------------------------

def canonical_vertex(vertex):
    matches = cmds.ls(vertex, long=True, flatten=True) or []
    if len(matches) != 1 or ".vtx[" not in matches[0]:
        raise ValueError("Expected a single polygon vertex: {}".format(vertex))

    mesh, index = matches[0].rsplit(".vtx[", 1)
    if cmds.nodeType(mesh) == "mesh":
        mesh = mesh.rsplit("|", 1)[0]
    return mesh + ".vtx[" + index


def get_weight_centers(vertex, mirror_enabled):
    vertex = canonical_vertex(vertex)
    if not mirror_enabled:
        return [("", vertex)]

    source_x = cmds.pointPosition(vertex, world=True)[0]
    if abs(source_x) < 0.0001:
        raise ValueError("Mirror requires a vertex away from the X=0 center line.")

    mirrored_vertex, _ = get_mirrored_vertex(vertex)
    mirrored_vertex = canonical_vertex(mirrored_vertex)
    mirror_x = cmds.pointPosition(mirrored_vertex, world=True)[0]
    if source_x * mirror_x >= 0:
        raise ValueError("Could not find a mirrored vertex on the opposite side of X=0.")

    suffixes = ("_L", "_R") if source_x > 0 else ("_R", "_L")
    return [(suffixes[0], vertex), (suffixes[1], mirrored_vertex)]


def get_vertex_rings(center_vertex, ring_count):
    center_vertex = canonical_vertex(center_vertex)
    mesh = center_vertex.split(".vtx[")[0]
    visited = {center_vertex}
    rings = [[center_vertex]]

    for _ in range(ring_count):
        edges = cmds.polyListComponentConversion(
            rings[-1], fromVertex=True, toEdge=True
        ) or []
        if not edges:
            break

        neighbors = cmds.polyListComponentConversion(
            edges, fromEdge=True, toVertex=True
        ) or []
        if not neighbors:
            break

        vertices = cmds.ls(neighbors, long=True, flatten=True) or []
        next_ring = {canonical_vertex(vertex) for vertex in vertices}
        next_ring = {
            vertex for vertex in next_ring - visited
            if vertex.startswith(mesh + ".vtx[")
        }
        if not next_ring:
            break
        rings.append(sorted(next_ring))
        visited.update(next_ring)

    return rings


def preview_weight_area(*args):
    vertex = cmds.textField(surface_vertex_field, query=True, text=True).strip()
    ring_count = cmds.intField(vertex_rings_field, query=True, value=True)
    mirror_enabled = cmds.checkBox(mirror_checkbox, query=True, value=True)

    try:
        if not vertex:
            raise ValueError("Please select a Surface Vertex.")
        centers = get_weight_centers(vertex, mirror_enabled)
        vertices = {
            component
            for _, center in centers
            for ring in get_vertex_rings(center, ring_count)
            for component in ring
        }
    except ValueError as error:
        warn_status(str(error))
        return

    cmds.select(sorted(vertices), replace=True)
    print("Skin Weight Preview: {} vertices across {} center(s), {} rings.".format(
        len(vertices), len(centers), ring_count
    ))
    return True


def add_skin_influence(skin_cluster, joint):
    cmds.skinCluster(skin_cluster, edit=True, addInfluence=joint, weight=0.0)
    matrix_connections = cmds.listConnections(
        joint + ".worldMatrix[0]", source=False, destination=True, plugs=True
    ) or []
    matrix_prefix = skin_cluster + ".matrix["
    for plug in matrix_connections:
        if plug.startswith(matrix_prefix):
            index = plug[len(matrix_prefix):-1]
            bind_matrix = cmds.getAttr(joint + ".worldInverseMatrix[0]")
            cmds.setAttr(
                skin_cluster + ".bindPreMatrix[{}]".format(index),
                bind_matrix,
                type="matrix"
            )
            return

    cmds.error("Could not find influence index for {}".format(joint))


def add_influence_initial_weights(*args):
    base_name = cmds.textField(control_name_field, query=True, text=True).strip()
    vertex = cmds.textField(surface_vertex_field, query=True, text=True).strip()
    ring_count = cmds.intField(vertex_rings_field, query=True, value=True)
    max_weight = cmds.floatField(max_weight_field, query=True, value=True)
    mirror_enabled = cmds.checkBox(mirror_checkbox, query=True, value=True)

    if not base_name:
        warn_status("Please enter a Control Name.")
        return
    if not vertex:
        warn_status("Please select a Surface Vertex.")
        return
    if not 0 < max_weight <= 1:
        warn_status("Max Weight must be greater than 0 and at most 1.")
        return

    targets = []
    try:
        for suffix, center in get_weight_centers(vertex, mirror_enabled):
            joint_name = base_name + suffix + "_jnt"
            joints = cmds.ls(joint_name, type="joint", long=True) or []
            if len(joints) != 1:
                raise ValueError(
                    "Expected one joint named {}. Check the rig before weighting.".format(joint_name)
                )
            targets.append((joints[0], get_vertex_rings(center, ring_count)))
    except ValueError as error:
        warn_status(str(error))
        return

    mesh = targets[0][1][0][0].split(".vtx[")[0]
    history = cmds.listHistory(mesh) or []
    skin_clusters = cmds.ls(history, type="skinCluster") if history else []
    if not skin_clusters:
        warn_status("No skinCluster found on mesh: {}".format(mesh))
        return
    skin_cluster = skin_clusters[0]

    weights_by_vertex = {}
    total_levels = float(ring_count + 1)
    for joint, rings in sorted(targets):
        for ring_index, ring in enumerate(rings):
            weight = max_weight * (1.0 - ring_index / total_levels)
            for component in ring:
                weights_by_vertex.setdefault(component, []).append((joint, weight))

    influences = cmds.skinCluster(skin_cluster, query=True, influence=True) or []
    existing = set(cmds.ls(influences, long=True) or []) if influences else set()

    cmds.undoInfo(openChunk=True, chunkName="Blendshape Follow Initial Weights")
    try:
        for joint, _ in sorted(targets):
            if joint not in existing:
                add_skin_influence(skin_cluster, joint)

        for component, weights in sorted(weights_by_vertex.items()):
            scale = max(1.0, sum(weight for _, weight in weights))
            cmds.skinPercent(
                skin_cluster,
                component,
                transformValue=[(joint, weight / scale) for joint, weight in weights],
                normalize=True
            )
    finally:
        cmds.undoInfo(closeChunk=True)

    print("Initial skin weights complete: {} vertices, {} joint(s).".format(
        len(weights_by_vertex), len(targets)
    ))
    return True


# ------------------------------------------------------------
# GUI CALLBACKS
# ------------------------------------------------------------

def set_status(message):
    label = message if len(message) <= 48 else message[:45] + "..."
    cmds.text(status_line, edit=True, label=label, annotation=message)


def warn_status(message):
    cmds.warning(message)
    set_status("Warning: " + message)


def run_gui_action(action, success_message, *args):
    try:
        completed = action(*args)
    except Exception as error:
        set_status("Error: " + str(error))
        raise
    if completed:
        set_status(success_message)


def update_name_preview(*args):
    name = cmds.textField(control_name_field, query=True, text=True).strip()
    mirror = cmds.checkBox(mirror_checkbox, query=True, value=True)
    if not name:
        preview = "Enter a Control Name"
    elif mirror:
        preview = "{0}_L_Ctrl / {0}_R_Ctrl".format(name)
    else:
        preview = name + "_Ctrl"
    label = preview if len(preview) <= 48 else preview[:45] + "..."
    cmds.text(name_preview, edit=True, label=label, annotation=preview)


def select_control_color(color, *args):
    global selected_control_color
    selected_control_color = color
    for name, button in color_buttons.items():
        label = "\u2713" if name == color else ""
        cmds.button(button, edit=True, label=label)


def reset_fields(*args):
    cmds.textField(control_name_field, edit=True, text="")
    cmds.textField(surface_vertex_field, edit=True, text="")
    cmds.optionMenu(control_shape_menu, edit=True, value="Circle")
    cmds.floatField(control_size_field, edit=True, value=1.0)
    cmds.checkBox(mirror_checkbox, edit=True, value=False)
    cmds.intField(vertex_rings_field, edit=True, value=3)
    cmds.floatField(max_weight_field, edit=True, value=1.0)
    select_control_color("Yellow")
    update_name_preview()
    return True


# ------------------------------------------------------------
# GUI
# ------------------------------------------------------------

def begin_section(title, parent):
    frame = cmds.frameLayout(
        parent=parent, label=title, collapsable=False, marginWidth=10, marginHeight=8
    )
    return cmds.columnLayout(parent=frame, adjustableColumn=True, rowSpacing=4)


def selection_field(parent, label, callback, tooltip):
    cmds.text(parent=parent, label=label, align="left", annotation=tooltip)
    row = cmds.rowLayout(
        parent=parent, numberOfColumns=2, adjustableColumn=1,
        columnWidth2=(290, 96), columnAttach2=("both", "both"), columnOffset2=(3, 3)
    )
    field = cmds.textField(parent=row, text="", annotation=tooltip)
    cmds.button(
        parent=row, label="Use Selected", annotation=tooltip,
        command=lambda *args: run_gui_action(callback, "", *args)
    )
    return field


def field_pair(parent):
    row = cmds.rowLayout(
        parent=parent, numberOfColumns=2, adjustableColumn=1,
        columnWidth2=(193, 193), columnAttach2=("both", "both"), columnOffset2=(3, 3)
    )
    left = cmds.columnLayout(parent=row, adjustableColumn=True, rowSpacing=3)
    right = cmds.columnLayout(parent=row, adjustableColumn=True, rowSpacing=3)
    return left, right


WINDOW_NAME = "blendshapeFollowControlWindow"

if cmds.window(WINDOW_NAME, exists=True):
    cmds.deleteUI(WINDOW_NAME)

window = cmds.window(
    WINDOW_NAME, title="Blendshape Follow Tools v0.3",
    width=430, resizeToFitChildren=True
)
body = cmds.columnLayout(
    parent=window, adjustableColumn=True, rowSpacing=7,
    columnAttach=("both", 8)
)
cmds.separator(parent=body, height=3, style="none")

rig_setup = begin_section("01 — RIG SETUP", body)
cmds.text(parent=rig_setup, label="Shared settings for all follow controls.", align="left")
head_joint_field = selection_field(
    rig_setup, "Head Joint", use_selected_head_joint,
    "Drives the orientation of the pinned controls and the head motion of their joints."
)
main_control_field = selection_field(
    rig_setup, "Global Scale Control", use_selected_main_control,
    "Drives the scale of the shared BlendshapeControls_grp."
)

follow_control = begin_section("02 — FOLLOW CONTROL", body)
cmds.text(parent=follow_control, label="Control Name", align="left")
control_name_field = cmds.textField(parent=follow_control, text="")
surface_vertex_field = selection_field(
    follow_control, "Surface Vertex", use_selected_surface_vertex,
    "Choose the polygon vertex that the follow control will track."
)
shape_column, size_column = field_pair(follow_control)
cmds.text(parent=shape_column, label="Control Shape", align="left")
control_shape_menu = cmds.optionMenu(parent=shape_column)
for shape in ("Circle", "Sphere", "Cube"):
    cmds.menuItem(parent=control_shape_menu, label=shape)
cmds.text(parent=size_column, label="Control Size", align="left")
control_size_field = cmds.floatField(
    parent=size_column, value=1.0, minValue=0.001, precision=3
)

cmds.text(parent=follow_control, label="Control Color", align="left")
color_row = cmds.rowLayout(
    parent=follow_control, numberOfColumns=7,
    columnWidth=[(column, 56) for column in range(1, 8)]
)
color_indices = (
    ("Yellow", 17), ("Red", 13), ("Blue", 6), ("Green", 14),
    ("Cyan", 18), ("Magenta", 9), ("White", 16)
)
color_buttons = {}
for color, index in color_indices:
    color_buttons[color] = cmds.button(
        parent=color_row, label="", width=30, height=30,
        backgroundColor=cmds.colorIndex(index, query=True),
        annotation="Set control color to {} (Maya index {}).".format(color, index),
        command=lambda *args, name=color: select_control_color(name)
    )

mirror_checkbox = cmds.checkBox(
    parent=follow_control, label="Mirror X (_L / _R)", value=False,
    changeCommand=update_name_preview
)
name_preview = cmds.text(parent=follow_control, align="left", font="smallBoldLabelFont")
cmds.textField(control_name_field, edit=True, textChangedCommand=update_name_preview)
cmds.button(
    parent=follow_control, label="Build Control", height=32,
    backgroundColor=(0.26, 0.38, 0.48),
    command=lambda *args: run_gui_action(build_control, "Build complete.", *args)
)

weights_section = begin_section("03 — INITIAL SKIN WEIGHTS", body)
rings_column, weight_column = field_pair(weights_section)
cmds.text(parent=rings_column, label="Vertex Rings", align="left")
vertex_rings_field = cmds.intField(parent=rings_column, value=3, minValue=1)
cmds.text(parent=weight_column, label="Max Weight", align="left")
max_weight_field = cmds.floatField(
    parent=weight_column, value=1.0, minValue=0.0, maxValue=1.0, precision=2
)
cmds.button(
    parent=weights_section, label="Preview Area", height=24,
    command=lambda *args: run_gui_action(preview_weight_area, "Preview area selected.", *args)
)
cmds.button(
    parent=weights_section, label="Add Influence + Initial Weights", height=32,
    backgroundColor=(0.26, 0.38, 0.48),
    command=lambda *args: run_gui_action(
        add_influence_initial_weights, "Initial weights applied.", *args
    )
)

cmds.button(
    parent=body, label="Reset Control Settings", height=24,
    command=lambda *args: run_gui_action(reset_fields, "Control settings reset.", *args)
)
status_line = cmds.text(parent=body, label="Ready", align="left", height=20)
select_control_color("Yellow")
update_name_preview()
cmds.showWindow(window)
