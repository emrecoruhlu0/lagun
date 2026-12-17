import math
import random
import config
import numpy as np
from agents import Predator, Prey, Plant

class Wall:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.left = x
        self.right = x + width
        self.top = y
        self.bottom = y + height

class World:
    experiment = False
    def __init__(self):
        self.width, self.height = getattr(self, "dimensions", (config.WIDTH, config.HEIGHT))
        self.predators = []
        self.prey = []
        self.plants = []
        
        # Spatial grid for faster queries (optional optimization)
        self.use_spatial_grid = True
        self.grid_cell_size = max(config.CATCH_RADIUS * 2, 5.0)  # Adaptive cell size
        self.grid_cols = int(self.width / self.grid_cell_size) + 1
        self.grid_rows = int(self.height / self.grid_cell_size) + 1
        
        # Walls / Obstacles
        self.walls = []
        self.generate_obstacles()
        
        # Pheromone Grid
        self.ph_scale = config.PHEROMONE_GRID_SCALE
        self.ph_cols = int(self.width / self.ph_scale) + 1
        self.ph_rows = int(self.height / self.ph_scale) + 1
        self.pheromone_grid = np.zeros((self.ph_rows, self.ph_cols), dtype=np.float32)
        
        # Communication Map (Last frame's sound sources)
        # List of tuples: (x, y, intensity)
        self.sound_sources = []
        
        # GPU Setup
        self.use_gpu = False
        if config.USE_GPU:
            try:
                import torch
                if torch.cuda.is_available():
                    self.use_gpu = True
                    self.device = torch.device('cuda')
                    print("CUDA GPU Acceleration Enabled")
                else:
                    print("CUDA not found, falling back to CPU")
            except ImportError:
                print("PyTorch not found, falling back to CPU")
        
        # Initialize populations
        self.spawn_agents()
        self.spawn_plants_initial()

    def spawn_plants_initial(self):
        self.plants = []
        for _ in range(config.PLANT_POPULATION_START):
            self.spawn_random_plant()
            
    def spawn_random_plant(self):
        for _ in range(10): # Try 10 times
            x = random.uniform(0, self.width)
            y = random.uniform(0, self.height)
            if not self.is_on_wall(x, y, radius=0.5): # Use simple radius for check
                self.plants.append(Plant(x, y))
                return

    def update_plants(self):
        # 1. Global random spawn
        if len(self.plants) < config.PLANT_MAX_POPULATION:
            if random.random() < config.PLANT_SPAWN_RATE:
                self.spawn_random_plant()
                
        # 2. Spreading (existing plants spawn neighbors)
        new_plants = []
        # Only spread if not overpopulated
        if len(self.plants) < config.PLANT_MAX_POPULATION:
            for p in self.plants:
                if random.random() < config.PLANT_SPREAD_RATE:
                    # Spawn near current plant
                    angle = random.uniform(0, math.pi*2)
                    dist = random.uniform(1, 5)
                    nx = (p.x + math.cos(angle)*dist) % self.width
                    ny = (p.y + math.sin(angle)*dist) % self.height
                    
                    if not self.is_on_wall(nx, ny, radius=0.5):
                        new_plants.append(Plant(nx, ny))
                    
            self.plants.extend(new_plants)
        
        # Soft Cap: Randomly remove if significantly over (e.g. during heavy spread bursts)
        # But prefer preventing spawn above.
        if len(self.plants) > config.PLANT_MAX_POPULATION:
            # Remove excess randomly to allow turnover? Or just truncate?
            # Truncation caused "mass disappear". Let's removing random few?
            # Or just strict clamp:
             self.plants = self.plants[:config.PLANT_MAX_POPULATION]

    def spawn_agents(self):
        self.predators = []
        self.prey = []
        
        for i in range(config.POPULATION_PREDATORS):
            # Find valid spawn
            for _ in range(20):
                x = random.uniform(0, self.width)
                y = random.uniform(0, self.height)
                if not self.is_on_wall(x, y, radius=0.6): # Slightly larger radius safety
                    break
            
            angle = random.uniform(0, 2 * math.pi)
            p = Predator(i, x, y, angle)
            # Stagger ages to prevent mass extinction at T=MaxAge
            p.age = random.uniform(0, p.max_age * 0.8) 
            
            # Jumpstart evolution for user visibility (Force hidden nodes)
            # Mutation Factor 1.0 = 10% chance of Conn change? 
            # Brain.mutate uses scale = rate / 0.1.
            # Passing rate=0.5 -> Scale=5.0 -> 5x prob.
            for _ in range(5):
                p.brain.mutate(rate=0.5) 
                
            self.predators.append(p)
            
        for i in range(config.POPULATION_PREY):
            # Find valid spawn
            for _ in range(20):
                x = random.uniform(0, self.width)
                y = random.uniform(0, self.height)
                if not self.is_on_wall(x, y, radius=0.6):
                    break
                    
            angle = random.uniform(0, 2 * math.pi)
            p = Prey(i, x, y, angle)
            p.age = random.uniform(0, p.max_age * 0.8)
            p.times_caught = 0 
            
            for _ in range(5):
                p.brain.mutate(rate=0.5)
                
            self.prey.append(p)

    def reset(self, new_predators=None, new_prey=None):
        """
        Reset world for new generation.
        """
        if new_predators is not None:
            self.predators = new_predators
        if new_prey is not None:
            self.prey = new_prey
        
        # IMPORTANT: Keep plants or reset?
        # Usually ecosystem keeps running or resets?
        # Let's reset plants to ensure fair start condition
        self.spawn_plants_initial()
            
        # Reset state of all agents for new run
        for p in self.predators:
            p.x = random.uniform(0, self.width)
            p.y = random.uniform(0, self.height)
            p.angle = random.uniform(0, 2 * math.pi)
            p.speed = 0
            p.energy = config.ENERGY_START
            p.alive = True
            p.kills = 0
            p.age = 0
            
        for p in self.prey:
            p.x = random.uniform(0, self.width)
            p.y = random.uniform(0, self.height)
            p.angle = random.uniform(0, 2 * math.pi)
            p.speed = 0
            p.energy = config.ENERGY_START
            p.alive = True
            p.survival_time = 0
            p.age = 0
            if not hasattr(p, 'times_caught'):
                p.times_caught = 0
            else:
                p.times_caught = 0

    def update(self):
        self.update_plants()
        self.update_pheromones() # New: Decay and diffuse
        self.cache_frame_data() # Optimization: Build targets once
        self.update_agents()
        self.check_collisions() # Physics: Wall collisions
        self.update_interactions()
        self.manage_population()

    def generate_obstacles(self):
        """Generates a maze using Recursive Backtracker."""
        self.walls = []
        
        # Grid settings
        self.block_size = config.MAZE_BLOCK_SIZE
        self.cols = int(self.width / self.block_size)
        self.rows = int(self.height / self.block_size)
        
        # 1. Initialize Grid (True = Wall, False = Path)
        # Start full of walls
        self.wall_grid = np.ones((self.rows, self.cols), dtype=bool)
        
        # 2. Recursive Backtracker
        # Start at random odd coordinate to align with 2-step jumps
        start_x = np.random.randint(0, self.cols // 2) * 2
        start_y = np.random.randint(0, self.rows // 2) * 2
        
        # Ensure start is within bounds
        start_x = min(start_x, self.cols - 2)
        start_y = min(start_y, self.rows - 2)
        
        self.wall_grid[start_y, start_x] = False
        stack = [(start_x, start_y)]
        
        while stack:
            cx, cy = stack[-1]
            
            # Find unvisited neighbors (2 steps away)
            neighbors = []
            directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
            
            for dx, dy in directions:
                nx, ny = cx + dx, cy + dy
                if 0 <= nx < self.cols and 0 <= ny < self.rows:
                    if self.wall_grid[ny, nx]: # If wall (unvisited path spot)
                        neighbors.append((nx, ny, dx, dy))
            
            if neighbors:
                nx, ny, dx, dy = random.choice(neighbors)
                # Remove wall between
                wx, wy = cx + dx//2, cy + dy//2
                self.wall_grid[wy, wx] = False
                # Mark neighbor as visited (path)
                self.wall_grid[ny, nx] = False
                stack.append((nx, ny))
            else:
                stack.pop()
                
        # 3. Create Wall Objects (Horizontal Merging Optimization)
        # Iterate rows
        for r in range(self.rows):
            c = 0
            while c < self.cols:
                if self.wall_grid[r, c]:
                    # Start of wall segment
                    start_c = c
                    # Find end
                    while c < self.cols and self.wall_grid[r, c]:
                        c += 1
                    # Create wall from start_c to c
                    width = (c - start_c) * self.block_size
                    x = start_c * self.block_size
                    y = r * self.block_size
                    self.walls.append(Wall(x, y, width, self.block_size))
                else:
                    c += 1

    def is_on_wall(self, x, y, radius=0.0):
        # Fast Spatial Check
        # Check center and corners of bounding box
        # Simple: Check grid cell of center + radius extent
        min_c = int((x - radius) / self.block_size)
        max_c = int((x + radius) / self.block_size)
        min_r = int((y - radius) / self.block_size)
        max_r = int((y + radius) / self.block_size)
        
        # Clamp
        min_c = max(0, min_c); max_c = min(self.cols - 1, max_c)
        min_r = max(0, min_r); max_r = min(self.rows - 1, max_r)
        
        for r in range(min_r, max_r + 1):
            for c in range(min_c, max_c + 1):
                if self.wall_grid[r, c]:
                    # Verify exact collision (Circle vs Rect)
                    # Grid cell rect
                    wx = c * self.block_size
                    wy = r * self.block_size
                    
                    nearest_x = max(wx, min(x, wx + self.block_size))
                    nearest_y = max(wy, min(y, wy + self.block_size))
                    
                    dist_x = x - nearest_x
                    dist_y = y - nearest_y
                    
                    if (dist_x*dist_x + dist_y*dist_y) < (radius*radius):
                         return True
        return False

    def check_collisions(self):
        # Strict Spatial Grip Collision
        radius = 0.4
        
        for p in self.predators + self.prey:
            if not p.alive: continue
            
            # 1. Determine local grid neighborhood
            cx_idx = int(p.x / self.block_size)
            cy_idx = int(p.y / self.block_size)
            
            # Check 3x3 neighbors
            for r in range(cy_idx - 1, cy_idx + 2):
                for c in range(cx_idx - 1, cx_idx + 2):
                    if 0 <= r < self.rows and 0 <= c < self.cols:
                        if self.wall_grid[r, c]:
                            # Resolve against this cell
                            wx = c * self.block_size
                            wy = r * self.block_size
                            w_w, w_h = self.block_size, self.block_size
                            
                            # AABB-Circle resoluton
                            nearest_x = max(wx, min(p.x, wx + w_w))
                            nearest_y = max(wy, min(p.y, wy + w_h))
                            
                            dist_x = p.x - nearest_x
                            dist_y = p.y - nearest_y
                            dist_sq = dist_x*dist_x + dist_y*dist_y
                            
                            if dist_sq < radius**2:
                                # Overlap
                                dist = math.sqrt(dist_sq)
                                if dist == 0: 
                                    # Center is exactly on edge/corner? Push out arbitrarily or via previous velocity?
                                    # Just push towards center of agent relative to wall center?
                                    # Or just skip (rare)
                                    nx, ny = 1, 0
                                    dist = 0.001
                                else:
                                    nx = dist_x / dist
                                    ny = dist_y / dist
                                
                                overlap = radius - dist
                                
                                # Strict Push Out
                                p.x += nx * overlap
                                p.y += ny * overlap
                                
                                # Kill Velocity
                                # Project velocity onto tangent? Or just damp.
                                p.speed *= 0.1 # Hit wall -> near stop
        


    def cast_rays_cpu(self, agent, fov, max_dist, num_rays):
        """
        CPU Vectorized Cast rays using cached numpy arrays.
        RETURNS: (num_rays,) array of Signed Values.
        """
        targets = self.visible_targets(agent, max_dist) if self.experiment else self.cached_targets
        
        if targets.size == 0:
            return np.zeros(num_rays) # Single value per ray

        # Exclude self
        mask = targets[:, 4] != float(id(agent))
        relevant_targets = targets[mask]
        
        if relevant_targets.size == 0:
             return np.zeros(num_rays)

        t_pos = relevant_targets[:, :2]
        t_rad = relevant_targets[:, 2]
        t_type = relevant_targets[:, 3]
        
        ax, ay = agent.x, agent.y
        w, h = self.width, self.height
        
        start_angle = agent.angle - math.radians(fov / 2)
        step_angle = math.radians(fov) / (num_rays - 1) if num_rays > 1 else 0
        ray_angles = start_angle + np.arange(num_rays) * step_angle
        
        ray_dirs = np.column_stack((np.cos(ray_angles), np.sin(ray_angles)))
        
        dx = t_pos[:, 0] - ax
        dy = t_pos[:, 1] - ay
        
        dx = np.where(dx > w * 0.5, dx - w, dx)
        dx = np.where(dx < -w * 0.5, dx + w, dx)
        dy = np.where(dy > h * 0.5, dy - h, dy)
        dy = np.where(dy < -h * 0.5, dy + h, dy)
        
        v_to_obj = np.column_stack((dx, dy))
        dist_sq_objs = np.sum(v_to_obj**2, axis=1)
        
        t_proj = np.dot(ray_dirs, v_to_obj.T) 
        
        perp_dist_sq = dist_sq_objs - (t_proj ** 2)
        perp_dist_sq = np.maximum(0, perp_dist_sq)
        
        rad_sq = t_rad ** 2
        intersects = (perp_dist_sq <= rad_sq) & (t_proj > 0) & (t_proj <= max_dist)
        # Plants are food cues only. Inside eating range no steering is needed.
        intersects &= (t_type >= 0.4) | ((dist_sq_objs > 1.0) & (agent.type == 'prey'))
        
        dt = np.sqrt(np.maximum(0, rad_sq - perp_dist_sq))
        hit_dists = t_proj - dt
        
        valid_hits = np.where(intersects, hit_dists, np.inf)
        
        min_indices = np.argmin(valid_hits, axis=1)
        min_dists = valid_hits[np.arange(num_rays), min_indices]
        
        signed_outputs = np.zeros(num_rays)
        
        valid_mask = min_dists < max_dist
        
        final_dists = min_dists[valid_mask]
        norm_dists = final_dists / max_dist
        proximity = 1.0 - norm_dists
        
        closest_types = t_type[min_indices][valid_mask]
        
        # SIGN LOGIC
        # Plant=0.3, Prey=0.6, Pred=1.0. Wall=? (Need to handle walls in cache!)
        signs = np.zeros_like(closest_types)
        
        if agent.type == 'prey':
            # Prey likes Plants (0.3) -> +1
            # Prey dislikes Pred (1.0) -> -1
            # Prey dislikes Wall (?) -> -1
            signs[closest_types < 0.4] = 1.0 # Plants
            signs[closest_types > 0.8] = -1.0 # Preds
        else: # Predator
            # Pred likes Prey (0.6) -> +1
            # Pred dislikes Wall -> -1
            # Pred dislikes/ignores Pred (1.0) -> -0.5
            signs[(closest_types > 0.5) & (closest_types < 0.8)] = 1.0 # Prey
            signs[closest_types > 0.8] = -0.5 # Other Preds
            signs[closest_types > 1.5] = -1.0
            
        signed_outputs[valid_mask] = proximity * signs
        
        return signed_outputs

    def update_pheromones(self):
        # 1. Decay
        self.pheromone_grid *= config.PHEROMONE_DECAY_RATE
        
        # 2. Diffusion (Optional, simplified)
        # Using a simple convolution kernel or just skipped for performance if not critical.
        # For now, let's stick to decay. Diffusion is expensive without GPU convolution.
        
        # 3. Clear old sound sources
        self.sound_sources = [] 
        
    def get_pheromone_level(self, x, y):
        cx = int(x / self.ph_scale)
        cy = int(y / self.ph_scale)
        if 0 <= cx < self.ph_cols and 0 <= cy < self.ph_rows:
            return self.pheromone_grid[cy, cx]
        return 0.0
        
    def add_pheromone(self, x, y, amount):
        cx = int(x / self.ph_scale)
        cy = int(y / self.ph_scale)
        if 0 <= cx < self.ph_cols and 0 <= cy < self.ph_rows:
            self.pheromone_grid[cy, cx] += amount
            
    def add_sound(self, x, y, intensity):
        self.sound_sources.append((x, y, intensity))
        
    def get_sound_level(self, x, y):
        # Sum of inverse square distance to all sound sources
        total_sound = 0.0
        for sx, sy, intensity in self.sound_sources:
            dx = sx - x
            dy = sy - y
            dist_sq = dx*dx + dy*dy
            if dist_sq < config.SOUND_RANGE**2:
                # Avoid division by zero
                # Signal Strength = Intensity * (1 - Dist/MaxDist)
                dist = math.sqrt(dist_sq)
                factor = 1.0 - (dist / config.SOUND_RANGE)
                total_sound += intensity * factor
        return total_sound

    def update_agents(self):
        # 1. Batch Sensing (GPU Optimization)
        # Need to handle case where list changes during iteration? 
        # We work on snapshots.
        
        active_preds = [p for p in self.predators if p.alive]
        active_preys = [p for p in self.prey if p.alive]
        
        if config.USE_GPU and self.use_gpu:
            import torch
            from brain import EvolvableBrain
            
            # -- PREDATORS --
            if active_preds:
                # 1. Ray Inputs (N, Rays) - Signed
                pred_ray_data = self.cast_rays_batch_gpu(
                    active_preds, config.FOV_PREDATOR, config.RAY_LENGTH_PREDATOR, config.NUM_RAYS_PREDATOR, is_prey=False
                ).cpu().numpy()
                
                # 2. Build full input batch (N, input_size)
                # Need to gather Smell and Sound for each agent
                extra_inputs = []
                for p in active_preds:
                    smell = self.get_pheromone_level(p.x, p.y) * config.SMELL_SENSITIVITY
                    sound = self.get_sound_level(p.x, p.y)
                    sound = min(1.0, sound) 
                    extra_inputs.append([p.speed / config.MAX_SPEED_PREDATOR, p.energy / config.ENERGY_MAX, smell, sound])
                
                extra_inputs = np.array(extra_inputs, dtype=np.float32)
                
                # Combine: (N, Rays) + (N, 4) -> (N, input_size)
                inputs_batch = np.column_stack([pred_ray_data, extra_inputs])
                
                # 3. Batch neural network forward pass (GPU)
                try:
                    outputs_batch = EvolvableBrain.forward_batch_gpu(
                        [p.brain for p in active_preds], inputs_batch
                    )
                    
                    # 4. Batch physics update + Communication Output
                    self.update_agents_physics_batch(active_preds, outputs_batch, 'predator')
                    
                    # 5. Process Communication Outputs (Pheromone & Sound)
                    # Unified Outputs: [Turn, Throttle, Jump, Pheromone, Sound]
                    if outputs_batch.shape[1] >= 5:
                        ph_out = outputs_batch[:, 3]
                        snd_out = outputs_batch[:, 4]
                        
                        for i, p in enumerate(active_preds):
                            if ph_out[i] > 0.5:
                                self.add_pheromone(p.x, p.y, config.PHEROMONE_INTENSITY)
                                p.energy -= 0.1 
                            if snd_out[i] > config.SOUND_THRESHOLD:
                                self.add_sound(p.x, p.y, 1.0)
                                p.energy -= config.SOUND_COST
                                
                except Exception as e:
                    print(f"Batch fail predator: {e}")

            # -- PREY --
            if active_preys:
                prey_ray_data = self.cast_rays_batch_gpu(
                    active_preys, config.FOV_PREY, config.RAY_LENGTH_PREY, config.NUM_RAYS_PREY, is_prey=True
                ).cpu().numpy()
                
                extra_inputs = []
                for p in active_preys:
                    smell = self.get_pheromone_level(p.x, p.y) * config.SMELL_SENSITIVITY
                    sound = self.get_sound_level(p.x, p.y)
                    sound = min(1.0, sound)
                    extra_inputs.append([p.speed / config.MAX_SPEED_PREY, p.energy / config.ENERGY_MAX, smell, sound])
                
                extra_inputs = np.array(extra_inputs, dtype=np.float32)
                
                inputs_batch = np.column_stack([prey_ray_data, extra_inputs])
                
                try:
                    outputs_batch = EvolvableBrain.forward_batch_gpu(
                        [p.brain for p in active_preys], inputs_batch
                    )
                    
                    self.update_agents_physics_batch(active_preys, outputs_batch, 'prey')
                    
                    
                    # Prey Outputs: [Turn, Throttle, JUMP, Pheromone, Sound]
                    # Unified with Predators now
                    if outputs_batch.shape[1] >= 5:
                        ph_out = outputs_batch[:, 3]
                        snd_out = outputs_batch[:, 4]
                        
                        for i, p in enumerate(active_preys):
                             if ph_out[i] > 0.5:
                                 self.add_pheromone(p.x, p.y, config.PHEROMONE_INTENSITY)
                                 p.energy -= 0.1
                             if snd_out[i] > config.SOUND_THRESHOLD:
                                 self.add_sound(p.x, p.y, 1.0)
                                 p.energy -= config.SOUND_COST

                except Exception as e:
                     print(f"Batch fail prey: {e}")
                    
        else:
            # Fallback to slow Python loop (CPU vectorized per agent)
            # Predators
            for p in self.predators:
                if not p.alive: continue
                inputs = p.sense(self)
                p.act(inputs, world=self)
                
            # Prey
            for p in self.prey:
                if not p.alive: continue
                inputs = p.sense(self)
                p.act(inputs, world=self)
    
    def update_agents_physics_batch(self, agents, outputs_batch, agent_type):
        """
        Vectorized physics update for agents.
        Args:
            agents: List of Agent objects
            outputs_batch: numpy array (N, 2) of [turn, throttle] outputs
            agent_type: 'predator' or 'prey'
        """
        if len(agents) == 0:
            return
        
        max_speed = config.MAX_SPEED_PREDATOR if agent_type == 'predator' else config.MAX_SPEED_PREY
        
        # Extract outputs
        turns = outputs_batch[:, 0]
        throttles = outputs_batch[:, 1]
        
        
        # Jump Logic (Unified: Output 2 is Jump)
        # Assuming last column is jump if columns > 2
        is_jumping = np.zeros(len(agents), dtype=bool)
        if outputs_batch.shape[1] > 2:
            jump_signals = outputs_batch[:, 2]
            # Threshold > 0.5 means JUMP
            is_jumping = jump_signals > 0.5
            
        # Vectorized angle updates
        d_angles = turns * config.MAX_TURN_RATE * config.DT
        angles = np.array([p.angle for p in agents])
        angles = (angles + d_angles) % (2 * np.pi)
        
        # Vectorized speed updates
        # Base speed
        current_speeds = throttles * max_speed
        
        # Apply Jump Boost
        if np.any(is_jumping):
            # Apply boost only if jumping
            boost_mask = is_jumping
            current_speeds[boost_mask] *= config.JUMP_SPEED_BOOST
            
        speeds = current_speeds
        
        # Vectorized position updates
        dx = np.cos(angles) * speeds * config.DT
        dy = np.sin(angles) * speeds * config.DT
        
        # Update agents
        for i, p in enumerate(agents):
            p.angle = angles[i]
            p.speed = speeds[i]
            p.x = (p.x + dx[i]) % config.WIDTH
            p.y = (p.y + dy[i]) % config.HEIGHT
            
            # Energy cost
            move_cost_rate = config.MOVE_COST_PREDATOR if agent_type == 'predator' else config.MOVE_COST_PREY
            base_cost_rate = config.BASE_COST_PREDATOR if agent_type == 'predator' else config.BASE_COST_PREY
            
            move_cost = move_cost_rate * (speeds[i] ** 2) * config.DT
            
            # Jump Cost
            jump_cost = config.JUMP_COST if is_jumping[i] else 0.0
            
            total_cost = (base_cost_rate * config.DT) + move_cost + jump_cost
            p.energy -= total_cost
            
            p.age += 1
            if p.energy <= 0:
                p.energy = 0
                p.alive = False
            if p.age >= p.max_age:
                p.alive = False
            
    def update_interactions(self):
        # A. Predator eat Prey (GPU-accelerated batch)
        active_preds = [p for p in self.predators if p.alive]
        active_preys = [p for p in self.prey if p.alive]
        
        if config.USE_GPU and self.use_gpu and len(active_preds) > 0 and len(active_preys) > 0:
            self.update_interactions_gpu(active_preds, active_preys)
        else:
            # CPU fallback
            for pred in active_preds:
                for p in active_preys:
                    if not p.alive: continue
                    
                    dist_sq, _, _ = self.get_distance_vector(pred.x, pred.y, p.x, p.y)
                    
                    if dist_sq <= (config.CATCH_RADIUS ** 2):
                        pred.kills += 1
                        pred.energy += config.ENERGY_GAIN_ON_KILL
                        if pred.energy > config.ENERGY_MAX: pred.energy = config.ENERGY_MAX
                        p.alive = False
                    
        # B. Prey eat Plants (GPU-accelerated batch)
        active_plants = [pl for pl in self.plants if pl.alive]
        active_preys = [p for p in self.prey if p.alive] # Refresh if killed above
        
        if config.USE_GPU and self.use_gpu and len(active_preys) > 0 and len(active_plants) > 0:
            self.update_prey_plant_interactions_gpu(active_preys, active_plants)
        else:
            # CPU fallback
            for p in active_preys:
                for plant in (self.near_plants(p) if self.experiment else active_plants):
                    if not plant.alive: continue
                    
                    dist_sq = (self.food_distance_sq(p, plant) if self.experiment else
                               self.get_distance_vector(p.x, p.y, plant.x, plant.y)[0])
                    
                    if dist_sq <= (1.0 ** 2):
                        plant.alive = False
                        p.energy += config.PLANT_ENERGY_VALUE
                        if p.energy > config.ENERGY_MAX: p.energy = config.ENERGY_MAX
    
    def update_interactions_gpu(self, active_preds, active_preys):
        """GPU-accelerated batch collision detection for predator-prey"""
        import torch
        device = self.device
        
        if len(active_preds) == 0 or len(active_preys) == 0:
            return
        
        # Build position arrays (vectorized)
        pred_pos = np.array([[p.x, p.y] for p in active_preds], dtype=np.float32)
        prey_pos = np.array([[p.x, p.y] for p in active_preys], dtype=np.float32)
        
        pred_tensor = torch.from_numpy(pred_pos).to(device)  # (N_pred, 2)
        prey_tensor = torch.from_numpy(prey_pos).to(device)   # (N_prey, 2)
        
        w, h = self.width, self.height
        catch_radius_sq = config.CATCH_RADIUS ** 2
        
        # Compute distances with wrap-around
        # Expand dims: (N_pred, 1, 2) - (1, N_prey, 2) -> (N_pred, N_prey, 2)
        diff = pred_tensor.unsqueeze(1) - prey_tensor.unsqueeze(0)
        
        # Wrap-around (vectorized)
        diff[..., 0] = torch.where(diff[..., 0] > w * 0.5, diff[..., 0] - w, diff[..., 0])
        diff[..., 0] = torch.where(diff[..., 0] < -w * 0.5, diff[..., 0] + w, diff[..., 0])
        diff[..., 1] = torch.where(diff[..., 1] > h * 0.5, diff[..., 1] - h, diff[..., 1])
        diff[..., 1] = torch.where(diff[..., 1] < -h * 0.5, diff[..., 1] + h, diff[..., 1])
        
        # Distance squared
        dist_sq = torch.sum(diff ** 2, dim=2)  # (N_pred, N_prey)
        
        # Find collisions
        collisions = dist_sq <= catch_radius_sq  # (N_pred, N_prey)
        
        # Batch process collisions on GPU, then transfer results
        # Find which prey are caught (any predator caught them)
        prey_caught = torch.any(collisions, dim=0).cpu().numpy()  # (N_prey,)
        
        # Find which predators made kills
        pred_kills = torch.sum(collisions, dim=1).cpu().numpy()  # (N_pred,)
        
        # Update agents
        for i, pred in enumerate(active_preds):
            if pred_kills[i] > 0:
                pred.kills += int(pred_kills[i])
                pred.energy += config.ENERGY_GAIN_ON_KILL * pred_kills[i]
                if pred.energy > config.ENERGY_MAX:
                    pred.energy = config.ENERGY_MAX
        
        for j, prey in enumerate(active_preys):
            if prey_caught[j] and prey.alive:
                prey.alive = False
    
    def update_prey_plant_interactions_gpu(self, active_preys, active_plants):
        """GPU-accelerated batch collision detection for prey-plant"""
        import torch
        device = self.device
        
        if len(active_preys) == 0 or len(active_plants) == 0:
            return
        
        # Build position arrays
        prey_pos = np.array([[p.x, p.y] for p in active_preys], dtype=np.float32)
        plant_pos = np.array([[p.x, p.y] for p in active_plants], dtype=np.float32)
        
        prey_tensor = torch.from_numpy(prey_pos).to(device)  # (N_prey, 2)
        plant_tensor = torch.from_numpy(plant_pos).to(device)  # (N_plant, 2)
        
        w, h = self.width, self.height
        eat_radius_sq = 1.0 ** 2
        
        # Compute distances
        diff = prey_tensor.unsqueeze(1) - plant_tensor.unsqueeze(0)
        
        # Wrap-around
        diff[..., 0] = torch.where(diff[..., 0] > w * 0.5, diff[..., 0] - w, diff[..., 0])
        diff[..., 0] = torch.where(diff[..., 0] < -w * 0.5, diff[..., 0] + w, diff[..., 0])
        diff[..., 1] = torch.where(diff[..., 1] > h * 0.5, diff[..., 1] - h, diff[..., 1])
        diff[..., 1] = torch.where(diff[..., 1] < -h * 0.5, diff[..., 1] + h, diff[..., 1])
        
        # Distance squared
        dist_sq = torch.sum(diff ** 2, dim=2)  # (N_prey, N_plant)
        
        # Find collisions
        collisions = dist_sq <= eat_radius_sq
        collision_pairs = collisions.cpu().numpy()
        
        # Process collisions
        for i, prey in enumerate(active_preys):
            for j, plant in enumerate(active_plants):
                if not plant.alive:
                    continue
                if collision_pairs[i, j]:
                    plant.alive = False
                    prey.energy += config.PLANT_ENERGY_VALUE
                    if prey.energy > config.ENERGY_MAX:
                        prey.energy = config.ENERGY_MAX

    def manage_population(self):
        # 1. Cleaner: Remove Dead
        self.predators = [p for p in self.predators if p.alive]
        self.prey = [p for p in self.prey if p.alive]
        self.plants = [pl for pl in self.plants if pl.alive]
        
        self.next_id_counter = getattr(self, 'next_id_counter', 1000)
        
        # 2. Reproduction (Birth)
        new_agents = []
        
        # Predators reproduce
        if len(self.predators) < config.MAX_POPULATION_CAP:
            for p in self.predators:
                if len(self.predators) + len(new_agents) >= config.MAX_POPULATION_CAP:
                    break
                if p.can_reproduce():
                    self.next_id_counter += 1
                    child = p.reproduce(self.next_id_counter)
                    
                    # Validate Child Position (Don't spawn in wall)
                    valid_child = True
                    if self.is_on_wall(child.x, child.y, radius=0.4):
                        # Retry placement near parent
                        valid_child = False
                        for _ in range(10):
                            nx = (p.x + random.uniform(-2, 2)) % self.width
                            ny = (p.y + random.uniform(-2, 2)) % self.height
                            if not self.is_on_wall(nx, ny, radius=0.4):
                                child.x = nx
                                child.y = ny
                                valid_child = True
                                break
                    
                    if valid_child:
                        new_agents.append(child)
        
        if new_agents:
            self.predators.extend(new_agents)
            new_agents = []
            
        # Prey reproduce
        if len(self.prey) < config.MAX_POPULATION_CAP:
            for p in self.prey:
                if len(self.prey) + len(new_agents) >= config.MAX_POPULATION_CAP:
                    break
                if p.can_reproduce():
                    self.next_id_counter += 1
                    child = p.reproduce(self.next_id_counter)
                    
                    # Validate
                    valid_child = True
                    if self.is_on_wall(child.x, child.y, radius=0.4):
                        valid_child = False
                        for _ in range(10):
                            nx = (p.x + random.uniform(-2, 2)) % self.width
                            ny = (p.y + random.uniform(-2, 2)) % self.height
                            if not self.is_on_wall(nx, ny, radius=0.4):
                                child.x = nx
                                child.y = ny
                                valid_child = True
                                break
                    
                    if valid_child:
                        new_agents.append(child)
                    
        if new_agents:
            self.prey.extend(new_agents)
    
        if getattr(self, "experiment", False):
            return

        # 3. Extinction Prevention (Minimum Pop Guarantee)
        # If too few, spawn BATCH to kickstart
        if len(self.predators) < 5:
            for _ in range(5):
                self.next_id_counter += 1
                x, y = 0, 0 # Initialize to ensure they are defined
                spawned_validly = False
                for _ in range(20): # Retry loop
                    x = random.uniform(0, self.width)
                    y = random.uniform(0, self.height)
                    if not self.is_on_wall(x, y, radius=0.6):
                        spawned_validly = True
                        break
                
                if spawned_validly:
                    angle = random.uniform(0, 2 * math.pi)
                    p = Predator(self.next_id_counter, x, y, angle)
                    p.age = random.uniform(0, p.max_age * 0.5) # Fresh but staggered
                    self.predators.append(p)
            
        if len(self.prey) < 10:
             for _ in range(10):
                 self.next_id_counter += 1
                 x = random.uniform(0, self.width)
                 y = random.uniform(0, self.height)
                 new_p = Prey(self.next_id_counter, x, y, random.uniform(0, 6.28))
                 new_p.age = random.uniform(0, new_p.max_age * 0.5)
                 self.prey.append(new_p)
             
        self.next_id_counter = self.next_id_counter
                    

    def get_distance_vector(self, x1, y1, x2, y2):
        """
        Calculates shortest vector (dx, dy) on torus.
        Returns dist_sq, dx, dy
        """
        dx = x2 - x1
        dy = y2 - y1
        
        # Wrap-around shortest path
        w = self.width
        h = self.height
        
        if dx > w * 0.5:
            dx -= w
        elif dx < -w * 0.5:
            dx += w
            
        if dy > h * 0.5:
            dy -= h
        elif dy < -h * 0.5:
            dy += h
            
        return dx*dx + dy*dy, dx, dy

    def get_closest_agent(self, agent, target_type):
        """
        Find closest agent of target_type to 'agent'.
        Returns: distance, dx, dy
        """
        candidates = self.predators if target_type == "predator" else self.prey
        
        # Exclude self and dead agents (though dead agents might be removed from list later)
        # Using simple iteration
        min_dist_sq = float('inf')
        best_dx = 0.0
        best_dy = 0.0
        found = False
        
        for other in candidates:
            if other is agent:
                continue
            if not other.alive:
                continue
                
            d_sq, dx, dy = self.get_distance_vector(agent.x, agent.y, other.x, other.y)
            if d_sq < min_dist_sq:
                min_dist_sq = d_sq
                best_dx = dx
                best_dy = dy
                found = True
                
        if not found:
            return float('inf'), 0.0, 0.0
            
        return math.sqrt(min_dist_sq), best_dx, best_dy

    def get_closest_plant(self, agent):
        # ... existing method kept for backup or specific logic ...
        # (Simplified for brevity in diff, assume unchanged)
        min_dist_sq = float('inf')
        best_dx = 0.0
        best_dy = 0.0
        found = False
        for p in self.plants:
             if not p.alive: continue
             d_sq, dx, dy = self.get_distance_vector(agent.x, agent.y, p.x, p.y)
             if d_sq < min_dist_sq:
                 min_dist_sq = d_sq
                 best_dx = dx
                 best_dy = dy
                 found = True
        if not found: return float('inf'), 0.0, 0.0
        return math.sqrt(min_dist_sq), best_dx, best_dy

    def cache_frame_data(self):
        """
        Pre-compute arrays for the frame to avoid rebuilding lists N times.
        Supports both CPU (numpy) and GPU (torch).
        Optimized with list comprehensions and vectorized operations.
        """
        # Use list comprehensions for faster building
        pred_alive = [p for p in self.predators if p.alive]
        prey_alive = [p for p in self.prey if p.alive]
        plants_alive = [p for p in self.plants if p.alive]
        
        targets = []
        # Pre-allocate with known sizes for better performance
        targets.extend([[p.x, p.y, 4.0, 1.0, float(id(p))] for p in pred_alive])
        targets.extend([[p.x, p.y, 4.0, 0.6, float(id(p))] for p in prey_alive])
        targets.extend([[p.x, p.y, 0.25, 0.3, 0.0] for p in plants_alive])
        # Walls don't have IDs but are static. 0.0 ID is fine.
        # Radius? AABB approx as circles or just points?
        # AABB raycast is hard. Approx walls as circles for vision? 
        # Or better: Add wall "center" and large radius?
        # Wall class has width/height. Let's add multiple circles along the wall?
        # Simple Approx for now: One circle at center with radius = max(w,h)/2
        targets.extend([[w.x + w.width/2, w.y + w.height/2, max(w.width, w.height)/2, 2.0, 0.0] for w in self.walls])
            
        if targets:
            self.cached_targets = np.array(targets, dtype=np.float32)  # Explicit dtype
        else:
            self.cached_targets = np.empty((0, 5), dtype=np.float32)
            
        # GPU Cache - reuse if shape matches to avoid reallocation
        if config.USE_GPU and self.use_gpu:
            import torch
            if targets:
                # Reuse existing tensor if shape matches (reduces allocation)
                new_tensor = torch.from_numpy(self.cached_targets).float().to(self.device, non_blocking=True)
                if hasattr(self, 'cached_targets_gpu') and self.cached_targets_gpu.shape == new_tensor.shape:
                    self.cached_targets_gpu.copy_(new_tensor)
                else:
                    self.cached_targets_gpu = new_tensor
            else:
                if not hasattr(self, 'cached_targets_gpu') or self.cached_targets_gpu.shape[0] > 0:
                    self.cached_targets_gpu = torch.empty((0, 5), device=self.device, dtype=torch.float32)

    def cast_rays(self, agent, fov, max_dist, num_rays):
        if config.USE_GPU and self.use_gpu:
            return self.cast_rays_gpu(agent, fov, max_dist, num_rays)
        else:
            return self.cast_rays_cpu(agent, fov, max_dist, num_rays)

    def cast_rays_gpu(self, agent, fov, max_dist, num_rays):
        """
        GPU Vectorized Raycasting using Cached PyTorch Tensors.
        """
        import torch
        device = self.device
        
        # Use Cached Tensors
        targets = self.cached_targets_gpu
        
        if targets.size(0) == 0:
            return np.zeros(num_rays) # Signed: 1 value per ray
            
        # Exclude self - Masking on GPU
        # Check: targets[:, 4] != id(agent)
        agent_id = float(id(agent))
        mask = targets[:, 4] != agent_id
        
        relevant_targets = targets[mask]
        
        if relevant_targets.size(0) == 0:
             return np.zeros(num_rays)

        t_pos = relevant_targets[:, :2]
        t_rad = relevant_targets[:, 2]
        t_type = relevant_targets[:, 3]
        
        ax, ay = agent.x, agent.y
        w, h = self.width, self.height
        
        # 1. Rays
        start_angle = agent.angle - math.radians(fov / 2)
        step_angle = math.radians(fov) / (num_rays - 1) if num_rays > 1 else 0
        
        ray_indices = torch.arange(num_rays, device=device, dtype=torch.float32)
        ray_angles = start_angle + ray_indices * step_angle
        
        ray_dirs = torch.stack((torch.cos(ray_angles), torch.sin(ray_angles)), dim=1) # (R, 2)
        
        # 2. Vectorize
        dx = t_pos[:, 0] - ax
        dy = t_pos[:, 1] - ay
        
        # Wrap
        dx = torch.where(dx > w * 0.5, dx - w, dx)
        dx = torch.where(dx < -w * 0.5, dx + w, dx)
        dy = torch.where(dy > h * 0.5, dy - h, dy)
        dy = torch.where(dy < -h * 0.5, dy + h, dy)
        
        v_to_obj = torch.stack((dx, dy), dim=1) # (O, 2)
        dist_sq_objs = torch.sum(v_to_obj**2, dim=1) # (O,)
        
        # Broadcasting Dot: (R, 2) @ (2, O) -> (R, O)
        t_proj = torch.matmul(ray_dirs, v_to_obj.t())
        
        perp_dist_sq = dist_sq_objs - (t_proj ** 2)
        perp_dist_sq = torch.clamp(perp_dist_sq, min=0.0)
        
        rad_sq = t_rad ** 2
        
        intersects = (perp_dist_sq <= rad_sq) & (t_proj > 0) & (t_proj <= max_dist)
        # Plants are food cues only. Inside eating range no steering is needed.
        intersects &= (t_type >= 0.4) | ((dist_sq_objs > 1.0) & (agent.type == 'prey'))
        
        dt = torch.sqrt(torch.clamp(rad_sq - perp_dist_sq, min=0.0))
        hit_dists = t_proj - dt
        
        # Valid hits
        inf_tensor = torch.full_like(hit_dists, float('inf'))
        valid_hits = torch.where(intersects, hit_dists, inf_tensor)
        
        # Min
        min_dists, min_indices = torch.min(valid_hits, dim=1)
        
        # Result
        sensor_sigs = torch.zeros(num_rays, device=device)
        
        valid_mask = min_dists < max_dist
        
        if valid_mask.any():
            final_dists = min_dists[valid_mask]
            norm_dists = final_dists / max_dist
            sensor_sigs[valid_mask] = 1.0 - norm_dists
            
            # Types
            closest_types = t_type[min_indices]
            
            # Signed Logic (GPU - Single Agent)
            signs = torch.zeros_like(closest_types)
            if agent.type == 'prey':
                signs[closest_types < 0.4] = 1.0  # Plant
                signs[closest_types > 0.8] = -1.0 # Pred/Wall
            else:
                signs[(closest_types > 0.5) & (closest_types < 0.8)] = 1.0 # Prey
                signs[closest_types > 0.8] = -1.0 # Wall
                # Correct Logic matching batch:
                signs[closest_types > 1.5] = -1.0 # Wall
                signs[(closest_types > 0.8) & (closest_types < 1.5)] = -0.5 # Other Preds
            
            sensor_sigs = sensor_sigs * signs

        # Return (num_rays,)
        return sensor_sigs.cpu().numpy()
    def cast_rays_batch_gpu(self, agents, fov, max_dist, num_rays, is_prey=False):
        """
        Batched GPU Raycasting.
        Args:
            agents: List of Agent objects (Predators or Prey)
            fov, max_dist, num_rays: Sensor parameters
            is_prey: Boolean flag to determine Sign Logic
        Returns:
            tensor (N_Agents, Num_Rays) of signed sensor data
        """
        import torch
        device = self.device
        n_agents = len(agents)
        if n_agents == 0:
            return torch.empty((0, num_rays), device=device)

        # 1. Prepare Agent Data (CPU -> GPU)
        # We need X, Y, Angle
        # Optimization: We could keep agent state on GPU, but agents.act() writes to CPU.
        # So we gather state here.
        agent_data = np.array([[a.x, a.y, a.angle, float(id(a))] for a in agents], dtype=np.float32)
        batch_agents = torch.from_numpy(agent_data).to(device) # (N, 4)
        
        ax = batch_agents[:, 0:1] # (N, 1)
        ay = batch_agents[:, 1:2] # (N, 1)
        angles = batch_agents[:, 2:3] # (N, 1)
        ids = batch_agents[:, 3:4] # (N, 1)
        
        w, h = self.width, self.height
        
        # 2. Get Targets (Cached on GPU)
        targets = self.cached_targets_gpu # (T, 5) [x, y, rad, type, id]
        if targets.size(0) == 0:
             return torch.zeros((n_agents, num_rays), device=device)
             
        t_pos = targets[:, :2] # (T, 2)
        t_rad = targets[:, 2]  # (T,)
        t_type = targets[:, 3] # (T,)
        t_ids = targets[:, 4]  # (T,)
        
        # 3. Compute Vectors (Broadcasting)
        # Diff: (N, 1, 2) - (1, T, 2) -> (N, T, 2) ?
        # Actually: Target - Agent
        # T_pos (1, T, 2)
        # A_pos (N, 1, 2)
        
        t_pos_exp = t_pos.unsqueeze(0) # (1, T, 2)
        a_pos_exp = batch_agents[:, :2].unsqueeze(1) # (N, 1, 2)
        
        diff = t_pos_exp - a_pos_exp # (N, T, 2)
        
        # Wrap
        diff[..., 0] = torch.where(diff[..., 0] > w * 0.5, diff[..., 0] - w, diff[..., 0])
        diff[..., 0] = torch.where(diff[..., 0] < -w * 0.5, diff[..., 0] + w, diff[..., 0])
        diff[..., 1] = torch.where(diff[..., 1] > h * 0.5, diff[..., 1] - h, diff[..., 1])
        diff[..., 1] = torch.where(diff[..., 1] < -h * 0.5, diff[..., 1] + h, diff[..., 1])
        
        dist_sq_objs = torch.sum(diff**2, dim=2) # (N, T)
        
        # 4. Ray Directions
        # relative angles: range(-fov/2, fov/2)
        # Rays: (1, R)
        if num_rays > 1:
            step = math.radians(fov) / (num_rays - 1)
            offsets = (torch.arange(num_rays, device=device) * step) - math.radians(fov/2)
        else:
            offsets = torch.zeros(1, device=device)
            
        # Agent Angles (N, 1) + Offsets (1, R) -> (N, R)
        ray_angles = angles + offsets.unsqueeze(0)
        
        ray_dirs = torch.stack((torch.cos(ray_angles), torch.sin(ray_angles)), dim=2) # (N, R, 2)
        
        # 5. Projections
        # We need dot product of Ray(N, R, 2) and Diff(N, T, 2)
        # Result: (N, R, T)
        # Einsum: 'n r d, n t d -> n r t'
        proj = torch.einsum('nrd,ntd->nrt', ray_dirs, diff)
        
        # 6. Intersections
        # Perp dist sq = DistSq - Proj^2
        # DistSq (N, T) -> (N, 1, T)
        perp_dist_sq = dist_sq_objs.unsqueeze(1) - (proj ** 2)
        perp_dist_sq = torch.clamp(perp_dist_sq, min=0.0)
        
        rad_sq_exp = t_rad.view(1, 1, -1)**2 # (1, 1, T)
        
        intersects = (perp_dist_sq <= rad_sq_exp) & (proj > 0) & (proj <= max_dist)
        
        # 7. Self Check (Masking)
        # ID check: AgentID (N, 1) vs TargetID (T,).
        # We want to mask where AgentID == TargetID
        # A_ids (N, 1, 1)
        # T_ids (1, 1, T)
        a_ids_exp = ids.unsqueeze(1)
        t_ids_exp = t_ids.view(1, 1, -1)
        
        not_self = (a_ids_exp != t_ids_exp) # (N, 1, T)
        
        visible = (t_type >= 0.4) | ((dist_sq_objs > 1.0) & is_prey)
        valid_intersects = intersects & not_self & visible.unsqueeze(1)
        
        # 8. Hit Distances
        dt = torch.sqrt(torch.clamp(rad_sq_exp - perp_dist_sq, min=0.0))
        hit_dists = proj - dt
        
        # 9. Find Closest
        # Set invalid to inf
        inf_tensor = torch.full_like(hit_dists, float('inf'))
        candidate_dists = torch.where(valid_intersects, hit_dists, inf_tensor)
        
        # Argmin over Targets (dim 2) -> (N, R)
        min_dists, min_indices = torch.min(candidate_dists, dim=2)
        
        # 10. Compile Results
        # Signal = 1 - (dist / max)
        sensor_sigs = torch.zeros_like(min_dists)
        
        valid_hits_mask = min_dists < max_dist
        
        if valid_hits_mask.any():
            # Signals
            sensor_sigs[valid_hits_mask] = 1.0 - (min_dists[valid_hits_mask] / max_dist)
            
            # Types
            # Look up types using flattened indices
            closest_types = t_type[min_indices] # (N, R)
            
            # SIGN LOGIC (Vectorized)
            signs = torch.zeros_like(closest_types)
            
            if is_prey:
                # Prey Signs: Plant(+1), Pred(-1), Wall(-1)
                signs[closest_types < 0.4] = 1.0  # Plant (0.3)
                signs[closest_types > 0.8] = -1.0 # Pred (1.0) & Wall (2.0)
            else:
                # Pred Signs: Prey(+1), Wall(-1), Pred(-0.5)
                # Prey is 0.6
                signs[(closest_types > 0.5) & (closest_types < 0.8)] = 1.0 # Prey
                # Wall is 2.0
                signs[closest_types > 1.5] = -1.0 
                # Other Preds is 1.0
                signs[(closest_types > 0.8) & (closest_types < 1.5)] = -0.5
                
            sensor_sigs = sensor_sigs * signs
            
        return sensor_sigs # (N, R)
