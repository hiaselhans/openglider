from pathlib import Path
from tempfile import TemporaryDirectory

from openglider.glider.parametric.table.base.parser import Parser
from openglider.glider.parametric.table.cell.miniribs import MiniRibTable
from openglider.glider.rib import MiniRib
from openglider.plots import PlotMaker
from openglider.plots.glider.cell import CellPlotMaker
from openglider.plots.sketches.shapeplot import ShapePlot, ShapePlotConfig
from openglider.rs import vector
from openglider.utils.table import Table
from openglider.vector.unit import Length, Percentage
from tests.helpers import GliderTestCase


class TestMiniribs(GliderTestCase):
    def test_shape_preview_shows_miniribs_on_both_wings(self) -> None:
        cell_no = 1
        cell = self.glider.cells[cell_no]
        cell.miniribs = [
            MiniRib(yvalue=0.25, front_cut=0.65),
            MiniRib(yvalue=0.75, front_cut=0.7, split_panel=True),
        ]
        plot = ShapePlot(self.project)
        layout = plot.redraw(ShapePlotConfig(cells=False))
        lines = [line.tolist() for part in layout.parts for line in part.layers["miniribs"].lines]

        shape = self.parametric_glider.get_shape()
        expected = []
        for minirib in cell.miniribs:
            span = cell_no + minirib.yvalue
            rear = 1 - minirib.trailing_edge_cut.si / minirib.rib_chord(cell)
            right = [list(shape.get_point(span, chord)) for chord in (minirib.front_cut, rear)]
            expected.extend([right, [[-x, y] for x, y in right]])
        self.assertCountEqual(lines, expected)
        self.assertFalse(plot.redraw(ShapePlotConfig(cells=False, miniribs=False)).parts)

    def test_plotfile_contains_minirib_and_matching_panel_marks(self) -> None:
        table = Table()
        table[0, 0] = "MINIRIB8"
        for column, value in enumerate(("35%", "65%", "100%", "3cm", "test-cloth", 0, True, "11mm")):
            table[2, column] = value
        self.parametric_glider.tables.miniribs = MiniRibTable(table)
        glider = self.project.get_glider_3d(force=True)
        cell = glider.cells[0]
        minirib, = cell.miniribs
        chord = cell.rib1.chord * 0.65 + cell.rib2.chord * 0.35
        self.assertEqual(minirib.back_cut, 1.)
        self.assertAlmostEqual(minirib.get_sewing_ranges(cell)[1][1], 1 - 0.03 / chord)

        self.assertTrue(minirib.split_panel)
        self.assertEqual(minirib.seam_allowance, Length("11mm"))
        plotmaker = PlotMaker(glider).unwrap()
        cell_plot = CellPlotMaker(cell)
        split_names = {piece.name for pieces in cell_plot.split_panel_plots.values() for piece in pieces}
        self.assertTrue(split_names)
        self.assertTrue(split_names <= {part.name for part in plotmaker.panels.parts})
        self.assertTrue(any(panel not in cell_plot.split_panel_plots for panel in cell.panels))
        preview = plotmaker.get_panels_for_cell(0)
        for panel_layout in (plotmaker.panels, preview):
            boxes = {part.name: part.bbox() for part in panel_layout.parts}
            for pieces in cell_plot.split_panel_plots.values():
                left_box, right_box = sorted(boxes[piece.name] for piece in pieces)
                # The pieces share a horizontal row even when the lower skin is rotated.
                self.assertAlmostEqual(right_box[0] - left_box[1], plotmaker.config.patterns_align_dist_x)
                self.assertAlmostEqual(left_box[2] + left_box[3], right_box[2] + right_box[3])
        layout = plotmaker.get_all_grouped()
        part, = [part for part in layout.parts if part.name == minirib.name]
        self.assertTrue(part.layers["cuts"].lines)
        sewing_edges = part.layers["sewing"].lines
        self.assertEqual(len(sewing_edges), 2)

        with TemporaryDirectory() as directory:
            dxf = Path(directory) / "plots.dxf"
            svg = Path(directory) / "plots.svg"
            layout.export_dxf(str(dxf))
            layout.export_svg(str(svg))
            self.assertGreater(dxf.stat().st_size, 0)
            self.assertIn(f'id="{minirib.name}"', svg.read_text())

        marked = {part.name: part for part in cell_plot.get_panels()}
        minirib_curve = minirib.get_profile_3d(cell).curve
        # Reuse the prepared panels so only the minirib marks change.
        cell.miniribs = []
        unmarked = {part.name: part for part in cell_plot.get_panels()}
        totals = [[0., 0.], [0., 0.]]
        for panel, pieces in cell_plot.split_panel_plots.items():
            left, right = pieces
            self.assertEqual(left.span, (0., minirib.yvalue))
            self.assertEqual(right.span, (minirib.yvalue, 1.))
            seam_lengths = []
            for index, piece in enumerate(pieces):
                before, after = unmarked[piece.name], marked[piece.name]
                marks = after.layers["marks"].lines[len(before.layers["marks"].lines):]
                dots = after.layers["L0"].lines[len(before.layers["L0"].lines):]
                self.assertEqual(len(marks), 1)
                self.assertEqual(len(dots), 2)
                mark, = marks
                self.assertEqual(dots[0].nodes[0], mark.nodes[0])
                self.assertEqual(dots[1].nodes[0], mark.nodes[-1])
                totals[int(panel.is_lower())][index] += mark.get_length()

                # The two pieces use opposite sides of the same chordwise seam.
                flattened = piece.flattened_panel
                side = 1 - index
                seam = piece.ballooned[side]
                front = flattened.cut_front.inner_indices[-1 if side else 0]
                back = flattened.cut_back.inner_indices[-1 if side else 0]
                seam_lengths.append(seam.get(front, back).get_length())
                spatial_seam = minirib_curve.get(front, back)
                self.assertAlmostEqual(seam_lengths[-1], spatial_seam.get_length())
                midpoint = (front + back) / 2
                point = seam.get(midpoint)
                chord = (seam.get(midpoint + 0.1) - seam.get(midpoint - 0.1)).normalized()
                normal = vector.Vector2D([chord.y, -chord.x]) * (1 if side else -1)
                intersections = flattened.envelope.cut(point, point + normal)
                outward = min(distance for _, distance in intersections if distance > 0)
                self.assertAlmostEqual(outward, minirib.seam_allowance.si, delta=0.0002)
                self.assertEqual(flattened.envelope.nodes[0], flattened.envelope.nodes[-1])
            self.assertAlmostEqual(*seam_lengths)

        for edge, (left_length, right_length) in zip(sewing_edges, totals):
            self.assertGreater(left_length, 0.)
            self.assertAlmostEqual(edge.get_length(), left_length)
            self.assertAlmostEqual(edge.get_length(), right_length)

    def test_miniribs_mark_unsplit_panels_by_default(self) -> None:
        cell = self.glider.cells[0]
        legacy = MiniRibTable().get_element(
            0, "MINIRIB6", ["35%", "65%", "100%", "3cm", "test-cloth", 1],
            resolvers=[Parser()],
        )
        self.assertFalse(legacy.split_panel)
        self.assertEqual(legacy.seam_allowance, Length("6mm"))
        self.assertEqual(legacy.hole_num, 1)
        cell.miniribs = [legacy]
        cell_plot = CellPlotMaker(cell)
        self.assertFalse(cell_plot.split_panel_plots)

        minirib, = cell_plot.get_miniribs()
        marked = cell_plot.get_panels()
        self.assertEqual([part.name for part in marked], [panel.name for panel in cell.panels])
        cell.miniribs = []
        unmarked = cell_plot.get_panels()

        lengths = [0., 0.]
        for panel, before, after in zip(cell.panels, unmarked, marked):
            self.assertEqual(after.layers["cuts"].lines[0].tolist(), before.layers["cuts"].lines[0].tolist())
            marks = after.layers["marks"].lines[len(before.layers["marks"].lines):]
            lengths[int(panel.is_lower())] += sum(mark.get_length() for mark in marks)
        for edge, length in zip(minirib.layers["sewing"].lines, lengths):
            self.assertGreater(length, 0.)
            self.assertAlmostEqual(edge.get_length(), length)

    def test_independent_upper_and_lower_panel_splits(self) -> None:
        cell = self.glider.cells[0]
        cell.miniribs = [
            MiniRibTable().get_element(
                0, "MINIRIB8", [y, 0.65, 1., "20mm", "test-cloth", 0, mode, "8mm"],
                resolvers=[Parser()],
            )
            for y, mode in ((0.25, "upper"), (0.75, "lower"))
        ]
        plotmaker = CellPlotMaker(cell)
        for minirib in cell.miniribs:
            split_positions = [
                panel for panel, pieces in plotmaker.split_panel_plots.items()
                if any(piece.span[1] == minirib.yvalue for piece in pieces)
            ]
            self.assertTrue(split_positions)
            self.assertTrue(all(panel.is_lower() == (minirib.split_panel == "lower") for panel in split_positions))

            # Each minirib still has attachment marks on both surfaces.
            for side in (0, 1):
                self.assertTrue(any(
                    piece.get_minirib_lines(minirib)[side] is not None
                    for panel, parent in plotmaker.panel_plots.items()
                    for piece in plotmaker.split_panel_plots.get(panel, [parent])
                ))

    def test_multiple_miniribs_use_their_own_profiles(self) -> None:
        cell = self.glider.cells[0]
        front = 0.7
        first = MiniRib(yvalue=0.25, front_cut=front, split_panel=True)
        second = MiniRib(yvalue=0.75, front_cut=front, back_cut=0.95, split_panel=True)
        marker = MiniRibTable().get_element(
            0, "MINIRIB8", [0.5, front, 0.95, "20mm", "test-cloth", 1, 0, "8mm"],
            resolvers=[Parser()],
        )
        marker.name = "line-only"
        self.assertFalse(marker.split_panel)
        self.assertEqual(marker.seam_allowance, Length("8mm"))
        self.assertEqual(marker.hole_num, 1)
        cell.miniribs = [second, first, marker]
        self.assertIs(first.get_profile_3d(cell), cell.rib_profiles_3d[2])
        self.assertIs(second.get_profile_3d(cell), cell.rib_profiles_3d[1])
        cell_plot = CellPlotMaker(cell)
        panel, pieces = next(iter(cell_plot.split_panel_plots.items()))
        self.assertEqual([piece.span for piece in pieces], [(0., 0.25), (0.25, 0.75), (0.75, 1.)])

        # An existing mark that crosses both seams is projected onto all three pieces.
        parent = cell_plot.panel_plots[panel].flattened_panel
        ik = (parent.cut_front.get_inner_index(0.5) + parent.cut_back.get_inner_index(0.5)) / 2
        line = vector.PolyLine2D([
            parent.flattened_cell.at_position(Percentage(y)).get(ik) for y in (0.1, 0.9)
        ])
        for part in cell_plot.get_panels([panel], {panel: {"test-mark": [line]}}):
            mark, = part.layers["test-mark"].lines
            self.assertEqual(len(mark), 2)
        marked = {part.name: part for part in cell_plot.get_panels()}
        marker_part, = [part for part in cell_plot.get_miniribs() if part.name == marker.name]
        cell.miniribs.remove(marker)
        unmarked = {part.name: part for part in cell_plot.get_panels()}
        lengths = [0., 0.]
        for panel, parent_plot in cell_plot.panel_plots.items():
            for piece in cell_plot.split_panel_plots.get(panel, [parent_plot]):
                before = unmarked[piece.name].layers["marks"].lines
                extra = marked[piece.name].layers["marks"].lines[len(before):]
                if extra:
                    self.assertLess(piece.span[0], marker.yvalue)
                    self.assertGreater(piece.span[1], marker.yvalue)
                    lengths[int(panel.is_lower())] += sum(line.get_length() for line in extra)
        for edge, length in zip(marker_part.layers["sewing"].lines, lengths):
            self.assertGreater(length, 0.)
            self.assertAlmostEqual(edge.get_length(), length)
        self.assertAlmostEqual(first.get_sewing_ranges(cell)[1][1], 1 - 0.02 / first.rib_chord(cell))
        self.assertAlmostEqual(second.get_sewing_ranges(cell)[1][1], 0.95 - 0.02 / second.rib_chord(cell))
