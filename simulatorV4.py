import math
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import random
from typing import Dict


# Simulation Parameters
time = 1000

# Define the Population Class
class Pop:
    def __init__(self, name, np, lifespan, growk, eatk, color, prey=None):
        self.name = name # name of population
        self.growk = growk  # Growth rate
        self.np = np  # current population
        self.lifespan = lifespan
        self.eatk = eatk  # Consumption rate
        self.color = color  # Line color for plotting
        self.data = [np]  # Stores population size over time
        self.gens = [np] # Stores the population created each generation 
        self.initial_pop = self.np
        self.prey = prey if prey else []

    def reset(self):
        self.data.clear()
        self.gens.clear()
        self.np = self.initial_pop
        self.data = [self.initial_pop]
        self.gens = [self.initial_pop]
    
    def get_stats(self):
        stats = f'({self.growk},{self.eatk})'
        return stats

    def gen(self):
        # Natural death from lifespan limit
        dead = 0
        if len(self.gens) >= self.lifespan:
            dead = self.gens[-self.lifespan]
            self.np = max(0, self.np - dead)
    
        # Initialize values
        new = 0
        food_factor = 0
        
        if self.np > 0:
            if self.prey:
                # This is a consumer (herbivore or predator)
                # Get the baseline consumption needs
                base_consumption = self.np * self.eatk
                
                # Track how much prey was actually consumed
                prey_eaten = 0
                for prey_pop in self.prey:
                    if prey_pop.np > 0:  # Only eat if prey exists
                        eat_amount = min(prey_pop.np, math.ceil(base_consumption))
                        prey_pop.np = max(0, prey_pop.np - eat_amount)  # Reduce prey population
                        prey_eaten += eat_amount
                
                # Calculate food factor with diminishing returns
                if base_consumption > 0 and any(prey_pop.np > 0 for prey_pop in self.prey):
                    raw_ratio = prey_eaten / base_consumption
                    food_factor = max(0, min(1, math.sqrt(raw_ratio)))  # Square root provides diminishing returns
                else:
                    food_factor = 0
            else:
                # This is a producer (plant) - implement carrying capacity
                carrying_capacity = 30000  # Maximum sustainable population
                food_factor = max(0, min(1, 1 - (self.np / carrying_capacity)))
            
            # Ensure food_factor is valid (not NaN)
            if math.isnan(food_factor):
                food_factor = 0
                
            # Calculate new population growth
            new = math.floor(self.np * self.growk * food_factor)
                
        self.gens.append(new)
        self.np += new
        self.data.append(max(0, self.np))

        #print(f"{self.name}({len(self.gens)}): {self.np},{food_factor},{new},{dead}")


# Initialize populations (np, lifespan, growk, eatk, color, prey=[])
plants = Pop("plants", 100, 60, 4, 0, 'green')
herbs = Pop("herbs", 500, 10, 10, 1, 'blue', prey=[plants]) 
preds = Pop("preds", 200, 7, 1.7, 0.01, 'black', prey=[herbs])
populations = [plants, herbs, preds]

def sort_populations(pops):
    active_pops = []
    passive_pops = []
    for pop in pops:
        if pop.prey!=[]:
            active_pops.append(pop)
        else:
            passive_pops.append(pop)
    return active_pops, passive_pops



active_populations = sort_populations(populations)[0]
passive_populations = sort_populations(populations)[1]


growk_range = (1,5)
eatk_range = (0.1,3)

configs: Dict[int, dict] = {}
run_lengths: Dict[int, int] = {}
def find_best(trials):
    for trial in range(trials):

        pop_params: Dict[Pop, list] = {}
        # Reset and create random values for the parameters of interest
        for pop in populations:
            pop.reset()
        for pop in active_populations:    
            pop.growk = random.uniform(growk_range[0], growk_range[1])
            pop.eatk = random.uniform(eatk_range[0],eatk_range[1])
            pop_params[pop] = [pop.growk, pop.eatk]

        stats = (', '.join(pop.get_stats() for pop in populations))
        print(f'START - trial: {trial}, {stats}')

        # Run the simulation and store the run length
        run_length = 0
        while run_length < time:
            alive_count = sum(1 for pop in active_populations if pop.np > 0)
            if alive_count < 1:
                break
            for pop in populations:
                pop.gen()
            run_length += 1        

        configs[trial] = pop_params.copy()
        run_lengths[trial] = run_length

        print(f'END - trial: {trial}, length: {run_length}')

    best_trial = (max(run_lengths, key=run_lengths.get))
    return configs[best_trial]

def set_params(params):
    for pop in params:
        pop.growk = params[pop][0]
        pop.eatk = params[pop][1]
    return
    

best_config = find_best(100)
set_params(best_config)

print(f'best: {best_config}')

#clear for plotting
for pop in populations:
    pop.reset()

#PLOTTING
# Create figure and two axes
fig, ax1 = plt.subplots()
ax2 = ax1.twinx()

t_data = []  # Shared X-axis


# Dictionary to store population lines dynamically
lines: dict[Pop, plt.Line2D] = {}
 
# Initialize Plot with Lines 
for pop in active_populations:
    lines[pop] = ax1.plot([], [], color=pop.color, marker=',', label=f"Pop {pop.name}")[0]

# Initialize Plot with Lines 
for pop in passive_populations:
    lines[pop] = ax2.plot([], [], color=pop.color, marker=',', label=f"Pop {pop.name}")[0]



# Initialize Function
def init():    
    ax1.set_ylabel("Population Size")  # Left Y-axis label
    t_data.append(0)
    return list(lines.values())

def update(tick):
    t_data.append(tick)

    if(all(pop.np == 0 for pop in active_populations)):
        ani.event_source.stop()  # Stops the animation
        return None

    # Update each population
    for pop in populations:
        pop.gen()
        lines[pop].set_data(t_data, pop.data) 

    # Calculate max values for each axis to set appropriate limits
    max_active = max([max(pop.data) for pop in active_populations if pop.data], default=1)
    max_passive = max([max(pop.data) for pop in passive_populations if pop.data], default=1)

    # Set axis limits
    ax1.set_xlim(0, tick+1)
    ax1.set_ylim(0, max_active * 1.1)  # Active populations
    ax2.set_ylim(0, max_passive * 1.1)  # Producer populations

    # Color the y-axis labels to match the populations
    ax1.tick_params(axis='y', colors='tab:blue')
    ax2.tick_params(axis='y', colors='tab:green')

    # Add a grid for better readability
    ax1.grid(True, linestyle='--', alpha=0.7)


    return list(lines.values())

# Create separate legends for each axis
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()

# Position the legends appropriately
ax1.legend(lines1, labels1, loc='upper left')
ax2.legend(lines2, labels2, loc='upper right')

# Create Animation (Passing Only Update Function)
ani = animation.FuncAnimation(fig, update, frames=range(1, time), init_func=init, interval=50, blit=False, repeat=False)

# Add legends to both axes
ax1.legend(loc='upper left')

plt.show()







