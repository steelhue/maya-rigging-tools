"""Maya window for tools.py. Run: import tools_window; tools_window.show()"""
import os
import maya.cmds as cmds
import curves
import tools

WINDOW = 'riggingToolsWindow'


def _shape_names():
    names = []
    if os.path.isdir(curves.CURVE_LIBRARY):
        names = sorted(f[:-5] for f in os.listdir(curves.CURVE_LIBRARY) if f.endswith('.json'))
    return ['circle'] + [n for n in names if n != 'circle']


def _text(label):
    return cmds.textFieldGrp(label=label, columnWidth2=(90, 200))


def _value(field):
    return cmds.textFieldGrp(field, q=True, text=True).strip()


def _shape_menu():
    menu = cmds.optionMenu(label='Shape')
    for name in _shape_names():
        cmds.menuItem(label=name)
    return menu


def _selected(menu):
    return cmds.optionMenu(menu, q=True, value=True)


# Each builder creates its own inputs and returns the function that Run calls.
def _name_joints_ui():
    name = _text('Name')
    return lambda: tools.name_joints(_value(name))


def _rename_ui():
    name, suffix = _text('Name'), _text('Suffix')
    return lambda: tools.rename_objects(_value(name), _value(suffix))


def _fk_ui():
    shape = _shape_menu()
    normal = cmds.floatFieldGrp(label='Circle normal', numberOfFields=3,
                                value1=1, value2=0, value3=0)

    def run():
        x, y, z = cmds.floatFieldGrp(normal, q=True, value=True)[:3]
        tools.make_fk_cons(_selected(shape), x, y, z)
    return run


def _create_curve_ui():
    shape = _shape_menu()

    def run():
        if _selected(shape) == 'circle' and not os.path.isfile(
                os.path.join(curves.CURVE_LIBRARY, 'circle.json')):
            cmds.circle(ch=False, nr=[0, 1, 0])
        else:
            curves.create_curve(_selected(shape))
    return run


def _scale_ui():
    mult = cmds.floatFieldGrp(label='Multiplier', value1=1.0)

    def run():
        value = cmds.floatFieldGrp(mult, q=True, value1=True)
        if value == 0:
            cmds.warning('Multiplier cannot be 0.')
            return
        tools.scale_shapes(value)
    return run


def _draw_style_ui():
    menu = cmds.optionMenu(label='Draw style')
    for label in ('Bone', 'Multi-child as Box', 'None'):
        cmds.menuItem(label=label)
    return lambda: tools.set_draw_style(cmds.optionMenu(menu, q=True, select=True) - 1)


def _simple(func):
    return lambda: func


# label: (hint, builder)
OPERATIONS = {
    'Name Joints': ('Select joints in order.', _name_joints_ui),
    'Rename Objects': ('Select objects in order.', _rename_ui),
    'Make FK Controls': ('Select joints.', _fk_ui),
    'Create Curve': ('Creates a library shape.', _create_curve_ui),
    'Save Curve to Library': ('Select curves. Same names are overwritten.',
                              _simple(curves.save_curve)),
    'Scale Curve Shapes': ('Select curves.', _scale_ui),
    'Mirror Curve Shapes': ('Select L_ curves.', _simple(tools.mirror_shapes)),
    'Joint per Vertex': ('Select vertices.', _simple(tools.joints_per_vert)),
    'Curve from Joints': ('Select joints in order.', _simple(tools.make_curve_from_joints)),
    'Set Joint Draw Style': ('Select joints.', _draw_style_ui),
}


def show():
    if cmds.window(WINDOW, exists=True):
        cmds.deleteUI(WINDOW)

    cmds.window(WINDOW, title='Rigging Tools', widthHeight=(380, 220))
    cmds.columnLayout(adjustableColumn=True, rowSpacing=8, columnAttach=('both', 10))
    operation = cmds.optionMenu(label='Operation')
    for label in OPERATIONS:
        cmds.menuItem(label=label)
    cmds.separator(style='in')
    hint = cmds.text(label='', align='left')
    options = cmds.columnLayout(adjustableColumn=True, rowSpacing=6)
    cmds.setParent('..')

    action = {}

    def rebuild(*_):
        for child in cmds.columnLayout(options, q=True, childArray=True) or []:
            cmds.deleteUI(child)
        text, builder = OPERATIONS[cmds.optionMenu(operation, q=True, value=True)]
        cmds.text(hint, e=True, label=text)
        cmds.setParent(options)
        action['run'] = builder()
        cmds.setParent('..')

    def run(*_):
        cmds.undoInfo(openChunk=True)  # one Ctrl+Z undoes the whole operation
        try:
            action['run']()
        finally:
            cmds.undoInfo(closeChunk=True)

    cmds.optionMenu(operation, e=True, changeCommand=rebuild)
    cmds.button(label='Run', height=32, command=run)
    rebuild()
    cmds.showWindow(WINDOW)