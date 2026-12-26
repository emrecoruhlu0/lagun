import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np
import math
import config
import time

class Renderer:
    def __init__(self, world):
        self.world = world
        self.selected_agent = None
        
        # FPS Tracking
        self.last_render_time = time.time()
        self.fps_avg = 60.0
        
        # Interactive mode on
        plt.ion()
        self.fig = plt.figure(figsize=(14, 8))
        self.gs = gridspec.GridSpec(3, 2, width_ratios=[3, 1], height_ratios=[1, 1, 1])
        
        # Main Simulation Plot
        self.ax_sim = self.fig.add_subplot(self.gs[:, 0])
        self.ax_sim.set_xlim(0, config.WIDTH)
        self.ax_sim.set_ylim(0, config.HEIGHT)
        self.ax_sim.set_aspect('equal')
        self.ax_sim.set_title("NeuroEcosystem - Click agent to inspect")
        
        # Scatter plots
        self.pred_scat = self.ax_sim.scatter([], [], c='red', s=40, label='Predator', edgecolor='black', zorder=3)
        self.prey_scat = self.ax_sim.scatter([], [], c='cyan', s=20, label='Prey', alpha=1.0, zorder=2)
        # Make plants visible! Lime green, bigger?
        self.plant_scat = self.ax_sim.scatter([], [], c='lime', s=15, label='Plant', marker='o', alpha=0.8, zorder=1)
        
        self.select_circle = plt.Circle((-100, -100), 2.0, color='yellow', fill=False, linewidth=2, zorder=4)
        self.ax_sim.add_patch(self.select_circle)
        
        self.info_text = self.ax_sim.text(0.02, 1.02, '', transform=self.ax_sim.transAxes, fontsize=10)
        self.ax_sim.legend(loc='upper right')
        
        # Brain Plot (Top Right)
        self.ax_brain = self.fig.add_subplot(self.gs[0, 1])
        self.ax_brain.set_title("Agent Brain")
        self.ax_brain.axis('off')
        
        # Stats Plot (Middle Right)
        self.ax_stats = self.fig.add_subplot(self.gs[1, 1])
        self.ax_stats.set_title("Agent Stats")
        self.ax_stats.axis('off')
        self.stats_text = self.ax_stats.text(0.05, 0.95, "No agent selected", transform=self.ax_stats.transAxes, verticalalignment='top', fontsize=10)
        
        # Population History (Bottom Right)
        self.ax_pop = self.fig.add_subplot(self.gs[2, 1])
        self.ax_pop.set_title("Population History")
        self.ax_pop.set_xlabel("Gen")
        self.ax_pop.set_ylabel("Count")
        self.pop_lines = {}
        
        # Event connection
        self.fig.canvas.mpl_connect('button_press_event', self.on_click)
        
        # UI: Speed Slider (Bottom)
        from matplotlib.widgets import Slider
        # Adjust bottom to make room
        plt.subplots_adjust(bottom=0.15)
        
        self.ax_slider = plt.axes([0.2, 0.02, 0.6, 0.03])
        self.speed_slider = Slider(
            self.ax_slider, "Sim Speed", 
            valmin=1, valmax=50, valinit=5, valstep=1,
            color='teal'
        )
        
    def on_click(self, event):
        if event.inaxes != self.ax_sim:
            return
            
        # Find closest agent
        x, y = event.xdata, event.ydata
        min_dist = 5.0 # Click radius
        found = None
             
        all_agents = [p for p in self.world.predators if p.alive] + [p for p in self.world.prey if p.alive]
        
        for agent in all_agents:
            d = np.sqrt((agent.x - x)**2 + (agent.y - y)**2)
            if d < min_dist:
                min_dist = d
                found = agent
        
        self.selected_agent = found
        if found:
            print(f"Selected Agent {found.id} ({found.type})")
            
    def render(self, gen_id, step, history):
        preds = [p for p in self.world.predators if p.alive]
        preys = [p for p in self.world.prey if p.alive]
        plants = [p for p in self.world.plants if p.alive]
        
        # Update offsets
        if preds:
            self.pred_scat.set_offsets(np.c_[[p.x for p in preds], [p.y for p in preds]])
        else:
            self.pred_scat.set_offsets(np.zeros((0, 2)))
            
        if preys:
            self.prey_scat.set_offsets(np.c_[[p.x for p in preys], [p.y for p in preys]])
        else:
            self.prey_scat.set_offsets(np.zeros((0, 2)))
            
        if plants:
            self.plant_scat.set_offsets(np.c_[[p.x for p in plants], [p.y for p in plants]])
        else:
            self.plant_scat.set_offsets(np.zeros((0, 2)))
            
        # Draw Sound Sources (Circles)
        if hasattr(self, 'sound_scat'):
            self.sound_scat.remove()
        
        if self.world.sound_sources:
            sounds_xy = np.array([[s[0], s[1]] for s in self.world.sound_sources])
            # Increased alpha to 0.6 for better visibility
            self.sound_scat = self.ax_sim.scatter(sounds_xy[:, 0], sounds_xy[:, 1], c='white', s=300, alpha=0.6, edgecolors='blue', linewidths=1.5, zorder=0)
        else:
            self.sound_scat = self.ax_sim.scatter([], [], c='white')
             
        # Draw Walls (New)
        if hasattr(self, 'wall_patches'):
            for patch in self.wall_patches: patch.remove()
            pass
        self.wall_patches = []
        
        import matplotlib.patches as patches
        for w in self.world.walls:
            rect = patches.Rectangle((w.x, w.y), w.width, w.height, linewidth=1, edgecolor='#404040', facecolor='#606060', zorder=0)
            self.ax_sim.add_patch(rect)
            self.wall_patches.append(rect)

        # Pheromones (Just a hint text or background color if intense?)
        # Full grid render is too slow for scatter update loop.
        # Let's just create a new scatter for "strong pheromone points"
        if hasattr(self, 'ph_scat'):
            self.ph_scat.remove()
            
        # Sample high pheromone points
        # Only show if meaningful
        if np.max(self.world.pheromone_grid) > 0.5:
            # Get indices where > 0.5
            ys, xs = np.where(self.world.pheromone_grid > 0.5)
            if len(xs) > 0:
                # Convert grid coords to world coords
                px = xs * self.world.ph_scale + (self.world.ph_scale/2)
                py = ys * self.world.ph_scale + (self.world.ph_scale/2)
                # Purple squares, increased alpha
                self.ph_scat = self.ax_sim.scatter(px, py, c='purple', s=40, alpha=0.6, marker='s', zorder=0, label='Pheromone')
            else:
                self.ph_scat = self.ax_sim.scatter([], [], c='purple')
        else:
            self.ph_scat = self.ax_sim.scatter([], [], c='purple')
        
        # Calculate FPS
        current_time = time.time()
        dt = current_time - self.last_render_time
        if dt > 0:
            fps = 1.0 / dt
            self.fps_avg = 0.9 * self.fps_avg + 0.1 * fps # Smooth
        self.last_render_time = current_time
            
        self.info_text.set_text(f"FPS: {self.fps_avg:.1f} | Time: {step} | Pred: {len(preds)} Prey: {len(preys)} Plant: {len(plants)}")
        
        # Update Population Graph
        if history and len(history['gen']) > 0:
            self.ax_pop.clear()
            self.ax_pop.set_title("Population History", fontsize=10)
            self.ax_pop.plot(history['gen'], history['pred_pop'], c='red', label='Pred')
            self.ax_pop.plot(history['gen'], history['prey_pop'], c='cyan', label='Prey')
            if 'plant_pop' in history:
                self.ax_pop.plot(history['gen'], history['plant_pop'], c='lime', label='Plant', alpha=0.5)
            self.ax_pop.legend(loc='upper right', fontsize='small')
            self.ax_pop.grid(True, alpha=0.3)
        
        # Clear previous sense lines
        
        # Clear previous sense lines
        [line.remove() for line in self.ax_sim.lines]
        
        if getattr(self, 'range_circle', None) is not None:
            self.range_circle.remove()
            self.range_circle = None
        # Update Selection
        if self.selected_agent and self.selected_agent.alive:
            self.select_circle.center = (self.selected_agent.x, self.selected_agent.y)
            self.update_inspector(self.selected_agent)
            self.draw_senses(self.selected_agent)
        else:
            self.select_circle.center = (-100, -100) # Hide
            if self.selected_agent and not self.selected_agent.alive:
                 self.stats_text.set_text(f"Agent {self.selected_agent.id} DIED.")
                 self.ax_brain.clear()
                 self.ax_brain.axis('off')
                 self.ax_brain.set_title("Agent Brain (Dead)")

        self.fig.canvas.draw_idle()
        self.fig.canvas.flush_events()

    def draw_senses(self, agent):
        fov, rng, num_rays = agent.fov, agent.sight, agent.rays
        start_angle = agent.angle - math.radians(fov / 2)
        step_angle = math.radians(fov) / (num_rays - 1) if num_rays > 1 else 0
        
        # For strict visual accuracy, we might want to ask World for 'hit points'
        # But for simpler visual, lets just draw the fan.
        # Ideally, colored by what it hit, but that requires re-casting.
        # Let's call world.cast_rays again for visual debugging? It's expensive but fine for 1 agent.
        
        # Or just draw lines indicating FOV
        for i in range(num_rays):
            angle = start_angle + (i * step_angle)
            dx = math.cos(angle) * rng
            dy = math.sin(angle) * rng
            
            self.ax_sim.plot([agent.x, agent.x + dx], [agent.y, agent.y + dy], c='yellow', alpha=0.2, lw=0.5)

        # Draw View Radius Ring (Max Range)
        circle = plt.Circle((agent.x, agent.y), rng, color='white', fill=False, linestyle='--', alpha=0.1)
        self.ax_sim.add_patch(circle)
        
        self.range_circle = circle

    def update_inspector(self, agent):
        # Stats
        stats = f"ID: {agent.id} ({agent.type.upper()})\n"
        stats += f"Health: {agent.energy:.0f}/{config.ENERGY_MAX}\n"
        stats += "-" * 20 + "\n"
        stats += f"Age: {agent.age}/{agent.max_age:.0f}\n"
        stats += f"Mut.Rate: {agent.mutation_rate:.3f}\n"
        stats += "-" * 20 + "\n"
        
        if agent.type == 'predator':
            stats += f"Kills: {agent.kills}\n"
        else:
            stats += f"Time Alive: {agent.survival_time}\n"
            
        self.stats_text.set_text(stats)
        self.stats_text.set_fontsize(11)
        
        # Brain Visualization
        inputs = agent.sense(self.world)
        # Brain forward? Agent might not have run this frame if paused, but harmless to run again
        agent.brain.forward(inputs) 
        # We need access to internal brain state or just topology?
        # Let's draw topology.
        self.draw_brain(agent.brain)

    def draw_brain(self, brain):
        self.ax_brain.clear()
        self.ax_brain.axis('off')
        self.ax_brain.set_title(f"Brain: {len(brain.nodes)} Nodes, {len(brain.connections)} Conns", fontsize=10)
        self.ax_brain.set_ylim(0, 1)
        self.ax_brain.set_xlim(0, 1)
        
        # Layout: Inputs Left, Outputs Right, Hidden Middle (Random/Force Layout?)
        # Simple Layered Layout
        
        pos = {}
        inputs = list(range(brain.input_size))
        outputs = list(range(brain.input_size, brain.input_size + brain.output_size))
        hidden = [n for n in brain.nodes if n not in inputs and n not in outputs]
        
        # Position Inputs
        dy = 1.0 / (len(inputs) + 1)
        for i, node in enumerate(inputs):
            pos[node] = (0.1, 1.0 - (i + 1) * dy)
            self.ax_brain.add_patch(plt.Circle(pos[node], 0.03, color='blue', ec='black'))
            self.ax_brain.text(0.05, pos[node][1], f"I{i}", fontsize=6, ha='right')

        # Position Outputs
        dy = 1.0 / (len(outputs) + 1)
        for i, node in enumerate(outputs):
            pos[node] = (0.9, 1.0 - (i + 1) * dy)
            self.ax_brain.add_patch(plt.Circle(pos[node], 0.03, color='red', ec='black'))
            self.ax_brain.text(0.95, pos[node][1], f"O{i}", fontsize=6, ha='left')

        # Position Hidden (Random Cloud in middle)
        for i, node in enumerate(hidden):
            # Seed based on node id for stability
            rng = np.random.default_rng(node)
            pos[node] = (rng.uniform(0.3, 0.7), rng.uniform(0.1, 0.9))
            self.ax_brain.add_patch(plt.Circle(pos[node], 0.02, color='gray', ec='black'))

        # Draw Connections
        for (u, v), w in brain.connections.items():
            if u in pos and v in pos:
                p1 = pos[u]
                p2 = pos[v]
                color = 'green' if w > 0 else 'red'
                width = min(3, max(0.5, abs(w)))
                self.ax_brain.plot([p1[0], p2[0]], [p1[1], p2[1]], c=color, lw=width, alpha=0.6)
                
    def get_steps_per_frame(self):
        return int(self.speed_slider.val)
        
    def close(self):
        plt.close(self.fig)
