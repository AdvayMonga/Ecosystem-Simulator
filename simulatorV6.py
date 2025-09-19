import math
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import random
from typing import Dict


# Simulation Parameters
time = 1000

# Define the Population Classx  
class Pop:
    def __init__(self, name, np=100, lifespan=10, growk=1, eatk=1, carrying_capacity=None, color='black', prey=None):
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

        trophic_level = self.calculate_trophic_level()
        if carrying_capacity is None:
            self.carrying_capacity = 10 ** (10/trophic_level)
        else:
            self.carrying_capacity = carrying_capacity

    def reset(self):
        self.data.clear()
        self.gens.clear()
        self.np = self.initial_pop
        self.data = [self.initial_pop]
        self.gens = [self.initial_pop]
    
    def get_stats(self):
        stats = f'({self.initial_pop},{self.lifespan},{self.growk},{self.eatk},{self.carrying_capacity})'
        return stats
    
    def is_growing(self):
        if len(self.data) > 1:
            if self.data[-1]>self.data[-2]:
                return True
        return False
    
    def calculate_trophic_level(self):
        if not self.prey:
            return 1  # Producer
        
        max_prey_level = 0
        for prey in self.prey:
            prey_level = prey.calculate_trophic_level()
            max_prey_level = max(max_prey_level, prey_level)
        
        return max_prey_level + 1 

    def consume_prey(self, remaining_consumption, already_eaten=0):
        # total available prey
        total_prey = sum(prey_pop.np for prey_pop in self.prey)
        
        if total_prey <= 0 or remaining_consumption <= 0:
            return already_eaten
        
        new_prey_eaten = 0
        for prey_pop in self.prey:
            if prey_pop.np > 0:
                prey_ratio = prey_pop.np / total_prey
                target_consumption = remaining_consumption * prey_ratio
                eat_amount = min(prey_pop.np, math.ceil(target_consumption))
                prey_pop.np = max(0, prey_pop.np - eat_amount)
                new_prey_eaten += eat_amount
        
        # If more consumption is needed:
        if new_prey_eaten > 0 and new_prey_eaten < remaining_consumption:
            return self.consume_prey(
                remaining_consumption - new_prey_eaten, 
                already_eaten + new_prey_eaten
            )
        else:
            return already_eaten + new_prey_eaten

    def consume_food(self):
        if not self.prey or self.np <= 0:
            return 0
        
        base_consumption = self.np * self.eatk
        prey_eaten = self.consume_prey(base_consumption)

        return max(0, min(1, prey_eaten / base_consumption))
    
    

    def calculate_growth_modifier(self):
        if self.np <= 0:
            return 0
        
        trophic_level = self.calculate_trophic_level()

        if self.prey:  # Consumer
            food_factor = self.consume_food()
            energy_efficiency = 0.3 ** (trophic_level - 1)
            capacity_factor = max(0, min(1, 1 - (self.np / max(1, self.carrying_capacity))))
            growth_modifier = (food_factor * capacity_factor) * energy_efficiency

        else:  # Producer
            growth_modifier = max(0, min(1, 1 - (self.np / (self.carrying_capacity + 1))))
            
        return growth_modifier

    def gen(self):
        # Natural death from lifespan limit
        dead = 0
        if len(self.gens) >= self.lifespan:
            dead = self.gens[-self.lifespan]
            self.np = max(0, self.np - dead)
        
        #Random Death
        self.np -= math.floor(self.np * random.uniform(0,0.05))          
        
        new = 0
        if self.np > 0:
            growth_modifier = self.calculate_growth_modifier()
            new = math.floor(self.np * self.growk * growth_modifier)
                
        self.gens.append(new)
        self.np += new
        self.data.append(max(0, self.np))

        #print(f"{self.name}({len(self.gens)}): {self.np},{food_factor},{new},{dead}")








# Initialize populations (name, np, lifespan, growk, eatk, carrying capacity, color, prey[])
plants = Pop("plants", 10000, 60, 10, 0, 1000, 'green')
herbs = Pop("herbs", 5000, 10, 1, 0.1, 10000, 'blue', prey=[plants]) 
#omnis = Pop("omnis", 5000, 10, 1, 0.1, 10000, "purple", prey=[herbs, plants])
preds = Pop("preds", 10000, 10, 1, 0.1, 10000, 'yellow', prey=[herbs])
#apex = Pop("apex", 1000, 10, 1, 0.1, 10000, "red", prey=[herbs,preds,omnis])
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

max_trophic_level = 0
for pop in populations:
    if  pop.calculate_trophic_level() > max_trophic_level:
        max_trophic_level = pop.calculate_trophic_level()

carrying_capacity_range = (10000, 100000) 
initial_range = (100, 1000)
lifespan_range = (5, 20) 
growk_range = (0.5, 3.0)  
eatk_range = (0.001, 0.05)

configs: Dict[int, dict] = {}
run_lengths: Dict[int, int] = {}
def find_best(trials):
    for trial in range(trials):

        pop_params: Dict[Pop, list] = {}
        # Reset and create random values for the parameters of interest
        for pop in populations:
            pop.reset()
        for pop in active_populations:
            pop.np = random.randint(initial_range[0],initial_range[1])
            pop.carrying_capacity = random.randint(carrying_capacity_range[0],carrying_capacity_range[1])
            pop.lifespan = round(random.randint(lifespan_range[0], lifespan_range[1]),3)
            pop.growk = round(random.uniform(growk_range[0], growk_range[1]),5)
            pop.eatk = round(random.uniform(eatk_range[0],eatk_range[1]),5)
            pop_params[pop] = [pop.np, pop.lifespan, pop.growk, pop.eatk, pop.carrying_capacity]

        stats = (', '.join(pop.get_stats() for pop in populations))
        print(f'START - trial: {trial}, {stats}')

        # Run the simulation and store the run length
        run_length = 0
        # In find_best, change your evaluation criteria
        while run_length < time:
            alive_count = sum(1 for pop in populations if pop.np > 0)
            pop_sizes = [pop.np for pop in populations if pop.np > 0]
            if alive_count < len(populations):
                break
            total_pop = sum(pop_sizes)
            if any(pop > 0.95 * total_pop for pop in pop_sizes):
                break
            for pop in populations:
                pop.gen()
            run_length += 1       

        configs[trial] = pop_params.copy()
        run_lengths[trial] = run_length

        print(f'END - trial: {trial}, length: {run_length}')
        

    best_trial = (max(run_lengths, key=run_lengths.get))
    print(f'BEST TRIAL: {best_trial}, length: {run_lengths[best_trial]}')
    return configs[best_trial]




















def set_params(params):
    for pop in params:
        pop.np = params[pop][0]
        pop.lifespan = params[pop][1]
        pop.growk = params[pop][2]
        pop.eatk = params[pop][3]
        pop.carrying_capacity = params[pop][4]

    return
    

best_config = find_best(100)

for pop in best_config:
    print(f'{pop.name}:{pop.get_stats()}')
set_params(best_config)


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
    ax1.set_xlim(0, tick)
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






