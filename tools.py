import maya.cmds as cmds
import curves

def hello():
    print("hello")

def name_joints(name=None):
    joints = cmds.ls(sl=True)
    for i in range(len(joints)):
        number = str(i + 1).zfill(2)
        newName = f'{name}_{number}_JNT'
        cmds.rename(joints[i], newName)


def rename_objects(name=None, suffix=None):
    objects = cmds.ls(sl=1, flatten=True)
    for i in range(len(objects)):
        number = str(i + 1).zfill(2)
        newName = f'{name}_{number}_{suffix}'
        cmds.rename(objects[i], newName)


# def make_fk_cons(shape_name=""):

#     joints = cmds.ls(sl=True)

#     for joint in joints:

#         if(shape_name.lower() == 'circle'):
#             curve = cmds.circle(ch=False, nr=[1, 0, 0])[0]
#         else:
#             curve = curves.create_curve(shape=shape_name)
#             if not curve:
#                 continue

#         shape = cmds.listRelatives(curve, s=True)

#         dup = cmds.duplicate(joint, po=True, n=joint.replace('_JNT', '_ZERO'))
#         con = cmds.rename(joint, joint.replace('_JNT', '_CON'))
#         cmds.parent(con, dup[0])

#         # add shape
#         cmds.parent(shape, con, add=True, s=True)
#         cmds.delete(curve)


def make_fk_cons(shape_name="", x=0, y=0, z=0):

    joints = cmds.ls(sl=True, type='joint')
    if not joints:
        cmds.warning("Select at least one joint.")
        return

    # UUIDs stay valid after renaming/reparenting
    uuids = [cmds.ls(j, uuid=True)[0] for j in joints]

    for uid in uuids:
        joint = cmds.ls(uid, long=True)[0]       # full path, unambiguous
        name = joint.split('|')[-1]              # short name only, no parents

        if shape_name.lower() == 'circle':
            curve = cmds.circle(ch=False, nr=[x, y, z])[0]
        else:
            curve = curves.create_curve(shape=shape_name)
            if not curve:
                continue

        try:
            shape = cmds.listRelatives(curve, s=True)

            dup = cmds.duplicate(joint, po=True, n=name.replace('_JNT', '_ZERO'))
            cmds.rename(joint, name.replace('_JNT', '_CON'))
            con = cmds.ls(uid, long=True)[0]     # re-resolve after rename
            cmds.parent(con, dup[0])

            # add shape
            con = cmds.ls(uid, long=True)[0]     # re-resolve after reparent
            cmds.parent(shape, con, add=True, s=True)
        except RuntimeError as e:
            cmds.warning(f'Failed on {name}: {e}')
        finally:
            if cmds.objExists(curve):
                cmds.delete(curve)               # always clean up the temp curve


def test():
    curves.create_curve(shape="wing_arrow")


def scale_shapes(mult=0):
    for shape in cmds.ls(sl=True):
        cmds.scale(mult, mult, mult, shape + '.cv[*]')


def joints_per_vert():
    verts = cmds.ls(sl=True, flatten=True)
    for v in verts:
        cmds.select(clear=True)
        pos = cmds.xform(v, q=True, ws=True, t=True)
        cmds.joint(p=pos)


def make_curve_from_joints():
    positions = []
    for e in cmds.ls(sl=1):
        positions.append(cmds.xform(e, q=True, ws=True, t=True))

    cmds.curve(p=positions)


def mirror_shapes():
    for e in cmds.ls(sl=True):
        mirror = e.replace('L_', 'R_')
        if mirror == e or not cmds.objExists(mirror):
            cmds.warning(f'No R_ partner for {e}')
            continue
        count = len(cmds.ls(f'{e}.cv[*]', flatten=True))
        if count != len(cmds.ls(f'{mirror}.cv[*]', flatten=True)):
            cmds.warning(f'CV counts differ: {e} and {mirror}')
            continue
        for i in range(count):
            x, y, z = cmds.xform(f'{e}.cv[{i}]', q=True, ws=True, t=True)
            cmds.xform(f'{mirror}.cv[{i}]', ws=True, t=[-x, y, z])


def set_draw_style(style=0):
    joints = cmds.ls(sl=True, flatten=True)
    for joint in joints:
        cmds.setAttr(joint + ".drawStyle", style)