from typing import Literal, Any

from pydantic import Field, field_validator

from openglider.glider.parametric.table.base import CellTable
from openglider.glider.parametric.table.base.dto import DTO
from openglider.glider.rib import MiniRib
from openglider.vector.unit import Length, Percentage


class MiniRibDTO(DTO):
    y_value: Percentage
    front_cut: Percentage
    back_cut: Percentage
    trailing_edge_cut: Length
    material_code: str

    def get_object(self) -> MiniRib:
        return MiniRib(yvalue=self.y_value.si, front_cut=self.front_cut.si, back_cut=self.back_cut.si, trailing_edge_cut=self.trailing_edge_cut, material_code=self.material_code)
    
class MiniRibWithHoles(MiniRibDTO):
    hole_num: int
    def get_object(self) -> MiniRib:
        result = super().get_object()
        result.hole_num = self.hole_num

        return result

class MiniRibWithPanelOptions(MiniRibWithHoles):
    split_panel: Literal["upper", "lower", False, True] = Field(
        description="Use upper or lower to split one surface, 1 to split both, or 0 for line marks."
    )
    seam_allowance: Length = Field(
        description=(
            "Allowance on the minirib and on both new panel edges when splitting is enabled. "
            "Enter a length such as 8mm."
        ),
    )

    def get_object(self) -> MiniRib:
        result = super().get_object()
        result.split_panel = self.split_panel
        result.seam_allowance = self.seam_allowance
        return result


class MiniRibTable(CellTable):
    dtos = {
        "MINIRIB": MiniRibDTO,
        "MINIRIB6": MiniRibWithHoles,
        "MINIRIB8": MiniRibWithPanelOptions,
    }
