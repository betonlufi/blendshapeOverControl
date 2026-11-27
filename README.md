# Blendshape Follow Control for Autodesk Maya

Blendshape Follow Control is a free, lightweight rigging utility for Autodesk Maya that allows you to easily add extra controllers and joints to a skinned mesh—even after blendshapes are already applied.

No need to tear down your existing rig, unbind skin weights, or redo your blendshapes. Simply pick a vertex, customize your controller shape and color, mirror if needed, and paint the influence weights.

## 🎥 Video Walkthrough
Watch the short demo on YouTube: [Insert your YouTube link here]

## ✨ Key Features
* **Non-Destructive Workflow:** Add new controls to meshes with active skinClusters and blendshapes.
* **Custom Controls:** Choose from different controller shapes and assign custom colors.
* **Influence Pre-setting:** Adjust the initial influence weight before adding it to the mesh.
* **Symmetry Support:** Built-in `Mirror` option for quick symmetrical setups.
* **Fast Iteration:** Use `Reset Control Settings` to quickly add multiple controllers in a row.

## 🚀 Installation & Usage

1. Download `toolName.py` from this repository.
2. Copy the file into your Maya scripts directory:
   ```text
   C:\Users\YOUR_USERNAME\Documents\maya\ver nr.\scripts\bsFollow_v03.py
   ```
   *(Note: Replace `YOUR_USERNAME` with your Windows user name, or use your respective Maya version folder).*
3. Open **Autodesk Maya** and launch the **Script Editor**.
4. In a **Python** tab, paste and run the following code:
   ```python
  import importlib
  import bsFollow_v03
  importlib.reload(bsFollow_v03)
   ```
5. *(Optional)* Highlight the code in the Script Editor and drag it to your custom **Shelf** using the middle mouse button to create a quick-launch button.
