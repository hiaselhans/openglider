import unittest

import tempfile
from tests.helpers import GliderTestCase
from openglider import jsonify
from openglider.gui.qt import QtGui, QtWidgets
from openglider.gui.views_2d.canvas import RsLayoutGraphics
from openglider.rs import drawing

TEMPDIR =  tempfile.gettempdir()

class GliderTestCase2D(GliderTestCase):
    def test_create_glider(self) -> None:
        glider = self.parametric_glider.get_glider_3d()
        self.assertAlmostEqual(glider.span, self.parametric_glider.shape.span, 2)

    def test_get_panels_skips_empty_material_entries(self) -> None:
        baseline_panels = self.parametric_glider.get_panels()
        self.assertGreater(len(baseline_panels[0]), 0)

        original_get = self.parametric_glider.tables.material_cells.get

        def get_with_empty_first_material(row_no: int, keywords: list[str] | None=None, **kwargs: object) -> object:
            materials = original_get(row_no, keywords=keywords, **kwargs)
            if row_no == 0 and materials:
                materials = materials.copy()
                materials[0] = None
            return materials

        self.parametric_glider.tables.material_cells.get = get_with_empty_first_material  # type: ignore[method-assign]
        try:
            panels = self.parametric_glider.get_panels()
        finally:
            self.parametric_glider.tables.material_cells.get = original_get  # type: ignore[method-assign]

        self.assertEqual(len(panels[0]), len(baseline_panels[0]) - 1)

    def test_export(self) -> None:
        exp = jsonify.dumps(self.parametric_glider)
        imp = jsonify.loads(exp)['data']
        self.assertEqualGlider2D(self.parametric_glider, imp)

        #def test_export_ods(self) -> None:

    def test_set_area(self) -> None:
        self.parametric_glider.shape.set_area(10)
        self.assertAlmostEqual(self.parametric_glider.shape.area, 10)

class TestShapePreviewText(unittest.TestCase):
    def test_label_is_upright_and_scales_with_the_drawing(self) -> None:
        app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
        part = drawing.Part()
        part.add_text("text", drawing.Text("L", [0.2, 0.3], [0.8, 0.3], size=0.25, height=0.8, align=-1, valign=0))
        graphics = RsLayoutGraphics(drawing.Layout([part]))

        extents = []
        for zoom in (100, 200):
            image = QtGui.QImage(128, 128, QtGui.QImage.Format.Format_RGB32)
            image.fill(QtGui.QColor("white"))
            painter = QtGui.QPainter(image)
            painter.translate(0, image.height())
            painter.scale(zoom, -zoom)
            graphics.paint(painter)
            painter.end()

            pixels = [
                (x, y)
                for y in range(image.height())
                for x in range(image.width())
                if image.pixelColor(x, y).red() < 200
            ]
            self.assertTrue(pixels)
            top = min(y for _, y in pixels)
            bottom = max(y for _, y in pixels)
            # An upright L has its horizontal stroke at the bottom of the rendered glyph.
            band_height = (bottom - top) // 4
            self.assertGreater(
                sum(y >= bottom - band_height for _, y in pixels),
                sum(y <= top + band_height for _, y in pixels),
            )
            extents.append(bottom - top + 1)

        self.assertAlmostEqual(extents[0], 20, delta=1)
        self.assertAlmostEqual(extents[1], 2 * extents[0], delta=2)


if __name__ == '__main__':
    unittest.main(verbosity=2)