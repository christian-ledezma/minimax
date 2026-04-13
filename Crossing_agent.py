import matplotlib.pyplot as plt
import random

class Crossing_agent:
    def __init__(self, population_size = 10, gene_length = 10):
        self.population_size = population_size
        self.gene_length = gene_length
        self.population = self.generate_initial_population()
        self.population_fitted = []

    def generate_initial_population(self):
        population = []
        for _ in range(self.population_size):
            individual = [random.randint(1, 10) for _ in range(self.gene_length)]
            population.append(individual)
            # print(individual)
        return population


    def get_fitness(self, individual):
        return 7 * (individual[7]) - (7 - individual[2]) * 3 - (2 * individual[0] - individual[6]**2) - abs(individual[2] - individual[6]) + individual[5]
    
    def fit_population(self):
        self.population_fitted = [self.get_fitness(individual) for individual in self.population]
    
    def select_k_candidate_with_weighted_roulette_without_reposition(self, k = 3):
        fitness_values = self.population_fitted
        population_copy = self.population.copy()
        selected_individuals = []
        for _ in range(k):
            total_fitness = sum(fitness_values)
            if total_fitness == 0:
                return random.choice(self.population)
            selection_probs = [fitness / total_fitness for fitness in fitness_values]
            
            selected_individual = random.choices(population_copy, weights=selection_probs, k=1)[0]
            selected_individuals.append(selected_individual)
            population_copy.remove(selected_individual)
            fitness_values.remove(self.get_fitness(selected_individual))
        return selected_individuals
    
    def get_cross_over_genes(self, parent1, parent2, cut_points):
        child1 = parent1.copy()
        child2 = parent2.copy()
        for i in range(len(cut_points)):
            if i % 2 == 0:
                child1[cut_points[i]:cut_points[i+1] if i+1 < len(cut_points) else None] = parent2[cut_points[i]:cut_points[i+1] if i+1 < len(cut_points) else None]
            else:
                child2[cut_points[i]:cut_points[i+1] if i+1 < len(cut_points) else None] = parent1[cut_points[i]:cut_points[i+1] if i+1 < len(cut_points) else None]
        return child1, child2

    def k_cuts_crossover(self, parents, k = 2):
        cut_points = sorted(random.sample(range(1, self.gene_length), k))
        childs = []
        for i in range(len(parents)):
            for j in range(i+1, len(parents)):
                print("CRUZANDO: ", parents[i], " CON ", parents[j])
                parent1 = parents[i].copy()
                parent2 = parents[j].copy()
                child1, child2 = self.get_cross_over_genes(parent1, parent2, cut_points)
                childs.extend([child1, child2])
        return childs


        
    
    def generate_new_generation(self, selected_individuals = 3, number_of_cuts = 3):
        parents = self.select_k_candidate_with_weighted_roulette_without_reposition(selected_individuals)
        childs = self.k_cuts_crossover(parents, number_of_cuts)
        self.population = childs
        self.fit_population()
        return childs

    def mutate_individual(self, individual, mutation_rate = 0.1):
        for i in range(len(individual)):
            if random.random() < mutation_rate:
                pos1, pos2 = random.sample(range(len(individual)), 2)
                individual[pos1], individual[pos2] = individual[pos2], individual[pos1]
        return individual
        # if random.random() < mutation_rate:
        #     pos1, pos2 = random.sample(range(len(individual)), 2)
        #     individual[pos1], individual[pos2] = individual[pos2], individual[pos1]
        # return individual

    def plot_k_generations(self, generations = 10, k = 3):
        fitness_history = []
        for _ in range(generations):
            self.generate_new_generation(selected_individuals=6, number_of_cuts=3)
            if _ > 11:
                pos = random.randint(0, len(self.population) - 1)
                new_gen = self.mutate_individual(self.population[pos], mutation_rate=0.1)
                self.population.remove(self.population[pos])
                self.population.append(new_gen)
                self.fit_population()
            print(f"Generation {_+1}:")
            for individual, fitness in zip(self.population, self.population_fitted):
                print(f"Individual: {individual}, Fitness: {fitness}")
            fitness_history.append(max(self.population_fitted))
        plt.plot(range(1, generations + 1), fitness_history)
        plt.xlabel('Generation')
        plt.ylabel('Best Fitness')
        plt.title('Best Fitness Over Generations')
        plt.show()
# print(generate_initial_population())
agente = Crossing_agent(100)
agente.fit_population()
# for individual, fitness in zip(agente.population, agente.population_fitted):
#     print(f"Individual: {individual}, Fitness: {fitness}")
# # print(agente.select_k_candidate_with_weighted_roulette_without_reposition())
# print(agente.generate_new_generation())
# for individual, fitness in zip(agente.population, agente.population_fitted):
#     print(f"Individual: {individual}, Fitness: {fitness}")
# print(agente.generate_new_generation())
# for individual, fitness in zip(agente.population, agente.population_fitted):
#     print(f"Individual: {individual}, Fitness: {fitness}")

agente.plot_k_generations(100, 3)