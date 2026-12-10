import numpy as np


def check_tempfun(namespace, plots):

    class FakeParticle:
        def __init__(self, kin_energy, m=1.0):
            self.m = m
            self.v = np.array([
                np.sqrt(2 * kin_energy / m),
                0.0
            ])

        @property
        def kin_energy(self):
            return 0.5 * self.m * np.dot(self.v, self.v)

    temperature = namespace.get("temperature")

    assert callable(temperature), (
        "temperature() not defined."
    )

    # Determine the conversion factor used by the student
    factor = float(temperature([FakeParticle(1.0)]))

    assert np.isfinite(factor) and factor > 0, (
        "Invalid temperature conversion factor."
    )

    test_cases = [
        ([10], 10),
        ([10, 20], 15),
        ([10, 20, 30], 20),
        ([0, 0, 0], 0),
        ([2, 4, 9], 5),
        ([0.5, 1.5, 4.0], 2),
        ([1, 2, 3, 10], 4),
    ]

    for energies, expected in test_cases:

        particles = [
            FakeParticle(energy)
            for energy in energies
        ]

        result = temperature(particles)

        np.testing.assert_allclose(
            result,
            factor * expected,
            rtol=1e-5,
            atol=1e-10,
            err_msg=(
                f"Incorrect temperature for "
                f"kinetic energies {energies}."
            )
        )



def check_const_temp(namespace, plots):

    temperatures = namespace.get("temperatures")

    assert temperatures is not None, (
        "temperatures variable not defined."
    )

    temperatures = np.asarray(
        temperatures, dtype=float
    )

    assert temperatures.shape == (100,), (
        f"Expected 100 temperature measurements, "
        f"got shape {temperatures.shape}."
    )

    assert np.all(np.isfinite(temperatures)), (
        "Temperature array contains NaN or infinite values."
    )

    assert np.all(temperatures > 0), (
        "Temperature must be positive."
    )

    # Check that temperature remains constant
    mean_temperature = np.mean(temperatures)

    np.testing.assert_allclose(
        temperatures,
        mean_temperature,
        rtol=0.01,
        atol=0,
        err_msg=(
            "Temperature is not constant during the simulation."
        )
    )

    # Check the absolute value against the temperature function
    particles = namespace.get("particles")
    temperature = namespace.get("temperature")

    assert particles is not None, (
        "particles variable not defined."
    )

    assert callable(temperature), (
        "temperature() not defined."
    )

    expected_temperature = temperature(particles)

    np.testing.assert_allclose(
        mean_temperature,
        expected_temperature,
        rtol=0.01,
        err_msg="Incorrect recorded temperature."
    )

    # Check that a temperature plot was generated
    assert len(plots) == 1, (
        f"Expected 1 plot, got {len(plots)}."
    )

    plot = plots[0]

    assert len(plot.lines) > 0, (
        "Temperature plot is empty."
    )

    assert plot.get_xlabel() and plot.get_ylabel(), (
        "Plot must have x and y labels."
    )

    np.testing.assert_allclose(
        plot.lines[0].get_ydata(),
        temperatures,
        rtol=1e-5,
        err_msg="Incorrect temperature data plotted."
    )

def check_plot_pres(namespace, plots):

    expected = np.arange(1, 101, dtype=float)

    # check 1 plot was generated
    assert len(plots) == 1, (
        f"Expected 1 plot, got {len(plots)}."
    )

    plot = plots[0]

    # get data of first line in the plot
    line = plot.get_lines()[0]
    pressures = line.get_ydata()
    timesteps = line.get_xdata()

    # Check that pressure is recorded at every time step
    np.testing.assert_allclose(
        timesteps,
        expected,
        err_msg="Pressure was not recorded correctly at each time step."
    )