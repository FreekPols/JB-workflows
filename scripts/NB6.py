import numpy as np
import copy

# nu blijkt het onlogisch een global in een functie aan te roepen voordat je deze een waarde
# hebt gegeven. Dit gebeurt in NB6. Daardoor is er al sprake van heat en impulse_outward in
# de functie terwijl er nog geen geheugen voor is gealloceerd. Nu zie ik geen methode om de
# waarde van deze global in de namespace te vinden. Ik moet daarom eerst cel NB6_6 uitvoeren
# en controleren en pas daarna kan ik NB6_5 controleren. Die volgorde wordt bepaald in 
# codechecks.py


def check_NB6_6(namespace, plots):

    # check whether the simulation satisfy a linear relation between the change in internal 
    # energy and flow due to heat and work
    works = namespace["works"]
    heats = namespace["heats"]
    temperatures = namespace["temperatures"]
    delta_temp = temperatures - temperatures[0]
    ratios = (works-heats)/delta_temp
    norms = ratios / ratios[500] # normalize by the 100'th element because the arrays start with 0
    np.testing.assert_allclose(norms[500:],1,rtol=1e-7,err_msg="Your simulation does not satisfy a conservation of energy.")

    # Test five particles to check top_down_collision explicitely
    N = 5
    V_0 = 1
    RADIUS = 0.5
    BOX_SIZE_0 = 10.0
    namespace["N"] = N
    namespace["V_0"] = V_0
    namespace["RADIUS"] = RADIUS
    namespace["BOX_SIZE_0"] = BOX_SIZE_0
    namespace["k_B"] = 1.38E-23
    namespace["set_temp"] = -1.0

    class FakeParticle:
        def __init__(self, m, v, r, R):
            """ maakt een deeltje (constructor) """
            self.m = m                         
            self.v = np.array(v, dtype=float)  
            self.r = np.array(r, dtype=float)  
            self.R = R

        def __copy__(self):
            return type(self)(self.m, self.v, self.r, self.R)
            
        @property
        def momentum(self):
            return self.m * self.v
        
        @property
        def kin_energy(self):
            return 1/2 * self.m * np.dot(self.v, self.v)

    namespace["ParticleClass"] = FakeParticle
    temperature = namespace.get("temperature")
    # multiple functions with top_down_collision. Which is taken?
    top_down_collision = namespace.get("top_down_collision")
    # next lines removed as working with gobals does not seem to work
    # top_down_collision.__globals__["impulse_outward"] = 0.0
    # top_down_collision.__globals__["work"] = 0.0
    # top_down_collision.__globals__["heat"] = 0.0

    def SetParticles(particles):
        particles.clear()
        particles.append(FakeParticle(1.0, [0, 1.0], [0, BOX_SIZE_0/2 + 0.5], RADIUS))
        particles.append(FakeParticle(1.0, [0, -1.0], [0, -BOX_SIZE_0/2 - 0.5], RADIUS))
        particles.append(FakeParticle(1.0, [-1.0, 0.0], [-BOX_SIZE_0/2 - 0.5, 0], RADIUS))
        particles.append(FakeParticle(1.0, [1.0, 0.0], [BOX_SIZE_0/2 + 0.5, 0], RADIUS))
        particles.append(FakeParticle(1.0, [1.0, 1.0], [0, 0], RADIUS))

    # check whether particles remain in the box and whether temperature is constant
    # when set_temp is equal to actual temperature
    particles = []
    SetParticles(particles)
    namespace["particles"] = particles
    set_temp = temperature(particles)
    pre_kin_energy = 0.0
    fin_kin_energy = 0.0
    for p in particles:
        pre_kin_energy += p.kin_energy
        top_down_collision(p)   
        fin_kin_energy += p.kin_energy
    for i, p in enumerate(particles):
        assert ((p.r[1] <= BOX_SIZE_0/2) and (p.r[1] >= -BOX_SIZE_0/2)), (
            f"particle {i} is outside the allowed boundaries."
        )
    assert temperature(particles) == set_temp, (
        f"Temperature changes when thermostat is in equilibrium with gas."
    )
    # following code doesn't work
    # heat = top_down_collision.__globals__["heat"]
    # print(heat)
    # assert heat == (fin_kin_energy - pre_kin_energy), (
    #     f"The created heat ({heat}) does not agree with the change in kinetic energy of the particles."
    # )
    # impulse_outward = top_down_collision.__globals__["impulse_outward"]
    # print(impulse_outward)
    # assert impulse_outward == 4.0, (
    #     f"The total impulse is incorrectly calculated."
    # )

    # check whether thermostat is off when negative set_temp
    SetParticles(particles)
    namespace["particles"] = particles
    set_temp = -temperature(particles)/2
    namespace["set_temp"] = set_temp
    for p in particles:
        top_down_collision(p)
    cur_temp = temperature(particles)
    assert temperature(particles) == -2*set_temp, (
        f"Temperature is changed while thermostat has negative temperature."
    )

    # check whether temperature decreases with lower setting of thermostat
    SetParticles(particles)
    namespace["particles"] = particles
    set_temp = temperature(particles)/2
    namespace["set_temp"] = set_temp
    for p in particles:
        top_down_collision(p)
    cur_temp = temperature(particles)
    assert set_temp < cur_temp < 2*set_temp, (
        f"Temperature ({cur_temp}) decreases incorrectly due to thermostat ({set_temp})."
    )

    # check whether temperature is increasing with higher setting of thermostat
    SetParticles(particles)
    namespace["particles"] = particles
    set_temp = temperature(particles)*2
    namespace["set_temp"] = set_temp
    for p in particles:
        top_down_collision(p)
    cur_temp = temperature(particles)
    assert set_temp/2 < cur_temp < set_temp, (
        f"Temperature ({cur_temp}) increases incorrectly due to thermostat ({set_temp})."
    )

