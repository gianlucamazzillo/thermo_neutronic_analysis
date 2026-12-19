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

def calculate_relative_change (
        previous_value: float,
        current_value: float,
) -> float:

    if previous_value == 0:
        raise ValueError('Previous value cannot be zero')

    relative_change = (
        (current_value - previous_value)
        / previous_value
        *100
    )

    return relative_change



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

    # ------------------------- CFD FLUID PROPERTIES -------------------------

    # ---------------------- CFD FLUID PROPERTIES ----------------------

    cfd_air = FluidProperties(
        density=1.177,
        dynamic_viscosity=1.177 * 1.57e-5,
        kinematic_viscosity=1.57e-5,
        thermal_conductivity=1.177 * 1007 * 2.22e-5,
        specific_heat=1007.0,
        prandtl_number=1.57e-5 / 2.22e-5,
        thermal_diffusivity=2.22e-5,
        thermal_expansion_coefficient=3.333e-3,
    )

    # ------------------------- CFD DATA -------------------------------

    depth = 1.0  # m
    wall_area = characteristic_length * depth  # m²

    cfd_results = {
        "M1": {
            "cells": 56644,
            "nusselt_number": 8.8422114,
            "hot_heat_rate": 2.4800948,
            "cold_heat_rate": -2.4800946,
            "maximum_velocity": 0.049090972,
        },
        "M2": {
            "cells": 226576,
            "nusselt_number": 8.8278239,
            "hot_heat_rate": 2.4760593,
            "cold_heat_rate": -2.4760593,
            "maximum_velocity": 0.049084970,
        },
        "M3": {
            "cells": 906304,
            "nusselt_number": 8.8251474,
            "hot_heat_rate": 2.4753086,
            "cold_heat_rate": -2.4742247,
            "maximum_velocity": 0.049086752,
        },
    }

    # ---------------------- PARAMETRIC ANALYSIS -----------------------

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

        print("\n" + "-" * 60)
        print(f"Rayleigh number: {rayleigh_number:.0e}")
        print(f"Temperature difference: {temperature_difference:.7f} K")
        print(f"Hot wall temperature: {hot_wall_temperature:.7f} K")
        print(f"Cold wall temperature: {cold_wall_temperature:.7f} K")
        print(f"Boussinesq parameter: {boussinesq_parameter:.7f}")
        print(f"Reference Nusselt number: {reference_nusselt:.3f}")

    # ---------------------- CFD VERIFICATION --------------------------

    target_rayleigh = 1e6
    reference_wall_nusselt = 8.817

    cfd_temperature_difference = calculate_temperature_difference(
        gravity=gravity,
        rayleigh_number=target_rayleigh,
        characteristic_length=characteristic_length,
        fluid_properties=cfd_air,
    )

    cfd_hot_temperature = (
        reference_temperature + cfd_temperature_difference / 2
    )

    cfd_cold_temperature = (
        reference_temperature - cfd_temperature_difference / 2
    )

    cfd_boussinesq_parameter = abs(
        cfd_air.thermal_expansion_coefficient
        * cfd_temperature_difference
    )

    print("\nCFD BOUNDARY CONDITIONS")
    print(f"Temperature difference: {cfd_temperature_difference:.7f} K")
    print(f"Hot wall temperature: {cfd_hot_temperature:.7f} K")
    print(f"Cold wall temperature: {cfd_cold_temperature:.7f} K")
    print(f"Boussinesq parameter: {cfd_boussinesq_parameter:.7f}")

    # ------------------------- CFD RESULTS ----------------------------

    for mesh, results in cfd_results.items():

        hot_heat_rate = results["hot_heat_rate"]
        cold_heat_rate = results["cold_heat_rate"]
        numerical_nusselt = results["nusselt_number"]

        average_heat_flux = hot_heat_rate / wall_area

        calculated_nusselt = calculate_average_nusselt(
            average_heat_flux=average_heat_flux,
            characteristic_length=characteristic_length,
            temperature_difference=cfd_temperature_difference,
            fluid_properties=cfd_air,
        )

        benchmark_error = calculate_relative_error(
            numerical_value=numerical_nusselt,
            reference_value=reference_wall_nusselt,
        )

        energy_balance = hot_heat_rate + cold_heat_rate

        energy_imbalance = (
            abs(energy_balance)
            / abs(hot_heat_rate)
            * 100
        )

        print("\n" + "-" * 60)
        print(f"Mesh: {mesh}")
        print(f"Cells: {results['cells']}")
        print(f"Average heat flux: {average_heat_flux:.7f} W/m²")
        print(f"Calculated Nusselt: {calculated_nusselt:.7f}")
        print(f"Fluent Nusselt: {numerical_nusselt:.7f}")
        print(f"Benchmark error: {benchmark_error:.7f}%")
        print(f"Energy balance: {energy_balance:.7e} W")
        print(f"Energy imbalance: {energy_imbalance:.7f}%")

    mesh_pairs = [
        ('M1', 'M2'),
        ('M2', 'M3'),
    ]

    for previous_mesh, current_mesh in mesh_pairs:

        previous = cfd_results[previous_mesh]
        current = cfd_results[current_mesh]

        nusselt_change = calculate_relative_change(
            previous_value = previous['nusselt_number'],
            current_value = current['nusselt_number'],
        )

        velocity_change = calculate_relative_change(
            previous_value = previous['maximum_velocity'],
            current_value = current['maximum_velocity'],
        )

        heat_rate_change = calculate_relative_change(
            previous_value = previous['hot_heat_rate'],
            current_value = current['hot_heat_rate'],
        )

        refinement_ratio = (
            current['cells'] / previous['cells']
        ) **0.5

        print("\n" + "-" * 60)
        print(f'Mesh refinement: {previous_mesh} -> {current_mesh}')
        print(f'Refinement ratio: {refinement_ratio:.2f}')
        print(f'Relative change in Nusselt number: {nusselt_change:.7f}%')
        print(f'Relative change in maximum velocity: {velocity_change:.7f}%')
        print(f'Relative change in heat rate: {heat_rate_change:.7f}%')