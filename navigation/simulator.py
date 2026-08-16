import time

from navigation.map import GRID
from navigation.map import ROBOT_START
from navigation.map import WASTE_LOCATION

from navigation.robot import Robot
from navigation.astar import astar


robot = Robot(ROBOT_START)

print("\nCalculating shortest path...\n")

path = astar(
    GRID,
    ROBOT_START,
    WASTE_LOCATION
)

print("Path Found:\n")
print(path)

print("\nRobot Starting...\n")

for step in path:

    robot.move(step)

    time.sleep(0.5)

print("\nRobot reached the waste successfully!")