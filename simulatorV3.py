import math
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import random

# Simulation Parameters
time = 100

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

        self.prey = prey if prey else []
    def gen(self):

        # Natural death from lifespan limit
        dead = 0
        if len(self.gens) >= self.lifespan:
            dead = self.gens[-self.lifespan]
            self.np = max(0, self.np - dead)

        # Random Death
        self.np -= self.np * random.uniform(0,0.2)            

        # Adaptive scaling based on food availability
        adaptive_constant = max(5, 50 / (self.growk + self.eatk + 1e-6))
        denominator = max(self.np * self.eatk * adaptive_constant, 1e-6) if self.np > 0 else 1e-6

        new = 0
        food_factor = 0
        if self.np > 0:
            if self.prey:
                prey_eaten = 0
                for prey_pop in self.prey:
                    if prey_pop.np > 0:  # Only eat if prey exists
                        eat_amount = min(prey_pop.np, math.ceil(self.np * (self.eatk + random.uniform(0,1))))
                        prey_pop.np = max(0, prey_pop.np - eat_amount)  # Reduce prey population
                        prey_eaten += eat_amount

                if any(prey_pop.np > 0 for prey_pop in self.prey):
                    food_factor = max(0, min(1, prey_eaten / denominator))
            else:
                food_factor = 1
            new = math.floor(self.np * (self.growk + random.uniform(-1,1)) * food_factor)    
                

        self.gens.append(new)
        self.np += new
        self.data.append(max(0,self.np))

        print(f"{self.name}({len(self.gens)}): {self.np},{food_factor},{new},{dead}")


# Initialize populations (np, lifespan, growk, eatk, color, prey=[])
plants = Pop("plants", 1000, 1000, 3, 0, 'green')
herbs = Pop("herbs", 500, 10, 3, 0.001, 'blue', prey=[plants]) 
preds = Pop("preds", 200, 7, 1.7, 0.01, 'yellow', prey=[herbs])
omnis = Pop("omnis", 100, 8, 2, 0.1, "purple", prey=[herbs, plants])
apex = Pop("apex",10, 20, 1, 0.01, "red", prey=[herbs,preds,omnis])

populations = [preds, omnis, apex]

# Create figure and two axes
fig, ax1 = plt.subplots()

t_data = []  # Shared X-axis


# Dictionary to store population lines dynamically
lines: dict[Pop, plt.Line2D] = {}

# Initialize Plot with Lines 
for pop in populations:
    lines[pop] = ax1.plot([], [], color=pop.color, marker=',', label=f"Pop {pop.name}")[0]



# Initialize Function
def init():    
    ax1.set_ylabel("Population Size")  # Left Y-axis label
    t_data.append(0)
    return list(lines.values())

def update(tick):
    t_data.append(tick)

    # Update each population
    if(all(pop.np == 0 for pop in populations)):
        ani.event_source.stop()  # Stops the animation
        return None
    
    for pop in populations:
        pop.gen()
        lines[pop].set_data(t_data, pop.data) 

    # Adjust Y-axis limits
    max_population = max([max(pop.data) for pop in populations if pop.data], default=1) 

    ax1.set_xlim(0, tick+1)
    ax1.set_ylim(-(max_population*0.005), max_population * 1.3)  # Adjust population axis

    return list(lines.values())

# Create Animation (Passing Only Update Function)
ani = animation.FuncAnimation(fig, update, frames=range(1, time), init_func=init, interval=50, blit=False, repeat=False)

# Add legends to both axes
ax1.legend(loc='upper left')

plt.show()
