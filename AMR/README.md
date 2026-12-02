# AMR: Autonomous Mobile Robots lab (BMHA314E)

The lab manual and record for the Autonomous Mobile Robots course, School of Mechanical Engineering, with **all the
code** for every experiment and step-by-step instructions to run each one yourself.

**The document:** [`AMR_Lab_Manual.docx`](AMR_Lab_Manual.docx) (Word) · [`AMR_Lab_Manual.pdf`](AMR_Lab_Manual.pdf) (PDF).
It is built from the folders below, so the folders and the document always say the same thing.

## Experiments

Each folder is self-contained: `README.md` is the experiment's pages in the manual (aim, principle, materials,
procedure, result, **run it yourself**, troubleshooting, viva), `images/` holds its pictures, and its code sits next to it.

| No. | Experiment | Runs on | Code in the folder |
|---|---|---|---|
| 1 | [Workspace setup and Turtlesim](01-workspace-turtlesim/) | PC | – (`ros2` commands) |
| 2 | [Controlling BeetleBot motion, RViz2](02-beetlebot-motion/) | Robot (SSH) + PC | – (`ros2` commands) |
| 3 | [Square path navigation of BeetleBot](03-square-path/) | Robot (SSH) | `square_path.sh`, `square_path_as_recorded.sh` |
| 4 | [LiDAR obstacle avoidance of BeetleBot](04-obstacle-avoidance/) | Robot (SSH) | `obstacle_avoidance.py` (+ v2), `setup.py` entry point |
| 5 | [Colour detection and tracking with BeetleBot](05-colour-detection/) | Robot (SSH) | `color_detection/` ROS 2 package |
| 6 | [IR line following, 4WD Arduino car](06-line-following/) | Arduino IDE | `Line_tracking_car/` sketch |
| 7 | [Line following with ultrasonic obstacle avoidance](07-line-follow-obstacle-avoidance/) | Arduino IDE | record sketch + PID version + hardware test |
| 8 | [TurtleBot3 in Gazebo: SLAM and Nav2](08-turtlebot3-gazebo-nav2/) | PC (Gazebo) | `commands.sh` |
| 9 | [Mobile manipulator pick-and-place in Gazebo](09-mobile-manipulator-pick-place/) | PC (Gazebo) | `amr_pick_place/` ROS 2 package |
| 10 | [Acrux multi-waypoint navigation (Nav2)](10-acrux-waypoint-mission/) | Laptop + Acrux | own repo: [SMARTS-LAB/acrux-waypoint](https://github.com/SMARTS-LAB/acrux-waypoint) |
| 11 | [Mechatronics calculations *(additional)*](11-robot-calculator/) | Any PC (Python) | `robot_calc/` (with tests) |
| 12 | [Beetle Patrol *(additional)*](12-beetle-patrol/) | Laptop + BeetleBot | own repo: [SMARTS-LAB/beetle_patrol](https://github.com/SMARTS-LAB/beetle_patrol) |

Start with [`00-front-matter/`](00-front-matter/): the two machines (PC and robot), safety rules, values to confirm on
the day, and common failures.

## Using it

```bash
git clone https://github.com/SMARTS-LAB/LAB-MANUAL.git
cd LAB-MANUAL/AMR
```

Open an experiment folder and follow **Run it yourself** in its `README.md`. Every command says whether it runs
on the **PC** or on the **robot** (over SSH). ROS 2 versions: PC Ubuntu 22.04 + **Humble**, BeetleBot Ubuntu 24.04 + **Jazzy**.

## Rebuilding the document

After changing any `README.md` or image:

```bash
cd AMR
python3 -m venv .venv
source .venv/bin/activate                  # Windows: .venv\Scripts\activate
pip install -r tools/requirements.txt
python tools/build_manual.py --pdf         # writes AMR_Lab_Manual.docx and .pdf
cd tools && pytest                         # tests for the builder
```

The PDF needs Microsoft Word (Windows/macOS, through `docx2pdf`) or LibreOffice (`soffice`, Linux).
Without either, `python tools/build_manual.py` still writes the `.docx`.

## Notes

- Pictures captioned *Simulated* (from the `lyra_sim` emulator) or *Recreated terminal screenshot* were made to
  illustrate steps; all other pictures were captured in the lab.
- The obstacle-avoidance nodes (experiment 4) come from the instructor's handouts, and the line-tracking sketch
  (experiment 6) from the UNO Smart Robot Car kit. The rest is the students' own work, MIT-licensed like this repository.
- Not everything has run on hardware: the PID sketch in experiment 7 is compiled but untested on the car, and
  experiment 10 has run end to end only in Gazebo (see that repository's known issues).
