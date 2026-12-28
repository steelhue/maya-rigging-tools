# Maya Rigging Tools

A small Maya window for common joint, control curve and renaming tasks.

## Files

| File | Purpose |
| --- | --- |
| `tools_window.py` | The window |
| `tools.py` | The rigging tools |
| `curves.py` | Saves curves to the shape library and creates them from it |
| `*.json` | Library shapes (`circle`, `square`, `single_arrow`, `wing_arrow`) |

## Requirements

Maya with Python 3 (Maya 2022 or later).

## Installation

1. Copy the three `.py` files into your Maya scripts folder, such as `Documents\maya\scripts`.
2. Copy the `.json` shapes into a `curves` folder inside it.
3. Set `CURVE_LIBRARY` near the top of `curves.py` to that folder's path. It currently points to `C:\Users\mohit\Documents\maya\scripts\curves`.
4. Restart Maya.

## Usage

Run this in a Python tab of the Script Editor:

```python
import tools_window
tools_window.show()
```

Select your objects, choose an **Operation**, fill in any inputs and click **Run**. To make a shelf button, save those two lines to the shelf as a Python script.

## Operations

| Operation | Select | What it does |
| --- | --- | --- |
| Name Joints | Joints, in order | Renames to `name_01_JNT` |
| Rename Objects | Objects, in order | Renames to `name_01_suffix` |
| Make FK Controls | Joints | Adds a `_ZERO` parent, renames `_JNT` to `_CON` and adds the chosen curve shape |
| Create Curve | Nothing | Creates the chosen shape |
| Save Curve to Library | Curves | Saves each as `<object name>.json` |
| Scale Curve Shapes | Curves | Scales their CVs by the multiplier |
| Mirror Curve Shapes | `L_` curves | Copies each shape to its `R_` partner, mirrored in world X |
| Joint per Vertex | Vertices | Creates a joint at each one |
| Curve from Joints | Two or more joints, in order | Draws a curve through their positions as CVs |
| Set Joint Draw Style | Joints | Sets Bone, Multi-child as Box or None |

**Circle normal** applies only to Make FK Controls with the `circle` shape.

## Notes

- Saving a curve overwrites any library file with the same name.
- Mirroring needs both curves to exist with the same number of CVs.
- Make FK Controls expects joint names containing `_JNT`.
- Curve from Joints places the CVs on the joints, so a curved line may not pass through every joint.

## Adding a shape

Draw a curve, give it the name you want, select it and run **Save Curve to Library**. Then switch to another operation and back, or reopen the window, to refresh the shape list.