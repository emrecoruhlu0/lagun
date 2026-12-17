# Simulation Settings
WIDTH = 60
HEIGHT = 60
FPS = 60
USE_GPU = True # Enabled for high population performance
DT = 0.8 # Increased for faster/smoother perceived time flow
MAZE_BLOCK_SIZE = 4.0 # Size of each maze cell (Walls will be this thick)

# Simulation
GENERATIONS = 50
STEPS_PER_GEN = 1500
POPULATION_PREDATORS = 5
POPULATION_PREY = 10

# Agents Physics
MAX_SPEED_PREDATOR = 0.85 
MAX_SPEED_PREY = 2.0    
MAX_TURN_RATE = 1.0 # Reduced from 2.0 for less twitchy movement
FRICTION = 0.1 # Added friction to stop indefinite sliding

# Energy System
ENERGY_START = 100.0
ENERGY_MAX = 300.0
BASE_COST_PREY = 0.01
BASE_COST_PREDATOR = 0.05  # Higher metabolic cost for predators
MOVE_COST_PREY = 0.2  # cost multiplier for movement (speed^2)
MOVE_COST_PREDATOR = 0.3  # Higher movement cost for predators (heavier?)

# Interaction
CATCH_RADIUS = 1.5
VIEW_RADIUS = 30.0
KILL_REWARD = 1.0        # Added to fitness (count)
ENERGY_GAIN_ON_KILL = 50.0
SURVIVE_REWARD = 1.0     # Added to fitness per step
CAUGHT_PENALTY = 100.0     # Penalty per catch

# Plants
PLANT_POPULATION_START = 40
PLANT_MAX_POPULATION = 2000 # Virtually unlimited
PLANT_ENERGY_VALUE = 15.0
PLANT_SPAWN_RATE = 0.2 # Increased spawn rate slightly for larger world 
PLANT_SPREAD_RATE = 0.15

# Sensors (Raycasting)
# Distinct traits
NUM_RAYS_PREY = 10    # Higher density for Prey
NUM_RAYS_PREDATOR = 3 # Narrow focus for Predator

FOV_PREY = 180        # Wide angle
FOV_PREDATOR = 60     # Narrow focus

RAY_LENGTH_PREY = 2  # Increased range (was 10=Blind)
RAY_LENGTH_PREDATOR = 5

# Continuous Evolution & Reproduction
REPRODUCE_ENERGY_THRESHOLD_PREY = 150.0 
REPRODUCE_ENERGY_THRESHOLD_PREDATOR = 175.0
BIRTH_COST_PREY = 75.0
BIRTH_COST_PREDATOR = 170.0 # Higher reproductive cost for predators 
MAX_POPULATION_CAP = 1000 

# Traits (Evolvable)
BASE_LIFESPAN_PREY = 3000      # 2x of Predator
BASE_LIFESPAN_PREDATOR = 1500  # Stressed lifespan
MUTATION_RATE_TRAIT = 0.2 
MUTATION_AMOUNT_TRAIT = 0.1

# Brain (NEAT-lite)
# Inputs: Each ray gives (Distance, Type).
# Type: 0=Empty, 1=Wall(if valid), 2=Plant, 3=Prey, 4=Predator
# Rays * 2 inputs + Speed + Energy 
# + Smell (1) + Sound (1) = +2 Inputs
# INPUT_SIZE is now dynamic per agent type!
# Prey: (10 * 2) + 2 + 2 = 24
# Pred: (5 * 2) + 2 + 2 = 14
INPUT_SIZE = 0 # Placeholder, calculated in Agent init
OUTPUT_SIZE_PREY = 5      # turn, throttle, JUMP, pheromone, sound
OUTPUT_SIZE_PREDATOR = 5  # turn, throttle, JUMP, pheromone, sound

# Abilities
JUMP_COST = 50.0 
JUMP_SPEED_BOOST = 2.0 

# Pheromones (Smell)
PHEROMONE_GRID_SCALE = 90 # 1 Grid Cell = 20 pixels
PHEROMONE_DECAY_RATE = 0.98 # Retains 98% per frame (slow decay)
PHEROMONE_INTENSITY = 1.0 # Amount deposited per frame if output > 0.5
SMELL_SENSITIVITY = 1.0 # Multiplier for input

# Communication (Sound)
SOUND_RANGE = 45.0 # Slightly further than VIEW_RADIUS (30.0)
SOUND_COST = 15.0 # Energy cost to emit sound
SOUND_THRESHOLD = 0.5 # Output > 0.5 triggers sound

# Structural Mutation Rates (Probabilities)
MUTATE_ADD_NODE = 0.2 # Increased to encourage hidden layers
MUTATE_REMOVE_NODE = 0.05
MUTATE_ADD_CONN = 0.3 # Encourage complexity
MUTATE_REMOVE_CONN = 0.1
MUTATE_WEIGHT = 0.8 # Chance to change weights
MUTATE_WEIGHT_STRENGTH = 0.5

# Evolution
MUTATION_RATE = 0.1
MUTATION_SIGMA = 0.2
ELITISM_PCT = 0.1
