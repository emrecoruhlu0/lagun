import csv
import os
import numpy as np

class MetricsLogger:
    def __init__(self, filepath="metrics.csv"):
        self.filepath = filepath
        self.history = []
        # Remove file if exists to start fresh? Or append? 
        # Usually for a new run we want fresh.
        if os.path.exists(self.filepath):
            os.remove(self.filepath)
            
        self.headers = [
            "gen_id", 
            "pop_predator", "pop_prey",
            "pred_max_fitness", "pred_mean_fitness", "pred_mean_kills",
            "prey_max_fitness", "prey_mean_fitness", "prey_mean_survival"
        ]
        
        # Write headers immediately
        with open(self.filepath, mode='w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(self.headers)
        
    def log_generation(self, gen_id, predators, prey, pred_fitnesses, prey_fitnesses):
        # Calculate stats
        n_pred = len(predators)
        n_prey = len(prey)
        
        if len(pred_fitnesses) > 0:
            pred_max_fit = np.max(pred_fitnesses)
            pred_mean_fit = np.mean(pred_fitnesses)
            pred_mean_kills = np.mean([p.kills for p in predators])
        else:
            pred_max_fit = 0
            pred_mean_fit = 0
            pred_mean_kills = 0
            
        if len(prey_fitnesses) > 0:
            prey_max_fit = np.max(prey_fitnesses)
            prey_mean_fit = np.mean(prey_fitnesses)
            prey_mean_survive = np.mean([p.survival_time for p in prey])
        else:
            prey_max_fit = 0
            prey_mean_fit = 0
            prey_mean_survive = 0
            
        row = [
            gen_id, n_pred, n_prey,
            f"{pred_max_fit:.2f}", f"{pred_mean_fit:.2f}", f"{pred_mean_kills:.2f}",
            f"{prey_max_fit:.2f}", f"{prey_mean_fit:.2f}", f"{prey_mean_survive:.2f}"
        ]
        
        self.history.append(row)
        
        # Print summary to console
        print(f"[Gen {gen_id}] Pred: BestFit={pred_max_fit:.2f}, AvgKills={pred_mean_kills:.2f} | Prey: BestFit={prey_max_fit:.2f}, AvgFit={prey_mean_fit:.2f}")
        
        self.save_to_file(row)

    def save_to_file(self, row):
        with open(self.filepath, mode='a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(row)
