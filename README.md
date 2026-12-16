# Santa Express · ROS 2 Jazzy Christmas workshop

[**Open the workshop**](https://karthikeshjg.github.io/christmas-santa-gazebo-simulation-ros2-jazzy-2026/) · [Watch the 24-second flight](docs/media/flight.mp4) · [Explore all 12 screenshots](https://karthikeshjg.github.io/christmas-santa-gazebo-simulation-ros2-jazzy-2026/#gallery) · [Jump to setup](#start-here)

[![Santa flying over a snowy street with two reindeer and a gold-trimmed sleigh](docs/media/sleigh.jpg)](https://karthikeshjg.github.io/christmas-santa-gazebo-simulation-ros2-jazzy-2026/#gallery)

Fly through the village, turn above the rooftops and press **Space** to deliver a gift. Follow the parcel from Santa’s glove to the road to see where the animation ends and Gazebo physics takes over.

## From the flight deck

<table>
  <tr>
    <td width="50%"><a href="docs/media/pilot-view.jpg"><img src="docs/media/pilot-view.jpg" alt="Look between the reins towards the crosswalk and the lamp posts lining the boulevard." width="100%"></a><br><strong>From Santa’s seat</strong></td>
    <td width="50%"><a href="docs/media/overhead.jpg"><img src="docs/media/overhead.jpg" alt="At 12.5 metres the street plan comes into view. Look for the parcel beside the yellow centre line." width="100%"></a><br><strong>Above the crossing</strong></td>
  </tr>
  <tr>
    <td width="50%"><a href="docs/media/formation.jpg"><img src="docs/media/formation.jpg" alt="From ahead of the team, you can see the two reindeer at different points in their stride." width="100%"></a><br><strong>Leading the sleigh</strong></td>
    <td width="50%"><a href="docs/media/profile.jpg"><img src="docs/media/profile.jpg" alt="The sleigh climbs above the roofline on the village tour. The runners and reins are easiest to see in profile." width="100%"></a><br><strong>High over the houses</strong></td>
  </tr>
</table>

## One delivery, three moments

<table>
  <tr>
    <td width="33%"><a href="docs/media/greeting.jpg"><img src="docs/media/greeting.jpg" alt="Santa lifts his glove before the gift appears. The forearm turns around a pivot at the elbow." width="100%"></a><br><strong>A wave over the square</strong></td>
    <td width="33%"><a href="docs/media/handoff.jpg"><img src="docs/media/handoff.jpg" alt="The lavender box follows the glove. At 1.84 seconds Gazebo creates a matching parcel at the release point." width="100%"></a><br><strong>A gift in hand</strong></td>
    <td width="33%"><a href="docs/media/landed.jpg"><img src="docs/media/landed.jpg" alt="The box has landed on the road. Its centre comes to rest about 18 centimetres above the surface." width="100%"></a><br><strong>Touchdown</strong></td>
  </tr>
</table>

The plugin moves Santa’s forearm and selects one of five wrapping colours. At 1.84 seconds it releases a matching 0.5 kg parcel. Gazebo handles the fall and landing.

## Start here

Clone the project and open `docs/index.html` in a browser. Keep the neighbouring `media/` folder. The workshop starts with WSL 2 and Ubuntu 24.04, then covers Jazzy, Gazebo Harmonic, package creation, mesh placement, teleoperation, feedback control and testing. Blender is optional.

**On Windows before class**, use WSL 2 with Ubuntu 24.04. Update the graphics driver in Windows and run `wsl --update` in PowerShell. Keep the display driver on the Windows side. See [NVIDIA’s WSL guide](https://docs.nvidia.com/cuda/wsl-user-guide/index.html) and the [graphics checklist](#check-your-graphics).

With ROS 2 Jazzy installed in Ubuntu 24.04, run

```bash
sudo apt update
sudo apt install -y git ros-jazzy-ros-base ros-jazzy-ros-gz-sim ros-jazzy-ros-gz-bridge python3-colcon-common-extensions build-essential cmake python3-tk pulseaudio-utils mesa-utils libgl1-mesa-dri
source /opt/ros/jazzy/setup.bash
mkdir -p ~/santa_ws/src
cd ~/santa_ws/src
git clone https://github.com/KarthikeshJG/christmas-santa-gazebo-simulation-ros2-jazzy-2026.git santa_express
cd ~/santa_ws
colcon build --packages-select santa_express --cmake-args -DCMAKE_BUILD_TYPE=Release
source install/setup.bash
python3 src/santa_express/tests/check.py
ros2 run santa_express fly --check-gpu
ros2 run santa_express fly
```

In future terminals, source both setup files, then run `ros2 run santa_express fly`. Close the flight deck to end a session.

## Check your graphics

In a sourced Ubuntu terminal, `ros2 run santa_express fly --check-gpu` tests OpenGL without starting a world. The launcher checks WSLg’s D3D12 adapter in a separate process. It prefers NVIDIA when available and uses OGRE 1 on WSL to limit memory growth during long flights. Native Linux keeps OGRE 2. These settings apply only to this launch.

| What you see | What to do |
| --- | --- |
| `OpenGL probe: D3D12 (NVIDIA GeForce RTX 3060 Laptop GPU)` | The check passed on an RTX 3060. Other GPU names are valid. Launch and look for the same GPU in the **Gazebo (ogre)** line. |
| `llvmpipe` or `Graphics mode: software` | The CPU is drawing the scene. You can still fly. Reduce the window size if needed. |
| `No DISPLAY` | Check that `wsl --list --verbose` shows version 2 in PowerShell and follow [Microsoft’s WSLg setup](https://learn.microsoft.com/en-us/windows/wsl/tutorials/gui-apps). |
| `glxinfo` missing | Run `sudo apt install mesa-utils libgl1-mesa-dri` in Ubuntu. |

**On a laptop with two GPUs**, use this check to confirm that WSL can select NVIDIA. The command fails if the probe finds a different GPU.

```bash
ros2 run santa_express fly --renderer nvidia --check-gpu
```

For class, use the default `ros2 run santa_express fly`. If the GPU probe fails, the launcher tries CPU rendering. If the accelerated GUI exits with an error, the launcher retries the GUI once on the CPU while the server keeps the world running. If the window stays black or freezes, close the flight deck or press Ctrl+C before starting the CPU version.

```bash
ros2 run santa_express fly --renderer software
```

**Already cloned an earlier version?** Save local edits first. From a fresh Ubuntu terminal, update the checkout and rebuild the installed launcher.

```bash
source /opt/ros/jazzy/setup.bash
cd ~/santa_ws
git -C src/santa_express pull --ff-only
colcon build --packages-select santa_express --cmake-args -DCMAKE_BUILD_TYPE=Release
source install/setup.bash
ros2 run santa_express fly --check-gpu
```

See [WSLg GPU selection](https://github.com/microsoft/wslg/wiki/GPU-selection-in-WSLg), [Gazebo rendering help](https://gazebosim.org/docs/harmonic/troubleshooting/) and the [workshop troubleshooting steps](https://karthikeshjg.github.io/christmas-santa-gazebo-simulation-ros2-jazzy-2026/#fix).

## Find the controls

<table>
<tr>
<td width="70%"><a href="docs/media/gazebo-tools.png"><img src="docs/media/gazebo-tools.png" alt="Gazebo simulation window with the entity tree and playback controls"></a></td>
<td width="30%"><a href="docs/media/panel-live.png"><img src="docs/media/panel-live.png" alt="Live ROS 2 flight deck showing altitude and a confirmed gift"></a></td>
</tr>
<tr><td><strong>Gazebo</strong> · Select Santa, Wave or FlightCore in the Entity Tree to inspect the moving parts.</td><td><strong>Flight deck</strong> · Focus this window to fly.</td></tr>
</table>

| Flight deck key | Action |
| --- | --- |
| W / S | Forward / back |
| A / D | Turn left / right |
| Up / down | Climb / descend |
| Space | Wave and give a gift |
| H / X | Home / hover |
| T / F / B | Tour / switch camera / bells |

Focus the panel for keyboard input. Hold directions and release to brake. Manual altitude is limited to 1.65–30 m with a minimum target of 10.5 m outside the central strip. Only the floor and gifts have collision geometry. Props and character segments are visuals.

## Change the scene

<table>
  <tr>
    <td width="50%"><a href="docs/media/town-plan.jpg"><img src="docs/media/town-plan.jpg" alt="Three long roads and two cross streets frame the houses. The decorated tree marks the village square." width="100%"></a><br><strong>The village from above</strong></td>
    <td width="50%"><a href="docs/media/harness.jpg"><img src="docs/media/harness.jpg" alt="A street-level view of the red harnesses, gold bells and carved sleigh." width="100%"></a><br><strong>Bells and antlers</strong></td>
  </tr>
</table>

One view shows how the roads and buildings line up. The other shows the reindeer, harnesses and sleigh from street level. Click any screenshot for a closer look.

Edit `worlds/layout.json`, then run `python3 tools/layout.py` from the repository root. The fields are OBJ stem, X, Y, Z, uniform scale and yaw in radians. Add exported meshes, materials and textures together inside a subfolder of `models/`. Use unique OBJ stems. Build the package again before relaunching.

## Check the simulation

Run `python3 src/santa_express/tests/graphics.py` from the workspace root to test adapter selection and failure handling with simulated probe results. From the sourced workspace root run `bash src/santa_express/tests/smoke.sh` for a separate headless run. The flight deck defaults to ROS domain 24, local discovery and Gazebo partition polar_express. The smoke test uses domain 87 and its own partition.

Source code is MIT licensed as declared in package.xml. See [ASSETS.md](ASSETS.md) for art credits.

[Workshop video and interactive lessons](https://karthikeshjg.github.io/christmas-santa-gazebo-simulation-ros2-jazzy-2026/) · [Asset credits](ASSETS.md)
