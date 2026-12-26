import time
import argparse
import config
import msvcrt # Windows handling
import sys
from world import World
from metrics import MetricsLogger

def main():
    parser = argparse.ArgumentParser(description="NeuroEcosystem Simulation")
    parser.add_argument("--render", action="store_true", help="Start with visualization enabled")
    args = parser.parse_args()
    
    use_render = args.render
    
    # Initialize components
    world = World()
    logger = MetricsLogger()
    
    # History for plotting
    history = {
        'gen': [],
        'pred_pop': [],
        'prey_pop': [],
        'plant_pop': []
    }
    
    renderer = None
    if use_render:
        try:
            from render import Renderer
            renderer = Renderer(world)
            print("Visualization enabled. Press 'V' to toggle.")
        except ImportError as e:
            print(f"Could not import Renderer: {e}")
            use_render = False

    print("Continuous Evolution started.")
    print("Controls:")
    print("  'v': Toggle Visualization")
    print("  'q': Quit")
    
    total_start = time.time()
    step_count = 0
    
    try:
        while True:
            # Determine speed
            steps_per_frame = 1
            if use_render and renderer:
                steps_per_frame = renderer.get_steps_per_frame()
            
            for _ in range(steps_per_frame):
                # 1. Update World
                world.update()
                step_count += 1
                
                # 2. Update History
                if step_count % 50 == 0:
                    history['gen'].append(step_count) # Using step as time
                    history['pred_pop'].append(len(world.predators))
                    history['prey_pop'].append(len(world.prey))
                    history['plant_pop'].append(len(world.plants))
            
            # 3. Check Input
            if msvcrt.kbhit():
                key = msvcrt.getch().decode('utf-8').lower()
                if key == 'q':
                    print("Quitting...")
                    break
                elif key == 'v':
                    use_render = not use_render
                    if use_render:
                        if renderer is None:
                            from render import Renderer
                            renderer = Renderer(world)
                        print("Visuals ON")
                    else:
                        if renderer:
                            renderer.close()
                            renderer = None
                        print("Visuals OFF")

            # 4. Render
            if use_render and renderer:
                try:
                    renderer.render(step_count, step_count, history)
                except Exception as e:
                    import traceback
                    traceback.print_exc()
                    print(f"Render error (window closed?): {e}")
                    use_render = False
                    renderer = None
                        
            # Sleep slightly if headless to not burn CPU? Or run max speed?
            # Max speed is better for evolution.
            
    except KeyboardInterrupt:
        print("\nInterrupted by Ctrl+C")
        
    total_time = time.time() - total_start
    print(f"Simulation finished in {total_time:.2f}s. Total Steps: {step_count}")
    
    if renderer:
        renderer.close()

if __name__ == "__main__":
    main()
