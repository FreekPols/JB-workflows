import numpy as np


def check_tempfun(namespace, plots):

    k = 1.380649e-23

    class FakeParticle:
        def __init__(self, kin_energy):
            self.kin_energy = kin_energy
            self.m = 1.0
            self.v = np.array([
                np.sqrt(2 * kin_energy / self.m),
                0.0
            ])

    test_cases = [
        # kinetic energies, expected temperature
        ([10], 10/k),                 # One particle
        ([10, 20], 15/k),             # Two particles
        ([10, 20, 30], 20/k),         # Three particles
        ([0, 0, 0], 0),               # No kinetic energy
        ([2, 4, 9], 5/k),             # Unequal energies
        ([0.5, 1.5, 4.0], 2/k),       # Floating-point values
        ([1, 2, 3, 10], 4/k),         # Different number of particles
    ]

    temperature_function = namespace.get("temperature")
    if temperature_function is None:
        raise ValueError("temperature() not defined")

    for energies, expected in test_cases:

        particles = [
            FakeParticle(energy)
            for energy in energies
        ]

        result = temperature_function(particles)

        np.testing.assert_allclose(
            result,
            expected,
            err_msg=(
                f"Incorrect temperature for "
                f"kinetic energies {energies}"
            )
        )





def check_const_temp(namespace, plots):

    temperatures = namespace.get("temperatures")
    if temperatures is None:
        raise ValueError("temperatures variable not defined")
    temperatures = np.asarray(temperatures, dtype=float)

    # Check that temperatures have been recorded
    assert temperatures.size == 100, (
        f"Expected 100 temperature measurements, "
        f"got {temperatures.size}."
    )

    # Check for invalid values
    assert np.all(np.isfinite(temperatures)), (
        "Temperature array contains NaN or infinite values."
    )

    # Check that temperature remains between 290 and 300 K
    assert np.all((temperatures >= 290) & (temperatures <= 300)), (
        f"Temperature should remain between 290 and 300 K. "
        f"Minimum: {temperatures.min():.2f} K, "
        f"maximum: {temperatures.max():.2f} K."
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