import numpy as np

def check_NB7_cell7(namespace, plots):
    temperatures = namespace["temperatures"]
    # check that temperatures are actually registering
    assert len(temperatures) > 0, (f"Array of temperatures is empty.")
    # check that the temperature does indeed increase a factor two during compression
    assert temperatures[-1] > 2*temperatures[0], (
        f"The temperature did not rise a factor 2 as expected."
    )

def check_NB7_cell8(namespace, plots):
    temperatures = namespace["temperatures"]
    # check that temperatures are actually registering
    assert len(temperatures) > 0, (f"Array of temperatures is empty.")  
    # check that the temperature is within reasonable limits of the target
    tolerance = 0.02
    assert 552 * (1-tolerance) < temperatures[-1] < 552 * (1+tolerance), (
        f"The temperature deviates 2% or more from the desired value. You need more steps (or give temperature in K)"
    ) 

def check_NB7_cell9(namespace, plots):
    temperatures = namespace["temperatures"]
    # check that temperatures are actually registering
    assert len(temperatures) > 0, (f"Array of temperatures is empty.")  
    # check that the temperature has reduced below the start value
    assert temperatures[-1] < 276, (
        f"The temperature did not reach a value below the startig temperature as expected."
    )    

def check_NB7_cell11(namespace,plots):
    temperatures = namespace["temperatures"]
    # check that temperatures are actually registering
    assert len(temperatures) > 0, (f"Array of temperatures is empty.")  
    # check that the temperature is within reasonable limits of the target
    tolerance = 0.02
    assert 276 * (1-tolerance) < temperatures[-1] < 276 * (1+tolerance), (
        f"The temperature deviates 2% or more from the desired value. You need more steps (or give temperature in K)"
    )    
    COP = namespace["COP"]
    hi_heat = namespace["hi_heat"]
    work = namespace["work"]
    assert COP == hi_heat/work, ("The COP does not agree with the expected value.")