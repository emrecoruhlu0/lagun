import numpy as np
import config
from agents import Predator, Prey

class EvolutionEngine:
    def __init__(self):
        pass

    def calculate_fitness(self, agent):
        """
        Calculate fitness based on config parameters.
        """
        if agent.type == 'predator':
            # Fitness = Kills + Energy Bonus
            score = (agent.kills * config.KILL_REWARD) 
            score += (agent.energy / config.ENERGY_MAX) * 10.0 # sustain bonus
            return max(0, score)
        
        elif agent.type == 'prey':
            # Fitness = Survival Time - Catch Penalty
            # If survival_time is ticks alive:
            score = (agent.survival_time * config.SURVIVE_REWARD)
            if hasattr(agent, 'times_caught'):
                score -= (agent.times_caught * config.CAUGHT_PENALTY)
            return max(0, score)
        
        return 0

    def evolve_population(self, agents):
        """
        Takes a list of agents (Predators or Prey only), returns new list of agents for next gen.
        And returns list of fitness values for stats.
        """
        if not agents:
            return [], []

        # 1. Calculate fitness
        indexed_fitness = []
        for agent in agents:
            fit = self.calculate_fitness(agent)
            indexed_fitness.append((agent, fit))
            
        # 2. Sort descending
        indexed_fitness.sort(key=lambda x: x[1], reverse=True)
        
        fitnesses = [x[1] for x in indexed_fitness]
        sorted_agents = [x[0] for x in indexed_fitness]
        
        pop_size = len(agents)
        n_elites = int(pop_size * config.ELITISM_PCT)
        if n_elites < 1: n_elites = 1
        
        new_agents = []
        
        # 3. Elitism
        for i in range(n_elites):
            parent = sorted_agents[i]
            # Copy parent
            child = self.create_child(parent)
            new_agents.append(child)
            
        # 4. Reproduction (Selection + Mutation)
        # Selection pool: Top 50%
        pool_size = int(pop_size * 0.5)
        if pool_size < 1: pool_size = 1
        parents_pool = sorted_agents[:pool_size]
        
        while len(new_agents) < pop_size:
            # Pick random parent
            parent = parents_pool[np.random.randint(pool_size)]
            child = self.create_child(parent)
            # Mutate
            child.brain.mutate()
            new_agents.append(child)
            
        return new_agents, fitnesses

    def create_child(self, parent):
        # Create new instance with copied brain
        angle = 0
        x, y = 0, 0 # Will be reset
        
        if parent.type == 'predator':
            child = Predator(0, x, y, angle)
        else:
            child = Prey(0, x, y, angle)
            
        child.brain = parent.brain.copy()
        return child
