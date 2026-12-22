from types import SimpleNamespace
from unittest.mock import Mock, call

from openglider.plots.glider import PlotMaker


def test_texture_projection_is_lazy_and_cached_per_cell():
    glider = Mock()
    glider.cells = [SimpleNamespace(panels=[object()]) for _ in range(2)]
    uv = glider.texture.uv_map
    uv._get_texture_bbox.return_value = (-2, 2, 0, 1)
    uv.get_panel_polygon.return_value = []
    vectors = glider.texture.texture.get_vectors
    vectors.return_value = [object()]
    maker = PlotMaker(glider)
    maker._get_cellplotmaker = Mock()

    maker._get_cell_panel_marks(1)
    uv.get_panel_polygon.assert_called_once_with(1, glider.cells[1].panels[0])
    maker._get_cell_panel_marks(0)
    maker._get_cell_panel_marks(1)
    assert uv.get_panel_polygon.call_args_list == [
        call(i, glider.cells[i].panels[0]) for i in (1, 0)
    ]
    vectors.assert_called_once_with(((-2, 0), (2, 1)))


def test_switch_to_panels_renders_first_cell_once(monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    from openglider.gui.wizzards.abwicklung import PlotWizzard, QtWidgets

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    selector = QtWidgets.QComboBox()
    selector.addItem("Rib 1")
    rendered = []
    wizard = Mock()
    wizard.select_element = selector
    wizard.select_type.currentText.return_value = "Panels"
    wizard.project.get_glider_3d.return_value.cells = [object(), object()]
    wizard.changed_element = lambda: rendered.append(selector.currentIndex())
    selector.currentIndexChanged.connect(wizard.changed_element)

    PlotWizzard.changed_type(wizard)
    assert rendered == [0]
    selector.setCurrentIndex(1)
    assert rendered == [0, 1]
