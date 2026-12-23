from .action import Action
from ..model.creature import Creature
from ..model.world import World

class ShootAction(Action):
    
    def execute(self, world: World, creature: Creature, dx: int, dy: int, reach: int, damage: int):
        self._validate_direction(dx, dy)
        
        if creature.x is None or creature.y is None:
            raise ValueError("La criatura no está colocada en el mundo")
        
        if dx == 0 and dy == 0: return

        if reach <= 0:
            raise ValueError("El alcance debe ser mayor que cero")
        
        for step in range(1, reach + 1):
            x = creature.x + dx * step
            y = creature.y + dy * step
            
            if not world.is_inside(x, y): return
            
            cell = world.get_cell(x, y)
            
            if cell.creature is not None:
                target = cell.creature
                target.take_damage(damage)
                
                if not target.is_alive():
                    world.remove_creature(x, y)
            
            if cell.world_object is not None:
                cell.world_object.resource -= damage
                return
            
        cell.terrain.resource -= damage
                
        