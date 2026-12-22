import math
import unittest

import numpy as np
from scipy.interpolate import BSpline

from openglider.airfoil import Profile2D
from openglider.airfoil.generators.parsec import ParsecAirfoil, SurfaceParameters, SurfaceSide, _bspline_basis
from tests.helpers import import_dir


class TestParsecAirfoil(unittest.TestCase):
    def setUp(self) -> None:
        self.surface = SurfaceParameters(
            x_max=0.3,
            y_max=0.08,
            nose_radius=0.04,
            front_percentage=0.1,
            curvature_radius=0.75,
            rear_factor=0.1
        )
        self.parsec = ParsecAirfoil(
            upper=self.surface,
            lower=SurfaceParameters(x_max=0.4, y_max=0.02, nose_radius=0.015, curvature_radius=0.75),
            trailing_edge_angle=0.2,
            trailing_edge_factor=0.0
        )

    def test_control_points(self) -> None:
        front, _ = self.surface.control_points()
        _, rear = self.parsec._surface_control_points(SurfaceSide.UPPER)

        # front curve
        np.testing.assert_allclose(front[0], [0, 0])
        np.testing.assert_allclose(front[1], [0, 0.04])

        segment = front[3] - np.array([0.0, 0.04])
        midpoint = np.array([0.0, 0.04]) + segment * 0.5
        normal = np.array([-segment[1], segment[0]]) / np.linalg.norm(segment)
        np.testing.assert_allclose(
            front[2],
            midpoint + normal * 0.1 * 0.08
        )
        self.assertEqual(front[3, 1], 0.08)
        np.testing.assert_allclose(front[4], [0.3, 0.08])

        # rear curve
        np.testing.assert_allclose(rear[0], [0.3, 0.08])
        self.assertEqual(rear[1, 1], 0.08)
        rear_back = rear[1]
        rear2 = np.array([0.8, math.tan(0.2) * 0.2])
        segment = rear2 - rear_back
        normal = np.array([-segment[1], segment[0]]) / np.linalg.norm(segment)
        rear1 = rear_back + 0.5 * segment + normal * 0.1 * 0.08
        np.testing.assert_allclose(rear[2], rear1)
        np.testing.assert_allclose(rear[3], rear2)
        np.testing.assert_allclose(rear[4], [1, 0])

    def test_curve_ranges(self) -> None:
        # front: x = 0 ... x_max, rear: x = x_max ... 1 (monotonic), also for extreme parameters
        for angle in (-1.5, -0.5, 0., 0.5, 1.5):
            for percentage in (-1., 0., 0.5, 1.):
                surface = SurfaceParameters(x_max=0.3, y_max=0.08, front_percentage=percentage)
                front, rear = surface.control_points(angle)

                self.assertEqual(front[0][0], 0)
                self.assertAlmostEqual(front[-1][0], 0.3)
                self.assertTrue(np.all(np.diff(front[:, 0]) >= -1e-12), front)
                self.assertAlmostEqual(rear[0][0], 0.3)
                self.assertEqual(rear[-1][0], 1)
                self.assertTrue(np.all(np.diff(rear[:, 0]) >= -1e-12), rear)

                polyline = surface.polyline(trailing_edge_angle=angle)
                self.assertTrue(np.all(np.diff(polyline[:, 0]) >= -1e-12))
                self.assertGreaterEqual(polyline[:, 0].min(), 0)
                self.assertLessEqual(polyline[:, 0].max(), 1)

    def test_peak_curvature(self) -> None:
        knots = [0., 0., 0., 0., 0.5, 1., 1., 1., 1.]
        for surface in (self.surface, self.parsec.lower):
            for radius in (0.01, 0.75, 2., 10.):
                for factor in (0.1, -1., 1.):
                    surface.curvature_radius = radius
                    surface.rear_factor = factor
                    front, rear = surface.control_points(0.2)
                    for points, t in ((front, 1.), (rear, 0.)):
                        curve = BSpline(knots, points, 3)
                        np.testing.assert_allclose(curve(t), [surface.x_max, surface.y_max])
                        dx, dy = curve(t, nu=1)
                        self.assertGreater(dx, 0)
                        self.assertAlmostEqual(dy, 0)
                        self.assertAlmostEqual(curve(t, nu=2)[1] / dx**2, -1 / radius, places=8)

    def test_invalid_radius(self) -> None:
        for radius in (0., -1., math.inf, math.nan):
            with self.assertRaises(ValueError):
                SurfaceParameters(curvature_radius=radius).control_points()

    def test_matches_rust_bspline(self) -> None:
        curves = self.parsec.get_curves()
        self.assertEqual(set(curves), {"upper_front", "upper_rear", "lower_front", "lower_rear"})

        t_values = (0., 0.2, 0.5, 0.9, 1.)
        basis = _bspline_basis(5, 3, t_values)

        for name, curve in curves.items():
            side, part = name.split("_")
            side_enum = SurfaceSide.UPPER if side == "upper" else SurfaceSide.LOWER
            points = self.parsec._surface_control_points(side_enum)[0 if part == "front" else 1]
            if side == "lower":
                points = points * np.array([1, -1])

            for t, expected in zip(t_values, basis @ points):
                np.testing.assert_allclose(list(curve.get(t)), expected, atol=1e-12)

    def test_trailing_edge_closed(self) -> None:
        airfoil = self.parsec.get_airfoil(100)
        upper, lower = airfoil.curve.nodes[0], airfoil.curve.nodes[-1]

        self.assertAlmostEqual(upper[0], 1)
        self.assertAlmostEqual(lower[0], 1)
        self.assertAlmostEqual(upper[1], 0)
        self.assertAlmostEqual(lower[1], 0)

    def test_nose(self) -> None:
        airfoil = self.parsec.get_airfoil(100)
        nose = airfoil.curve.nodes[airfoil.noseindex]

        self.assertAlmostEqual(nose[0], 0)
        self.assertAlmostEqual(nose[1], 0)

    def test_surfaces(self) -> None:
        airfoil = self.parsec.get_airfoil(200)

        self.assertAlmostEqual(float(self.parsec.upper_at([0.3])[0]), 0.08, 3)
        self.assertAlmostEqual(float(self.parsec.lower_at([0.4])[0]), -0.02, 3)
        self.assertAlmostEqual(airfoil.thickness, 0.10, 2)

    def test_nose_resolution(self) -> None:
        nodes = np.array([list(p) for p in self.parsec.get_airfoil(60).curve.nodes])
        diff = np.diff(nodes, axis=0)
        heading = np.unwrap(np.arctan2(diff[:, 1], diff[:, 0]))

        self.assertLess(float(np.degrees(np.abs(np.diff(heading)).max())), 15)

    def test_numpoints(self) -> None:
        self.assertEqual(self.parsec.get_airfoil(80).numpoints, 81)

    def test_fit_roundtrip(self) -> None:
        airfoil = self.parsec.get_airfoil(100)
        fit = ParsecAirfoil.fit(airfoil)

        self.assertLess(fit.rms_error, 1.5e-3)

    def test_fit_airfoil_file(self) -> None:
        airfoil = Profile2D.import_from_dat(import_dir + "/testprofile.dat").normalized()
        fit = ParsecAirfoil.fit(airfoil)

        self.assertLess(fit.rms_error, 1.5e-3)
        self.assertLess(fit.max_error, 4e-3)


if __name__ == "__main__":
    unittest.main()
