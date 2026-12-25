![How the program looks](./example_img.png)

# Q-Learning Maze Bot

A program where a simulated bot learns to find its way to a goal in randomly generated 8x8 mazes, using Q-learning.

## How to run
Requires Python and `pygame` (or `pygame-ce`):

```
pip install pygame
python maze_q_learning.py
```

On Windows, you can get square window corners by uncommenting the "FORCE SQUARE CORNERS" section. (you will need the ctypes library for this)

## How it works
**The bot can sense:**
- the free space in four directions (up to 4 squares)
- the general direction of the goal
- its last move

Its memory is a Python dictionary, `q`. For each combination of these inputs that it comes across, it keeps a score for each of the 4 moves. After every move, it updates that move's score using the Q-learning formula.

**Rewards:** +20 for reaching the goal, -1 for a normal step, -2 for running into a wall.

Each attempt (episode) allows up to 150 steps. A new random map is generated every 5 episodes. The start and goal positions stay the same.

## Results
| Bot | Average success rate (3 runs) |
|---|---|
| No learning (`alpha = 0`), 2,000 episodes per run | 25.5% |
| Learning (`alpha = 0.2`), episodes 18,100 to 20,000 | 83.9% |

Learning was still on during measurement, with 10% of moves random. The results show that the bot learns behaviour that helps across changing maps.
Here's a graph of the bot's success rate over its first 1,000 episodes:

![Success rate over 1,000 episodes](./successrates.png)

*Success rate over the previous 100 episodes, from a single training run (episode axis on a log scale). It rises from about 46% at episode 100 to 90% at episode 1,000, with some dips along the way. The dashed line shows the no-learning average of about 25%.*
