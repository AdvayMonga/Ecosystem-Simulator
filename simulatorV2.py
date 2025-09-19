import math
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import random

# Simulation Parameters
time = 50
food = 100000

# Define the Population Class
class Pop:
    def __init__(self, nb, lifespan, growk, eatk, color, prey=[]):
        self.growk = growk  # Growth rate
        self.nb = nb  # Initial population
        self.lifespan = lifespan
        self.eatk = eatk  # Consumption rate
        self.color = color  # Line color for plotting
        self.data = []  # Stores population size over time
        self.gens = [] # Stores the population created each generation
        self.prey = prey  # List of prey populations

    def gen(self):
        # Natural death from lifespan limit
        if len(self.gens) >= self.lifespan and len(self.gens) > 0:
            self.nb -= self.gens[-self.lifespan]

        # Random Death
        self.nb -= self.nb * random.uniform(0,0.2)            

        # Adaptive scaling based on food availability
        adaptive_constant = max(5, 50 / (self.growk + self.eatk))
        denominator = max(self.nb * self.eatk * adaptive_constant, 1e-6) if self.nb > 0 else 1e-6

        new = 0
        if self.nb > 0:
            if self.prey:
                # Predators eat other populations
                prey_eaten = 0
                for prey_pop in self.prey:
                    if prey_pop.nb > 0:  # Only eat if prey exists
                        # Predators eat based on their own eatk
                        eat_amount = self.nb * (self.eatk + random.uniform(-1,1))
                        prey_pop.nb = max(0, prey_pop.nb - eat_amount)  # Reduce prey population
                        prey_eaten += eat_amount

                
                

                # Predator growth proportional to natural growk & prey left
                if any(prey_pop.nb > 0 for prey_pop in self.prey):
                    food_factor = max(0, min(1, prey_pop.nb / denominator))
                    new = math.floor(self.nb * (self.growk + random.uniform(-1,1)) * food_factor)

            else:
                # Herbivores Only Eat Global Food Source
                global food
                food = max(0, food - self.nb * (self.eatk + random.uniform(-1,1)))  # Reduce global food supply
                food_factor = max(0, min(1, food / denominator))
                new = math.floor(self.nb * (self.growk + random.uniform(-1,1)) * food_factor)

        self.gens.append(new)
        self.nb += new
        self.data.append(max(0,self.nb))


# Initialize populations (nb, lifespan, growk, eatk, color, prey=[])
# (Eat Only Food)
herbs = Pop(1000, 4, 4, 1, 'green')  # Eats food only

# (Eat Only Herbivores)
preds = Pop(100, 12, 2, 3, 'blue', prey=[herbs])  # Eats herbivores only





# Store Populations in a List
populations = [herbs, preds]

# Create figure and two axes
fig, ax1 = plt.subplots()
ax2 = ax1.twinx()  

t_data = []  # Shared X-axis
food_data = []  # Store food levels


# Dictionary to store population lines dynamically
lines = {}

# Initialize Plot with Lines 
for pop in populations:
    lines[pop] = ax1.plot([], [], color=pop.color, marker=',', label=f"Pop {pop.color}")[0]
food_line, = ax2.plot([], [], 'r-', marker=',', label="Food Supply")



# Initialize Function
def init():    
    ax1.set_ylabel("Population Size")  # Left Y-axis label
    ax2.set_ylabel("Food Supply", color='red')  # Right Y-axis label
    
    return list(lines.values()) + [food_line]

def update(tick):
    t_data.append(tick)
    # Update food supply 
    if len(food_data) < len(t_data):  # Ensure food data is in sync with time
        food_data.append(food)

    # Update each population
    for pop in populations:
        pop.gen()
        if len(pop.data) < len(t_data):
            pop.data.append(pop.nb)
        lines[pop].set_data(t_data, pop.data) 

    # Update food supply
    food_line.set_data(t_data, food_data)

    # Adjust Y-axis limits
    max_population = max([max(pop.data) for pop in populations if pop.data], default=1)
    max_food = max(food_data, default=1)
    

    ax1.set_xlim(0, tick+1)
    ax2.set_xlim(0, tick+1)

    ax1.set_ylim(-(max_population*0.05), max_population * 1.3)  # Adjust population axis
    ax2.set_ylim(-(max_food*0.05), max_food * 1.3)  # Adjust food axis


    return list(lines.values()) + [food_line]

# Create Animation (Passing Only Update Function)
ani = animation.FuncAnimation(fig, update, frames=range(1, time), init_func=init, interval=50, blit=False, repeat=False)

# Add legends to both axes
ax1.legend(loc='upper left')
ax2.legend(loc='upper right')

plt.show()
