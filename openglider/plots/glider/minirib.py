from __future__ import annotations

from typing import TYPE_CHECKING

import openglider.rs
from openglider.rs import drawing

from openglider.plots.config import PatternConfig
from openglider.utils.config import Config
from openglider.vector.text import Text
from openglider.glider.rib import MiniRib
from openglider.plots.usage_stats import MaterialUsage
from openglider.materials import cloth
from openglider.plots.glider.layer_styles import initialize_part_layer_strokes


if TYPE_CHECKING:
    from openglider.glider.cell import Cell


Vector2D = openglider.rs.vector.Vector2D


class MiniRibPlot:
    minirib: MiniRib
    cell: Cell

    config: PatternConfig
    DefaultConf = PatternConfig

    layer_name_outline = "cuts"
    layer_name_sewing = "sewing"
    layer_name_text = "text"

    def __init__(self, minirib: MiniRib, cell: Cell, config: Config | None = None) -> None:
        self.minirib = minirib
        self.cell = cell
        self.config = self.DefaultConf(config)


    def add_text(self, plotpart: drawing.Part, origin: Vector2D) -> None:
        direction = origin + Vector2D([0.02, -0.005])
        text = Text(self.minirib.name, origin, direction, size=0.01, align="center", valign=0)
        for line in text.get_vectors():
            plotpart.add_line(self.layer_name_text, line)

    def draw_outline(
        self, upper: openglider.rs.vector.PolyLine2D, lower: openglider.rs.vector.PolyLine2D,
    ) -> openglider.rs.vector.PolyLine2D:
        allowance = self.minirib.seam_allowance.si
        upper_cut = upper.offset(allowance).nodes
        lower_cut = lower.offset(allowance).nodes
        contour = upper_cut + lower_cut
        if self.minirib.trailing_edge_cut == 0 and self.cell.panels:
            rear_allowance = Vector2D([self.cell.panels[-1].cut_back.seam_allowance.si, 0])
            contour.extend([lower_cut[-1] + rear_allowance, upper_cut[0] + rear_allowance])
        return openglider.rs.vector.PolyLine2D(contour + [upper_cut[0]]).fix_errors()

    def get_material_usage(self) -> MaterialUsage:
        dwg = self.plotpart

        curves = dwg.layers["cuts"].lines
        usage = MaterialUsage()
        material = cloth.get(dwg.material_code)

        if curves:
            area = curves[0].get_area() - sum(curve.get_area() for curve in curves[1:])
            usage.consume(material, area)

        return usage

    def flatten(self, sewing_lengths: tuple[float, float] = (0., 0.)) -> drawing.Part:
        plotpart = initialize_part_layer_strokes(
            drawing.Part(material_code=self.minirib.material_code, name=self.minirib.name)
        )

        upper, lower = self.minirib.get_nodes(self.cell)
        upper_length, lower_length = sewing_lengths
        if not upper_length or not lower_length:
            flattened_cell = self.cell.get_flattened_cell(num_inner=self.config.midribs)
            full_upper, full_lower = self.minirib._get_lengths(self.cell, flattened_cell)
            upper_length = upper_length or full_upper
            lower_length = lower_length or full_lower
        # Keep each front attachment point fixed while matching the panel seam length.
        upper_front, lower_front = upper.nodes[-1], lower.nodes[0]
        upper = upper.move(upper_front * -1).scale(upper_length / upper.get_length()).move(upper_front)
        lower = lower.move(lower_front * -1).scale(lower_length / lower.get_length()).move(lower_front)

        plotpart.add_line(self.layer_name_sewing, upper)
        plotpart.add_line(self.layer_name_sewing, lower)
        plotpart.add_line(self.layer_name_outline, self.draw_outline(upper, lower))

        for curve in self.minirib.get_holes(self.cell, sewing_edges=(upper, lower))[0]:
            plotpart.add_line(self.layer_name_outline, curve)

        self.add_text(plotpart, (upper_front + lower_front) * 0.5)

        self.plotpart = plotpart

        return plotpart
