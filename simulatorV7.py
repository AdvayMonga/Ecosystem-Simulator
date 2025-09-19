import math
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy
import random
from typing import Dict



# Simulation Parameters
time = 1000

# Define the Population Class
class Pop:
    def __init__(self, name, np=100, lifespan=10, growk=1, eatk=1, mortk=0.1, carrying_capacity=None, color='black', prey=None):
        self.name = name # name of population
        self.growk = growk  # Growth rate
        self.np = np  # current population
        self.lifespan = lifespan
        self.eatk = eatk  # Consumption rate
        self.mortk = mortk # mortality rate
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
        if remaining_consumption <= 0:
            return already_eaten
        
        active_prey = [prey for prey in self.prey if prey.np > 0]
        
        if not active_prey:
            return already_eaten
        
        new_prey_eaten = 0
        
        for prey_pop in active_prey:
            if sum(prey_pop.gens) <= 0:
                continue
                
            # Calculate how much to consume from this prey species
            prey_ratio = prey_pop.np / sum(prey_pop.np for prey_pop in active_prey)
            target_consumption = remaining_consumption * prey_ratio
            
            # Now that we know how much to eat from this species,
            # we need to distribute it across generations
            
            # Create weighted probabilities for eating from different generations
            gen_weights = []
            for i, gen_size in enumerate(prey_pop.gens):
                if gen_size <= 0:
                    gen_weights.append(0)
                    continue
                    
                # Calculate generation age
                gen_age = len(prey_pop.gens) - i - 1
                lifespan_ratio = gen_age / prey_pop.lifespan if prey_pop.lifespan > 0 else 1
                
                # Vulnerability increases with age (weaker) and decreases for very young (hidden)
                if lifespan_ratio < 0.3:
                    # Very young are somewhat protected (hiding, parental care)
                    vulnerability = 0.5 + lifespan_ratio * 1.67  # Scales from 0.5 at birth to 1.0 at 30% lifespan
                elif lifespan_ratio > 0.7:
                    # Old individuals are more vulnerable
                    vulnerability = 1.0 + (lifespan_ratio - 0.7) * 1.0  # Scales from 1.0 to 1.3 for oldest
                else:
                    # Prime adults have baseline vulnerability
                    vulnerability = 1.0
                    
                # Weight combines generation size and vulnerability
                weight = gen_size * vulnerability
                gen_weights.append(weight)
            
            # Normalize weights to create probability distribution
            total_weight = sum(gen_weights)
            gen_probs = [w/total_weight if total_weight > 0 else 0 for w in gen_weights]
            
            # Distribute target consumption across generations
            prey_species_eaten = 0
            
            # Continue until we've consumed enough or run out of prey
            remaining_species_consumption = target_consumption
            while remaining_species_consumption > 0 and sum(prey_pop.gens) > 0:
                # Select which generation to eat from based on weights
                valid_indices = [i for i, g in enumerate(prey_pop.gens) if g > 0]
                if not valid_indices:
                    break
                    
                valid_probs = [gen_probs[i] for i in valid_indices]
                # Normalize valid probabilities
                valid_probs_sum = sum(valid_probs)
                if valid_probs_sum <= 0:
                    break
                    
                valid_probs = [p/valid_probs_sum for p in valid_probs]
                
                try:
                    gen_index = numpy.random.choice(valid_indices, p=valid_probs)
                except ValueError:
                    # If probabilities don't sum to 1 due to floating point error
                    gen_index = random.choice(valid_indices)
                
                # Determine how much to eat from this generation
                eat_amount = min(prey_pop.gens[gen_index], math.ceil(remaining_species_consumption))
                prey_pop.gens[gen_index] -= eat_amount
                
                prey_species_eaten += eat_amount
                remaining_species_consumption -= eat_amount
            
            # Update prey population total
            prey_pop.np = sum(prey_pop.gens)
            
            new_prey_eaten += prey_species_eaten
        
        # If more consumption is needed and some prey was eaten, recurse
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
        
        trophic_level = self.calculate_trophic_level()
        
        # Base consumption need
        base_consumption = self.np * self.eatk
        
        # Implement predator response lag for more realistic cycles
        # Predators don't respond instantly to prey availability
        if len(self.data) > 2:
            # Check if predator population is growing or declining
            if self.is_growing:
                # Growing populations have lagged response (80% effectiveness)
                response_lag = 0.8
            else:
                # Declining populations hunt more efficiently (100% effectiveness)
                response_lag = 1.0
            base_consumption *= response_lag
        
        # Get total prey eaten (this uses your existing consume_prey function)
        prey_eaten = self.consume_prey(base_consumption)
        
        # Apply prey quality factors (animal tissue has higher caloric value)
        caloric_value = 0
        for prey_pop in self.prey:
            if prey_pop.np > 0:
                prey_value = prey_pop.calculate_trophic_level()

                # Calculate proportion this prey makes of total consumption
                prey_proportion = prey_pop.np / sum(p.np for p in self.prey if p.np > 0)
                
                # Add weighted value to total
                caloric_value += prey_value * prey_proportion
        
        # Adjust food factor based on caloric value
        # This gives predators more nutrition from animal prey
        if caloric_value > 0:
            effective_prey_eaten = prey_eaten * caloric_value
        else:
            effective_prey_eaten = prey_eaten
        
        # Calculate and return food factor (capped at 1.0)
        # This represents what fraction of nutritional needs were met
        return max(0, min(1, effective_prey_eaten / base_consumption))
    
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
        
        growth_modifier *= self.growk

        return growth_modifier

    def die(self):

        for gen in range(len(self.gens)):
            # Skip if no individuals in this generation
            if self.gens[gen] <= 0:
                continue
                
            generation_age = len(self.gens) - gen - 1
            
            # Calculate how far through lifespan this generation is (0 to 1+)
            # 0 = young, 1 = at lifespan, >1 = beyond lifespan
            lifespan_progress = generation_age / self.lifespan if self.lifespan > 0 else 1
            
            # Use mortk as base rate and increase with age
            age_factor = 1 + (lifespan_progress**2) 
            mortality_rate = min(0.99, self.mortk * age_factor)  # Cap at 95%
            
            # Skew changes based on age:
            if lifespan_progress < 1:
                shape = 5 - 4 * lifespan_progress
                scale = mortality_rate / shape    
                
                # Generate death percentage from gamma distribution (right-skewed)
                death_percent = min(numpy.random.gamma(shape, scale), mortality_rate)
            else:
                # Left-skewed for old (most deaths near maximum)
                shape = max(0.2, 1 - (lifespan_progress - 1))  # Transitions from 1 to 0.2
                
                # For left skew using inverted beta distribution
                death_percent = mortality_rate * (1 - min(numpy.random.beta(shape, 3), 1.0))
            
            # Apply deaths to this generation
            deaths = math.floor(self.gens[gen] * death_percent)
            self.gens[gen] -= deaths

    def cycle(self):
        
        self.data.append(max(0, self.np))
    
        self.die()
        self.np = sum(self.gens)

        new = 0
        if self.np > 0:
            new = math.floor(self.np * self.calculate_growth_modifier())
                
        self.gens.append(new)
        self.np = sum(self.gens)



# ----------------------------------------------------------------------------------------------------



# Initialize populations (name, np, lifespan, growk, eatk, carrying capacity, color, prey[])
plants = Pop("plants", 10000, 60, 10, 0, 0.1, 1000, 'green')
herbs = Pop("herbs", 5000, 10, 1, 0.1, 0.1, 10000, 'blue', prey=[plants]) 
preds = Pop("preds", 10000, 10, 1, 0.1, 0.1, 10000, 'yellow', prey=[herbs])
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
mortk_range = (0,0.3)

configs: Dict[int, dict] = {}
run_lengths: Dict[int, int] = {}
def find_best(trials):
    for trial in range(trials):

        pop_params: Dict[Pop, list] = {}
        # Reset and create random values for the parameters of interest
        for pop in populations:
            pop.reset()
        for pop in active_populations:
            pop.np = random.randint(initial_range[0], initial_range[1])
            pop.carrying_capacity = random.randint(carrying_capacity_range[0], carrying_capacity_range[1])
            pop.lifespan = round(random.randint(lifespan_range[0], lifespan_range[1]),3)
            pop.growk = round(random.uniform(growk_range[0], growk_range[1]),5)
            pop.eatk = round(random.uniform(eatk_range[0], eatk_range[1]),5)
            pop.mortk = round(random.uniform(mortk_range[0], mortk_range[1]),4)
            pop_params[pop] = [pop.np, pop.lifespan, pop.growk, pop.eatk, pop.mortk, pop.carrying_capacity]

        stats = (', '.join(pop.get_stats() for pop in populations))
        print(f'START - trial: {trial}, {stats}')

        # Run the simulation and store the run length
        run_length = 0
        while run_length < time:
            alive_count = sum(1 for pop in populations if pop.np > 0)
            pop_sizes = [pop.np for pop in populations if pop.np > 0]
            if alive_count < len(populations):
                break
            total_pop = sum(pop_sizes)
            if any(pop > 0.95 * total_pop for pop in pop_sizes):
                break
            for pop in populations:
                pop.cycle()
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
        pop.cycle()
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






