# Santa Express · ROS 2 Jazzy Christmas workshop

[![Watch the Gazebo flight](docs/media/poster.jpg)](docs/media/flight.mp4)

[Watch the 24-second demo](docs/media/flight.mp4) · [Open the interactive workshop](https://karthikeshjg.github.io/christmas-santa-gazebo-simulation-ros2-jazzy-2026/) · [Asset credits](ASSETS.md)

Fly Santa and two reindeer above a snowy town. Send a ROS 2 command, watch Santa wave and follow a randomly wrapped parcel to the ground. The simulation uses a force-controlled body with articulated visual models and physical parcels.

## Start here

Clone the project and open `docs/index.html` in a browser. Keep the neighbouring `media/` folder. The workshop starts with WSL 2 and Ubuntu 24.04, then covers Jazzy, Gazebo Harmonic, package creation, mesh placement, teleoperation, feedback control and testing. Blender is optional.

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
ros2 run santa_express fly
```

In future terminals, source both setup files, then run `ros2 run santa_express fly`. Close the flight deck to end a session.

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

Edit `worlds/layout.json`, then run `python3 tools/layout.py` from the repository root. The fields are OBJ stem, X, Y, Z, uniform scale and yaw in radians. Add exported meshes, materials and textures together inside a subfolder of `models/`. Use unique OBJ stems. Build the package again before relaunching.

## Check the simulation

From the sourced workspace root run `bash src/santa_express/tests/smoke.sh` for a separate headless run. The flight deck defaults to ROS domain 24, local discovery and Gazebo partition polar_express. The smoke test uses domain 87 and its own partition.

Source code is MIT licensed as declared in package.xml. See [ASSETS.md](ASSETS.md) for art credits.
