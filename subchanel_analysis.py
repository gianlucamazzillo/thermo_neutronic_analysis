from math import pi
import numpy as np
from fluid_properties import (
    get_fluid_properties,
    calculate_reynolds_number,
)

def calculate_subchannel_geometry(
        pitch: float,
        rod_diameter: float,
) -> tuple[float, float]:

    flow_area = pitch**2 - pi*rod_diameter**2 / 4

    wetted_perimeter = pi*rod_diameter

    hydraulic_diameter = 4*flow_area / wetted_perimeter

    return flow_area, wetted_perimeter, hydraulic_diameter

# Cheng-Todreas correlation for laminar flow in an
# interior subchannel of a square rod bundle.
# Valid for 1.1 <= P/D <= 1.5.

def calculate_cheng_todreas_friction_factor(
        pitch: float,
        rod_diameter: float,
        reynolds_number: float,
) -> tuple[float, float]:

    #empirical coeeficients
    a= 35.55
    b = 263.7
    c = -190.2

    pitch_ratio = pitch / rod_diameter

    #Calculate the friction constant

    C = a + b*(pitch_ratio - 1) + c*(pitch_ratio -1)**2

    friction_factor = C/reynolds_number

    return C, friction_factor

#Calculate the frictional pressure gradient using the Darcy-Weisbach equation

def calculate_pressure_gradient(
        friction_factor: float,
        density: float,
        mean_velocity: float,
        hydraulic_diameter: float,
) -> float:

    pressure_gradient = (
        friction_factor * density * mean_velocity**2 / (2*hydraulic_diameter)

    )
    return pressure_gradient

#Calculate the Darcy friction factor from the 
#frictional pressure gradient obtained through CFD

def calculate_darcy_friction_factor (
        pressure_gradient: float,
        hydraulic_diameter: float,
        density: float,
        mean_velocity: float,
) -> float:

    friction_factor = (
        2* hydraulic_diameter * pressure_gradient
        / (density * mean_velocity**2)
    )

    return friction_factor

# ------------------------------ MAIN ------------------------------

if __name__ == "__main__":

    # ------------------------ INPUT PARAMETERS ------------------------

    fluid = "Water"
    temperature = 298.15       # K
    pressure = 101325          # Pa

    pitch = 0.0126             # m
    rod_diameter = 0.0095      # m
    length = 0.5               # m

    mean_velocity = 0.05       # m/s

    # ---------------------- FLUID PROPERTIES ----------------------

    water = get_fluid_properties(
        fluid=fluid,
        temperature=temperature,
        pressure=pressure,
    )

    # ---------------------------- GEOMETRY ----------------------------

    flow_area, wetted_perimeter, hydraulic_diameter = (
        calculate_subchannel_geometry(
            pitch=pitch,
            rod_diameter=rod_diameter,
        )
    )

    # ----------------------- FLOW PARAMETERS -------------------------

    reynolds_number = calculate_reynolds_number(
        mean_velocity=mean_velocity,
        equivalent_diameter=hydraulic_diameter,
        fluid_properties=water,
    )

    mass_flow_rate = water.density * mean_velocity * flow_area

    entry_length = 0.05 * reynolds_number * hydraulic_diameter

    # ------------------------- CHENG-TODREAS ----------------------------

    C, theoretical_friction_factor = (
        calculate_cheng_todreas_friction_factor(
            pitch=pitch,
            rod_diameter=rod_diameter,
            reynolds_number=reynolds_number,
        )
    )

    # ------------------------- PRESSURE GRADIENT ------------------------

    theoretical_pressure_gradient = calculate_pressure_gradient(
        friction_factor=theoretical_friction_factor,
        density=water.density,
        mean_velocity=mean_velocity,
        hydraulic_diameter=hydraulic_diameter,
    )


 # ----------------------------- RESULTS ------------------------------

    print("\nFLUID PROPERTIES")
    print(f"Density: {water.density:.5f} kg/m³")
    print(f"Dynamic viscosity: {water.dynamic_viscosity:.5e} Pa.s")
    print(f"Kinematic viscosity: {water.kinematic_viscosity:.5e} m²/s")

    print("\nSUBCHANNEL GEOMETRY")
    print(f"Flow area: {flow_area:.5e} m²")
    print(f"Wetted perimeter: {wetted_perimeter:.7f} m")
    print(f"Hydraulic diameter: {hydraulic_diameter:.7f} m")
    print(f"Pitch-to-diameter ratio: {pitch / rod_diameter:.5f}")

    print("\nFLOW PARAMETERS")
    print(f"Mean velocity: {mean_velocity:.5f} m/s")
    print(f"Reynolds number: {reynolds_number:.5f}")
    print(f"Mass flow rate: {mass_flow_rate:.5e} kg/s")
    print(f"Estimated entry length: {entry_length:.5f} m")

    print("\nTHEORETICAL RESULTS")
    print(f"Friction constant: {C:.5f}")
    print(f"Darcy friction factor: {theoretical_friction_factor:.5f}")
    print(f"Pressure gradient: {theoretical_pressure_gradient:.5f} Pa/m")
    
    # -------------------------- CFD VALIDATION --------------------------

 #   cfd_pressure_gradient = None  # Pa/m

#    if cfd_pressure_gradient is not None:

 #       cfd_friction_factor = calculate_darcy_friction_factor(
  #          pressure_gradient=cfd_pressure_gradient,
   #         hydraulic_diameter=hydraulic_diameter,
    #        density=water.density,
     #       mean_velocity=mean_velocity,
      #  )

       # relative_error = calculate_relative_error(
        #    numerical_value=cfd_friction_factor,
         #   reference_value=theoretical_friction_factor,
        #)

        #print("\nCFD RESULTS")
        #print(f"Pressure gradient: {cfd_pressure_gradient:.5f} Pa/m")
        #print(f"Darcy friction factor: {cfd_friction_factor:.5f}")
        #print(f"Relative error: {relative_error:.3f} %")









