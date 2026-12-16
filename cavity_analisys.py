from fluid_properties import (
    FluidProperties,
    get_fluid_properties,
    calculate_relative_error
)

def calculate_rayleigh_number (
    gravity: float,
    temperature_difference: float,
    characteristic_length: float,
    fluid_properties: FluidProperties,
) -> float:

    rayleigh_number = (
        gravity
        *fluid_properties.thermal_expansion_coefficient
        *temperature_difference
        *characteristic_length**3
        /(fluid_properties.kinematic_viscosity
        *fluid_properties.thermal_diffusivity)
    )
    
    return rayleigh_number

def calculate_temperature_difference(
    gravity: float,
    rayleigh_number: float,
    characteristic_length: float,
    fluid_properties: FluidProperties,
) -> float:
    
    temperature_difference = (
        rayleigh_number
        * fluid_properties.kinematic_viscosity
        *fluid_properties.thermal_diffusivity
        / (gravity
           *fluid_properties.thermal_expansion_coefficient
           *characteristic_length**3
           )
           
        ) 

    return temperature_difference

def calculate_average_nusselt(
    average_heat_flux: float,
    characteristic_length: float,
    temperature_difference: float,
    fluid_properties: FluidProperties,
) -> float:

    average_nusselt = (abs(average_heat_flux) 
                       * characteristic_length
                       / (fluid_properties.thermal_conductivity
                          *temperature_difference)
    )

    return average_nusselt




# -------------------------------- MAIN --------------------------------

if __name__ == "__main__":

    # ------------------------- INPUT PARAMETERS -------------------------

    fluid = "Air"
    reference_temperature = 300     # K
    pressure = 101325               # Pa
    gravity = 9.81                  # m/s²
    characteristic_length = 0.1     # m

    # ------------------------- FLUID PROPERTIES -------------------------

    air = get_fluid_properties(
        fluid=fluid,
        temperature=reference_temperature,
        pressure=pressure,
    )

    # ------------------------- BENCHMARK DATA ---------------------------

    benchmark_nusselt = {
        1e3: 1.118,
        1e4: 2.243,
        1e5: 4.519,
        1e6: 8.800,
    }

    # ------------------------- FLUID PROPERTIES -------------------------

    print("\nFLUID PROPERTIES")
    print(f"Density: {air.density:.5f} kg/m³")
    print(f"Dynamic viscosity: {air.dynamic_viscosity:.5e} Pa.s")
    print(f"Kinematic viscosity: {air.kinematic_viscosity:.5e} m²/s")
    print(f"Thermal conductivity: {air.thermal_conductivity:.5f} W/(m.K)")
    print(f"Thermal diffusivity: {air.thermal_diffusivity:.5e} m²/s")
    print(f"Thermal expansion coefficient: "
          f"{air.thermal_expansion_coefficient:.5e} 1/K")
    print(f"Prandtl number: {air.prandtl_number:.5f}")

    # ------------------------- PARAMETRIC ANALYSIS ----------------------

    for rayleigh_number, reference_nusselt in benchmark_nusselt.items():

        temperature_difference = calculate_temperature_difference(
            gravity=gravity,
            rayleigh_number=rayleigh_number,
            characteristic_length=characteristic_length,
            fluid_properties=air,
        )

        hot_wall_temperature = (
            reference_temperature + temperature_difference / 2
        )

        cold_wall_temperature = (
            reference_temperature - temperature_difference / 2
        )

        boussinesq_parameter = abs(
            air.thermal_expansion_coefficient * temperature_difference
        )

        # -------------------------- RESULTS ----------------------------

        print("\n" + "-" * 60)
        print(f"Rayleigh number: {rayleigh_number:.0e}")
        print(f"Temperature difference: {temperature_difference:.7f} K")
        print(f"Hot wall temperature: {hot_wall_temperature:.7f} K")
        print(f"Cold wall temperature: {cold_wall_temperature:.7f} K")
        print(f"Boussinesq parameter: {boussinesq_parameter:.7f}")
        print(f"Reference Nusselt number: {reference_nusselt:.3f}")

    