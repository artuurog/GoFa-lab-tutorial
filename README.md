# ABB GoFa Tutorial

A brief introduction to ABB GoFa programming with RobotStudio, RAPID, Python TCP communication, and EGM.

## Learning outcomes

By the end of this tutorial, students will be able to:

1. Run a GoFa virtual controller in RobotStudio and recognize the main motion references.
2. Program and verify simple `MoveJ` and `MoveL` motion in RAPID.
3. Exchange commands and replies between Python and RAPID over TCP.
4. Run a bounded EGM waypoint trajectory in simulation, then repeat the validated procedure on a real robot under instructor supervision.

## Repository map

```text
SAFETY.md                      Safety rules and real-robot checklist
requirements.txt               Python dependencies (protobuf, for EGM)
RAPID/                         Minimal RAPID motion example
  motion.mod                   RAPID module: MoveJ/MoveL sequence between pre-programmed targets
TCP/                           Minimal TCP waypoint example
  TCP_Waypoints.modx           RAPID module: receives "dx,dy,dz" offsets and reaches each with MoveJ
  tcp_client.py                Python client (standard library only) that sends the waypoints
EGM/                           Minimal EGM waypoint example
  EGM_Waypoints.modx           RAPID module: EGM position guidance
  egm_waypoints.py             Python UDP server that streams the waypoints to the robot
  egm.proto                    EGM protobuf definition
  egm_pb2.py                   Python bindings generated from egm.proto
ForceControl/                  Minimal Force Control example
  FC_Push.modx                 RAPID module: pushes on a surface along tool Z and logs the contact force
```

## Safety boundary

Real-robot use requires the checklist in [SAFETY.md](SAFETY.md), validated targets, reduced speed, and instructor supervision.

## Start here

1. Read [Safety](SAFETY.md).
1. Start with [RAPID/motion.mod](RAPID/motion.mod) in a RobotStudio virtual controller.
1. Continue with the TCP example ([TCP/](TCP/)) and then the EGM example ([EGM/](EGM/)).

## Python environment

Only the EGM example needs a third-party package (`protobuf`, listed in [requirements.txt](requirements.txt)). The TCP client uses the standard library only. To keep the install isolated, create a conda environment from the repository root:

```bash
conda create -n gofa-tutorial python=3.11
conda activate gofa-tutorial
pip install -r requirements.txt
```

Check the install with `python -c "import google.protobuf; print(google.protobuf.__version__)"`. Run `conda activate gofa-tutorial` in every new terminal before running the Python scripts.

To remove the environment later: `conda deactivate`, then `conda env remove -n gofa-tutorial`.

## Running the examples

The robtargets and the `gripper` tooldata in the RAPID modules are placeholders: teach or validate them for your cell before use. In the TCP and EGM examples all waypoints are offsets from the robot pose at start.

### RAPID motion

1. Load `RAPID/motion.mod` on the controller (virtual controller first).
1. Run `main`. The robot goes `home` → `approach` (`MoveJ`), `point_a` → `point_b` (`MoveL`), then back to `approach` and `home`, stopping exactly at each target (`fine` zone).

### TCP

1. Load and start `TCP/TCP_Waypoints.modx` on the controller. It waits for a client.
1. Run `python TCP/tcp_client.py`. For a RobotStudio virtual controller use `python TCP/tcp_client.py --host 127.0.0.1 --port 5000`.

The real controller defaults are `192.168.125.1:1025`.

### EGM

Requires the EGM option and a UdpUc device on the controller (remote port 6510).

1. Activate the conda environment from [Python environment](#python-environment).
1. Run `python EGM/egm_waypoints.py` first.
1. Then start `EGM/EGM_Waypoints.modx` on the controller.

### Force Control

Requires the Force Control option (Force Control Standard) and a configured, calibrated force/torque sensor.

1. Teach `above` a few mm above the surface, with the tool Z axis pointing into it, and check the `fcTool` load data.
1. Load and run `ForceControl/FC_Push.modx`. The robot calibrates the sensor in free space, searches for the surface with a small force (`F_SEARCH`), pushes with `F_PUSH` for `HOLD_TIME`, then retracts.
1. Every sample (time, forces, torques, TCP travel) is written to `HOME:/fc_push.csv`. Mean and max |Fz| are printed on the FlexPendant.

The run aborts and retracts if |Fz| exceeds `F_MAX`, the TCP travels more than `MAX_TRAVEL`, or no contact is found within `SEARCH_TIMEOUT`.

## RobotStudio stations

A simple RobotStudio environment station can be found [here](https://github.com/artuurog/ABB_GoFa_socket/tree/main/envs) (.rsstn file)

## Additional resources

1. ABB RAPID manual [PDF](https://library.e.abb.com/public/b227fcd260204c4dbeb8a58f8002fe64/Rapid_instructions.pdf)
1. ABB EGM manual [PDF](https://library.e.abb.com/public/e7938c068b3742a7aead2dc6cbf64cd7/3HAC073318%20AM%20Externally%20Guided%20Motion%20OmniCore-en.pdf?x-sign=RTIyDIT44nlpAGKgL46AN1cKX7GScwgevIho0H2oGCTViphMVDm%2FAPfWDWrpxLoP)
