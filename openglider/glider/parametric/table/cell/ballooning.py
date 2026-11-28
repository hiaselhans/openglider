import logging
from typing import Literal, Self

from openglider.glider.cell.cell import Cell
from openglider.glider.parametric.table.base import CellTable, Keyword
from openglider.glider.parametric.table.base.dto import DTO
from openglider.glider.parametric.table.base.parser import Parser
from openglider.glider.cell.ballooning_modifier import BallooningModifier, EntryRamp
from openglider.vector.unit import Percentage

logger = logging.getLogger(__name__)


class BallooningRampDTO(DTO):
    """Ramp ballooning from zero at each entry opening to its usual value.

    The ramp_distance is a fraction of the chord measured outward from each
    edge of the opening into the adjacent canopy panel.
    """
    ramp_distance: Percentage

    def get_object(self) -> EntryRamp:
        return EntryRamp(ramp_distance=self.ramp_distance)
    
class BallooningData(DTO):
    ballooning_reference: Literal["local", "cell"]
    merge_factor: float | None
    ballooning_factor: float | None

    def get_object(self)-> Self:
        return self


class BallooningModifierTable(CellTable):
    keywords: dict[str, Keyword] = {
        "BallooningFactor": Keyword(attributes=["amount_factor"]),
        "BallooningMerge": Keyword(attributes=["merge_factor"]),
    }
    dtos = {
        "BallooningRamp": BallooningRampDTO,
        "BallooningModifier": BallooningData
    }

    def get_ballooning_data(self, row: int, resolvers: list[Parser]) -> BallooningData:
        value: BallooningData | None = self.get_one(row_no=row, keywords=["BallooningModifier"], resolvers=resolvers)
        if value is None:
            value = BallooningData(ballooning_reference="local", merge_factor=None, ballooning_factor=None)
        
        if value.merge_factor is None:
            merge_factors = self.get(row_no=row, keywords=["BallooningMerge"], resolvers=resolvers)
            if merge_factors:
                value.merge_factor = merge_factors[-1]["merge_factor"]
        
        if value.ballooning_factor is None:
            ballooning_factors = self.get(row_no=row, keywords=["BallooningFactor"], resolvers=resolvers)
            if ballooning_factors:
                value.ballooning_factor = ballooning_factors[-1]["amount_factor"]

        return value

    def get_merge_factors(self, factor_list: list[float]) -> list[tuple[float, float]]:

        merge_factors = factor_list[:]

        columns = self.get_columns(self.table, "BallooningMerge", 1)
        if len(columns):
            for i in range(len(merge_factors)):
                for column in columns:
                    value = column[i+2, 0]
                    if value is not None:
                        merge_factors[i] = value

        multipliers = [1] * len(merge_factors)
        columns = self.get_columns(self.table, "BallooningFactor", 1)

        for i in range(len(merge_factors)):
            for column in columns:
                value = column[i+2, 0]
                if value is not None:
                    multipliers[i] = value
        
        return list(zip(merge_factors, multipliers))
    
    def get_modifiers(self, row: int, resolvers: list[Parser]) -> list[BallooningModifier]:
        return self.get(row_no=row, keywords=["BallooningRamp"], resolvers=resolvers)




