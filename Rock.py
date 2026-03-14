import random
import numpy as np


class Rock:
    def __init__(self, id_num):
        self.id_num = id_num
        self.extracted = False
        self.__Set_Contents()
        self.__Set_Grid_Location()

        return

    def __Set_Contents(self):
        #Define the probabilities of selecting each type
        slag_chance = 0.54              #54% chance for slag
        common_chance = 0.3             #30% chance for common gem
        rare_chance = 0.1               #10% chance for rare gem
        very_rare_chance = 0.05         #5% chance for very rare gem
        legendary_chance = 0.01         #1% chance for legendary gem

        weights = [slag_chance, common_chance, rare_chance, very_rare_chance, legendary_chance]
        cum_weights = [0] + list(np.cumsum(weights))
        #print(cum_weights)

        content_types = ["Slag",
                         "Common Gem",
                         "Rare Gem",
                         "Very Rare Gem",
                         "Legendary Gem"]

        #Select a random float: 0.0 <= x < 1.0
        rand_num = random.random()

        #Make a weighted choice to determine the contents of the rock
        for i,j in zip(range(5), range(1,6)):
            if (cum_weights[i] <= rand_num < cum_weights[j]):
                self.contents = content_types[i]
                break
        return

    def __Set_Grid_Location(self):
        x = random.randrange(0, 10)
        y = random.randrange(0, 10)
        self.grid_location = [x,y]

        #Eventually have list of possible placements

        return

"""
print(Rock)

for i in range(10):
    rock = Rock(i)
    print(rock.id_num, rock.contents, rock.grid_location)
"""