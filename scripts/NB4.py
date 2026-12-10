import numpy as np


def check_uniform_particles(namespace, plots):

    # Test parameters
    N = 20
    V_0 = 5.0
    RADIUS = 0.5
    BOX_SIZE_0 = 10.0

    class FakeParticle:
        def __init__(self, m, v, r, R):
            self.m = m
            self.v = np.asarray(v, dtype=float)
            self.r = np.asarray(r, dtype=float)
            self.R = R

    namespace["N"] = N
    namespace["V_0"] = V_0
    namespace["RADIUS"] = RADIUS
    namespace["BOX_SIZE_0"] = BOX_SIZE_0
    namespace["ParticleClass"] = FakeParticle
    namespace["np"] = np

    # Add an existing particle to check whether the list is cleared
    old_particle = FakeParticle(
        m=1.0,
        v=[99, 99],
        r=[0, 0],
        R=RADIUS
    )

    particles = [old_particle]

    create_uniform_particles = namespace.get("create_uniform_particles")

    # Run the student's function
    create_uniform_particles(particles)

    # Check that the original list was cleared
    assert old_particle not in particles, (
        "The existing particles were not removed."
    )

    # Check the number of particles
    assert len(particles) == N, (
        f"Expected {N} particles, got {len(particles)}."
    )

    # Check properties of every particle
    lower_bound = -BOX_SIZE_0 / 2 + RADIUS
    upper_bound = BOX_SIZE_0 / 2 - RADIUS

    for i, particle in enumerate(particles):

        assert isinstance(particle, FakeParticle), (
            f"Particle {i} was not created with ParticleClass."
        )

        np.testing.assert_allclose(
            particle.v,
            [0, V_0],
            err_msg=f"Particle {i} has incorrect initial velocity."
        )

        np.testing.assert_allclose(
            particle.m,
            1.0,
            err_msg=f"Particle {i} has incorrect mass."
        )

        np.testing.assert_allclose(
            particle.R,
            RADIUS,
            err_msg=f"Particle {i} has incorrect radius."
        )

        assert particle.r.shape == (2,), (
            f"Particle {i} should have a 2D position."
        )

        assert np.all(
            (particle.r >= lower_bound) &
            (particle.r <= upper_bound)
        ), (
            f"Particle {i} is outside the allowed box boundaries."
        )


def check_numsteps(namespace, plots):

    test_cases = [
        # BOX_SIZE_0, V_0, DT
        (10.0, 2.0, 0.1),
        (20.0, 4.0, 0.2),
        (15.0, 3.0, 0.05),
        (12.0, 5.0, 0.3),
    ]

    for box_size, v0, dt in test_cases:

        namespace["BOX_SIZE_0"] = box_size
        namespace["V_0"] = v0
        namespace["DT"] = dt

        expected = round(2 * box_size / (v0 * dt))
        result = namespace["calculate_num_steps"]()

        assert result == expected, (
            f"Incorrect num_steps for BOX_SIZE_0={box_size}, "
            f"V_0={v0}, DT={dt}. "
            f"Expected {expected}, got {result}."
        )


def get_maxwell_coefficient(maxwell2d, a):

    # For a normalized Maxwell distribution:
    # f(v) = 2*b*v*exp(-b*v**2)

    v1 = 0.5
    v2 = 1.0

    f1 = float(maxwell2d(v1, a))
    f2 = float(maxwell2d(v2, a))

    assert np.isfinite(f1) and np.isfinite(f2), (
        "Maxwell distribution contains non-finite values."
    )

    assert f1 > 0 and f2 > 0, (
        "Maxwell distribution must be positive for v > 0."
    )

    b = -np.log((f2 / v2) / (f1 / v1)) / (v2**2 - v1**2)

    assert np.isfinite(b) and b > 0, (
        "Invalid Maxwell distribution coefficient."
    )

    return b

def check_maxwell2d(namespace, plots):

    maxwell2d = namespace.get("maxwell2d")

    assert callable(maxwell2d), (
        "Function maxwell2d() not found."
    )

    test_parameters = [0.5, 1.0, 1.5, 2.0]
    v = np.linspace(0, 5, 50)
    coefficients = []

    for a in test_parameters:

        b = get_maxwell_coefficient(maxwell2d, a)
        coefficients.append(b)

        expected = 2 * b * v * np.exp(-b * v**2)
        result = maxwell2d(v, a)

        np.testing.assert_allclose(
            result,
            expected,
            rtol=1e-5,
            atol=1e-10,
            err_msg=(
                f"Incorrect Maxwell distribution for a={a}."
            )
        )

        # Also check scalar input
        for speed in [0.0, 0.5, 1.0, 2.0, 3.0]:

            expected = 2 * b * speed * np.exp(-b * speed**2)

            np.testing.assert_allclose(
                maxwell2d(speed, a),
                expected,
                rtol=1e-5,
                atol=1e-10,
                err_msg=(
                    f"Incorrect Maxwell distribution "
                    f"for v={speed}, a={a}."
                )
            )

    # Check that the fit parameter actually affects the distribution
    assert not np.allclose(coefficients, coefficients[0]), (
        "The fit parameter does not affect the distribution."
    )

def check_maxwell_fit(namespace, plots):

    maxwell2d = namespace.get("maxwell2d")

    assert callable(maxwell2d), (
        "Function maxwell2d() not found."
    )

    popt = np.asarray(
        namespace.get("popt", []),
        dtype=float
    ).ravel()

    assert popt.size == 1, (
        "Expected one fitted parameter."
    )

    fitted_a = popt[0]

    assert np.isfinite(fitted_a), (
        "Invalid fitted parameter."
    )

    # Convert the student's parameter to the
    # physical Maxwell coefficient
    fitted_b = get_maxwell_coefficient(
        maxwell2d, fitted_a
    )

    # Calculate the expected coefficient from V_0
    V_0 = namespace["V_0"]
    expected_b = 1 / V_0**2

    tolerance = 0.25

    np.testing.assert_allclose(
        fitted_b,
        expected_b,
        rtol=tolerance,
        err_msg=(
            f"Incorrect Maxwell fit. "
            f"Expected physical coefficient "
            f"{expected_b:.4f}, got {fitted_b:.4f}."
        )
    )

def check_excellent(namespace, plots):
    # Ignore empty lines and comments
    # lines = [
    #     line.strip()
    #     for line in source.splitlines()
    #     if line.strip() and not line.strip().startswith("#")
    # ]
    
    #assert lines, "The NB4_excellent cell is empty."
    return