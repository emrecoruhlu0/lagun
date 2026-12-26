import numpy as np
import config
from brain import EvolvableBrain

class Plant:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.alive = True

class Agent:
    def __init__(self, agent_id, x, y, angle, agent_type, brain=None, max_age=None, mutation_rate=None):
        self.id = agent_id
        self.type = agent_type # "predator" or "prey"
        self.x = x
        self.y = y
        self.angle = angle # radians
        self.speed = 0.0
        self.energy = config.ENERGY_START
        self.alive = True
        
        self.max_speed = config.MAX_SPEED_PREDATOR if agent_type == 'predator' else config.MAX_SPEED_PREY
        self.fov = config.FOV_PREDATOR if agent_type == 'predator' else config.FOV_PREY
        self.sight = config.RAY_LENGTH_PREDATOR if agent_type == 'predator' else config.RAY_LENGTH_PREY
        self.rays = config.NUM_RAYS_PREDATOR if agent_type == 'predator' else config.NUM_RAYS_PREY
        # New Brain Init
        if brain:
            self.brain = brain
        else:
            # Calculate Input Size based on type
            num_rays = config.NUM_RAYS_PREDATOR if agent_type == 'predator' else config.NUM_RAYS_PREY
            # Optimized Signed Input: 1 per ray (+1 Good, -1 Bad)
            input_size = num_rays + 2 + 2 # Rays + Speed/Energy + Smell/Sound
            
            out_size = config.OUTPUT_SIZE_PREDATOR if agent_type == 'predator' else config.OUTPUT_SIZE_PREY
            self.brain = EvolvableBrain(input_size, out_size)
        
        # Traits
        if max_age:
            self.max_age = max_age
        else:
            self.max_age = config.BASE_LIFESPAN_PREDATOR if agent_type == 'predator' else config.BASE_LIFESPAN_PREY

        # Meta-Evolution
        if mutation_rate:
            self.mutation_rate = mutation_rate
        else:
            self.mutation_rate = config.MUTATION_RATE
            
        # Stats
        self.age = 0
        self.kills = 0
        self.survival_time = 0 
        
    def sense(self, world):
        """
        Gather sensory input using Raycasting.
        Returns: [Dist1, Type1, Dist2, Type2, ..., Speed, Energy]
        """
        ray_data = world.cast_rays(self, self.fov, self.sight, self.rays)
        # Safety: Ensure 1D numpy array
        if not isinstance(ray_data, np.ndarray):
            ray_data = np.array(ray_data)
        if ray_data.ndim == 0:
            ray_data = ray_data.reshape(1)
            
        # 2. Self State
        max_s = self.max_speed
        speed_norm = self.speed / max_s
        energy_norm = self.energy / config.ENERGY_MAX
        
        # 3. Communication Inputs (Smell, Sound)
        smell = world.get_pheromone_level(self.x, self.y) * config.SMELL_SENSITIVITY
        sound = world.get_sound_level(self.x, self.y)
        sound = min(1.0, sound) # Normalize roughly
        
        # Combine
        # inputs = ray_data + [speed, energy, smell, sound]
        inputs = np.concatenate((ray_data, [speed_norm, energy_norm, smell, sound]))
        
        return inputs
        
    # act method remains mostly same, just receiving different size inputs processed by brain
    # act method remains mostly same, just receiving different size inputs processed by brain
    def act(self, inputs, world=None):
        if not self.alive: return
        
        # Determine output index (varies by type)
        # Pred: Turn(0), Throttle(1), Jump(2), Pheromone(3), Sound(4)
        # Prey: Turn(0), Throttle(1), Pheromone(2), Sound(3)
        
        # Brain forward: returns list of output node values
        if getattr(self, 'memory', 0):
            inputs = inputs.copy()
            current = inputs[:self.rays]
            previous = getattr(self, 'visual_trace', current)
            self.visual_trace = self.memory * previous + (1-self.memory) * current
            inputs[:self.rays] = self.visual_trace
        outs = self.brain.forward(inputs)
        turn = outs[0]
        throttle = outs[1]
        if hasattr(self, 'cruise'):
            # Inherited exploratory drive and steering, modulated by learned outputs.
            rays = inputs[:self.rays]
            k = int(np.argmax(np.abs(rays)))
            bearing = (k + .5) * 2 / self.rays - 1
            turn = np.clip(turn + self.steering * bearing * rays[k], -1, 1)
            throttle = np.clip(throttle + self.cruise * (1 - abs(throttle)), -1, 1)
        
        # Handling Extra Outputs (Pheromone & Sound)
        # Unified Schema: [Turn, Throttle, Jump, Pheromone, Sound]
        # Both now have 5 outputs (JUMP enabled for Prey)
        if world:
            ph_idx = 3 
            snd_idx = 4 
            
            if len(outs) > ph_idx:
                if outs[ph_idx] > 0.5:
                    world.add_pheromone(self.x, self.y, config.PHEROMONE_INTENSITY)
                    self.energy -= 0.1
            
            if len(outs) > snd_idx:
                if outs[snd_idx] > config.SOUND_THRESHOLD:
                    world.add_sound(self.x, self.y, 1.0)
                    self.energy -= config.SOUND_COST

        # Physics ... (Same as before)
        d_angle = turn * config.MAX_TURN_RATE * config.DT
        self.angle += d_angle
        self.angle = self.angle % (2 * np.pi)
        
        # Self State
        max_s = self.max_speed
        current_speed = throttle * max_s
        
        # Jump Logic (CPU) 
        # Unified: outs[2] is Jump
        jump_cost = 0.0
        if len(outs) > 2:
             if outs[2] > 0.5:
                current_speed *= config.JUMP_SPEED_BOOST
                jump_cost = config.JUMP_COST
        
        self.speed = current_speed
        
        dx = np.cos(self.angle) * self.speed * config.DT
        dy = np.sin(self.angle) * self.speed * config.DT
        if hasattr(world, 'swim'):
            dx, dy = world.swim(self, outs, config.DT)
        
        self.x += dx
        self.y += dy
        move_cost_rate = config.MOVE_COST_PREDATOR if self.type == 'predator' else config.MOVE_COST_PREY
        move_cost = move_cost_rate * (self.speed ** 2) * config.DT
        
        base_cost_rate = config.BASE_COST_PREDATOR if self.type == 'predator' else config.BASE_COST_PREY
        total_cost = (base_cost_rate * config.DT) + move_cost + jump_cost
        self.energy -= total_cost
        
        self.age += 1
        if self.energy <= 0:
            self.energy = 0
            self.alive = False
        if self.age >= self.max_age:
            self.alive = False

    def can_reproduce(self):
        if hasattr(self, "cruise") and self.age < 45:
            return False
        threshold = config.REPRODUCE_ENERGY_THRESHOLD_PREDATOR if self.type == 'predator' else config.REPRODUCE_ENERGY_THRESHOLD_PREY
        return self.alive and self.energy > threshold

    def reproduce(self, child_id, investment=None):
        # 1. Cost
        birth_cost = config.BIRTH_COST_PREDATOR if self.type == 'predator' else config.BIRTH_COST_PREY
        if investment is not None:
            if not 0 < investment <= self.energy:
                raise ValueError("Invalid offspring energy")
            birth_cost = investment
        self.energy -= birth_cost
        
        # 2. Mutate "Mutation Rate" Gene (Meta-Evolution)
        # The child gets the parent's rate, but slightly modified
        child_mutation_rate = self.mutation_rate
        if np.random.random() < 0.2: # 20% chance to change rate mechanism itself
             # Change by +/- 10% or small gaussian
             child_mutation_rate = child_mutation_rate * np.random.uniform(0.9, 1.1)
             # Clamp to reasonable limits (e.g. 0.01 to 0.5)
             child_mutation_rate = max(0.01, min(0.5, child_mutation_rate))
        
        # 3. Mutate Brain using Child's specific rate
        child_brain = self.brain.copy()
        # Pass the dynamic rate to mutate method
        child_brain.mutate(rate=child_mutation_rate, sigma=config.MUTATION_SIGMA)
        
        # 4. Mutate Traits (Max Age) using Child's specific rate
        child_age = self.max_age
        if np.random.random() < child_mutation_rate: # Use own rate for trait mutation probability?
            change = 1.0 + np.random.uniform(-config.MUTATION_AMOUNT_TRAIT, config.MUTATION_AMOUNT_TRAIT)
            child_age = child_age * change
            
        # 5. Create child nearby
        child_x = (self.x + np.random.uniform(-1, 1)) % config.WIDTH
        child_y = (self.y + np.random.uniform(-1, 1)) % config.HEIGHT
        child_angle = np.random.uniform(0, 2*np.pi)
        
        if self.type == 'predator':
            child = Predator(child_id, child_x, child_y, child_angle, child_brain, child_age, child_mutation_rate)
        else:
            child = Prey(child_id, child_x, child_y, child_angle, child_brain, child_age, child_mutation_rate)
            
        child.energy = birth_cost # Child starts with the energy given
        if hasattr(self, "generation"):
            from habitat import inherit
            child.parent = self.id
            inherit(self, child)
        return child

class Predator(Agent):
    def __init__(self, agent_id, x, y, angle, brain=None, max_age=None, mutation_rate=None):
        super().__init__(agent_id, x, y, angle, "predator", brain, max_age, mutation_rate)

class Prey(Agent):
    def __init__(self, agent_id, x, y, angle, brain=None, max_age=None, mutation_rate=None):
        super().__init__(agent_id, x, y, angle, "prey", brain, max_age, mutation_rate)


