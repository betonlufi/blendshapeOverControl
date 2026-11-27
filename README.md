# Blendshape Follow Control

### Additional joint-based controls for blendshape-driven characters in Autodesk Maya

**Version:** 0.3  
**Availability:** Free to download

## Overview

Blendshape Follow Control is a lightweight rigging utility for Autodesk Maya that allows artists to add additional controllers and joints to existing skinned meshes with blendshape-driven deformation.

The tool is designed to extend existing character rigs without requiring artists to unbind skin weights, rebuild blendshapes, or reconstruct the original rig.

Additional controls follow the deformation of the selected mesh, allowing artists to introduce secondary deformation and more precise animation control.

## Key Features

- Non-destructive rig extension workflow
- Support for existing skinClusters and blendshapes
- Vertex-based controller placement
- Automatic joint and controller hierarchy creation
- Blendshape-driven controller positioning
- Custom controller shapes and colors
- Global controller scale adjustment
- Adjustable initial skin influence weights
- Mirror X support for symmetrical setups
- Automatic addition of new skin influences
- Quick iteration using Reset Control Settings

## Video Demonstration

[![Blendshape Follow Control Video Demonstration](https://img.youtube.com/vi/stWJXigeD5E/0.jpg)](https://youtu.be/stWJXigeD5E)

[Watch the demonstration on YouTube](https://youtu.be/stWJXigeD5E)

## Download

[Download bsFollow_v03.py](https://github.com/betonlufi/blendshapeOverControl/raw/refs/heads/main/bsFollow_v03.py)

## Compatibility

- Autodesk Maya
- Python 3
- Windows installation workflow

Compatibility with individual Maya versions and other operating systems may vary.

## Installation

1. Download `bsFollow_v03.py` from this repository.
2. Copy the Python file into your Maya user scripts directory.

The default location on Windows is typically:

```text
Documents/maya/<version>/scripts/
```

Replace `<version>` with your installed Maya version.

3. Open Autodesk Maya.
4. Open the Script Editor and select the Python tab.
5. Run the following code:

```python
import importlib
import bsFollow_v03
importlib.reload(bsFollow_v03)
```

## Creating a Shelf Button

For quick access to the tool:

1. Select the launcher code in the Python Script Editor.
2. Drag the selected code onto your custom Maya shelf using the middle mouse button.
3. Use the newly created shelf button to launch the tool.

## Getting Started

1. Select a vertex on the target mesh.
2. Assign the appropriate head joint.
3. Configure the controller name, shape, color, and scale.
4. Enable Mirror X if a symmetrical setup is required.
5. Build the controller and joint setup.
6. Configure and add the initial skin influence weights.
7. Refine the deformation using Maya's skin weight painting tools.

Use Reset Control Settings to prepare the tool for creating additional controllers.

For a complete workflow demonstration, see the video above.

## Use Cases

- Additional facial animation controls
- Localized deformation adjustments
- Secondary deformation on blendshape-driven characters
- Extending existing character rigs
- Adding joint-based animation controls without rebuilding the original setup

## Important

Always save a backup of your scene before modifying an existing character rig.

Test the tool in a disposable scene before integrating it into a production workflow.

## Author

**Zoltan Vass**  
Character TD | Technical Artist | Maya Tools Developer

- [GitHub Profile](https://github.com/betonlufi)
- [LinkedIn](https://www.linkedin.com/in/zoli-vass-aaa9913a/)
- [Professional Showreel](https://youtu.be/Hp-Coxo68zo)
