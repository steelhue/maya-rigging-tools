import json
import os
import maya.cmds as cmds

CURVE_LIBRARY = 'C:\\Users\\mohit\\Documents\\maya\\scripts\\curves'

def save_curve():
    '''
        Select the curve to export to the library
    '''
    for each in cmds.ls(sl=1):
        curve_info = {}
        positions = []
        
        for cv in cmds.ls(f'{each}.cv[*]', fl=True):
            positions.append(cmds.xform(cv, q=True, ws=True, t=True))
            
        crv_shape = cmds.listRelatives(each, shapes=True)[0]
        degree = cmds.getAttr(f'{crv_shape}.degree')
        form = cmds.getAttr(f'{each}.form')
        
        curve_info['degree'] = degree
        curve_info['positions'] = positions
        curve_info['form'] = form
        
        with open(f'{CURVE_LIBRARY}\\{each}.json', 'w') as file:
            json.dump(curve_info, file)


def create_curve(shape=""):
    '''
        Creates curve
    '''
    path = os.path.join(CURVE_LIBRARY, f'{shape}.json')
    try:
        with open(path, 'r') as file:
            data = json.load(file)
    except (IOError, ValueError) as e:
        cmds.warning(f'Could not load curve "{shape}": {e}')
        return None

    return cmds.curve(d=data['degree'], p=data['positions'], n=f'{shape}')