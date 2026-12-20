import os
#Change these according to your installation
os.add_dll_directory(r"C:\msys64\ucrt64\bin")
os.environ['GASTLI_input_data_path'] = r"Users\ADMIN\Documents\DELFT\gastli_input_data" + "\\"

# Import coupling module
import gastli.Coupling as cpl
# Other Python modules
import numpy as np
# Initialise coupling class
my_coupling = cpl.coupling(pow_law_formass=0.28)

# Input for interior
# Venus Mass in Earth masses
M_P = 0.81499
# Internal temperature
# This mimics an Earth-like internal heat flux
Tintpl = 30
# Equilibrium temperature
# I put Venus' blackbody temperature at zero albedo as required by gastli
Teqpl = 328
# Core mass fraction
# High number. 0.9999 would have envelope with atmospheric mass
# 0.999 ensures convergence across models
CMF = 0.999
core_iron_fraction = 0.37

# Envelope log-metallicity can approximate heavier atmosphere
# 0.95 creates an almost-steam atmosphere
log_FeHpl = 2.4
Z_env_planet = 0.95
# C/O ratio is solar (and CO2). Not very influential
CO_planet = 0.55

#Atmo
#The k_IR effect is small, but keeping it high helps convergence
k_IR = 0.1
g_IR = 0.018
# Run coupled interior-atmosphere model
my_coupling.main(M_P, CMF, Teqpl, Tintpl, CO=CO_planet, FeH_flag=False, Zenv=Z_env_planet, P_surf=92, core_water_frac=0.00, core_iron_frac=core_iron_fraction, Rguess=1, guillot=True, gamma=g_IR, kappa_IR=k_IR)

# Output
print("Total planet mass M [M_earth] = ",my_coupling.Mtot)
print("Temperature at surface = ",my_coupling.T_surf)
print("Planet bulk radius [R_earth] = ",my_coupling.Rbulk_Rjup*11.2)
print("Total planet radius [R_earth] = ",my_coupling.Rtot*11.2)

#extract core parameters, considered to be the parameters of the solid planet
i = my_coupling.myplanet.intrf[1] - 1
r = my_coupling.myplanet.r
p = my_coupling.myplanet.P
T = my_coupling.myplanet.T
g = my_coupling.myplanet.g

print(f"Core radius: {r[i]/6051800} R_venus")
#pressure and temperature are not very meaningful due to the envelope
print(f"Core pressure: {p[i]/1e5} bar")
print(f"Core temperature: {T[i]} K")
print(f"Core gravity: {g[i]} m/s2")

# more modules
import gastli.constants as cte
import matplotlib.pyplot as plt
# Jupiter radius in Earth radii
Rjup_Rearth = 11.2
xmax = Rjup_Rearth*my_coupling.Rbulk_Rjup

# Export interior profiles for MATLAB
# columns: radius [R_earth], gravity [m/s2], pressure [GPa], temperature [K], density [kg/m3]
radius = my_coupling.myplanet.r / cte.constants.r_e
np.savetxt('interior_profiles.csv',
           np.column_stack([radius,
                            my_coupling.myplanet.g,
                            my_coupling.myplanet.P / 1e9,
                            my_coupling.myplanet.T,
                            my_coupling.myplanet.rho]),
           delimiter=',',
           header='radius_Rearth,gravity_ms2,pressure_GPa,temperature_K,density_kgm3',
           comments='')


# Plot interior profiles
fig = plt.figure(figsize=(6, 30))
# Panel 1: gravity
ax = fig.add_subplot(4, 1, 1)
plt.plot(my_coupling.myplanet.r / cte.constants.r_e, my_coupling.myplanet.g, '-', color='lime')
plt.xlabel(r'Radius [$R_{\oplus}$]', fontsize=16)
plt.ylabel(r'Gravity acceleration [$m/s^{2}$]', fontsize=16)
plt.xlim(0, xmax)
plt.ylim(0, 1.1 * np.nanmax(my_coupling.myplanet.g))
# Panel 2: pressure
ax = fig.add_subplot(4, 1, 2)
plt.plot(my_coupling.myplanet.r / cte.constants.r_e, my_coupling.myplanet.P / 1e9, '-', color='blue')
plt.xlabel(r'Radius [$R_{\oplus}$]', fontsize=16)
plt.ylabel('Pressure [GPa]', fontsize=16)
plt.xlim(0, xmax)
plt.ylim(0, 1.1 * np.amax(my_coupling.myplanet.P / 1e9))
# Panel 3: temperature
ax = fig.add_subplot(4, 1, 3)
plt.plot(my_coupling.myplanet.r / cte.constants.r_e, my_coupling.myplanet.T, '-', color='magenta')
plt.xlabel(r'Radius [$R_{\oplus}$]', fontsize=16)
plt.ylabel('Temperature [K]', fontsize=16)
plt.xlim(0, xmax)
plt.ylim(0, 1.1 * np.amax(my_coupling.myplanet.T))
# Panel 4: density
ax = fig.add_subplot(4, 1, 4)
plt.plot(my_coupling.myplanet.r / cte.constants.r_e, my_coupling.myplanet.rho, '-', color='red')
plt.xlabel(r'Radius [$R_{\oplus}$]', fontsize=16)
plt.ylabel(r'Density [$kg/m^{3}$]', fontsize=16)
plt.xlim(0, xmax)
plt.ylim(0, 1.1 * np.nanmax(my_coupling.myplanet.rho))
# Save figure
plt.tight_layout()
fig.savefig('interior_structure_profiles_no_s.pdf', bbox_inches='tight', format='pdf', dpi=1000)
plt.close(fig)


#Plot atmosphere
fig, ax = plt.subplots(1, 3)

height = my_coupling.myatmmodel.r - my_coupling.Rbulk_Rjup*11.2*cte.constants.r_e
ax[0].plot(height/1000, my_coupling.myatmmodel.T_ode)
ax[0].set_xlabel(r'Height [km]', fontsize=16)
ax[0].set_ylabel(r'Temperature [K]', fontsize=16)
ax[1].plot(height/1000, my_coupling.myatmmodel.P_ode/1e5)
ax[1].set_xlabel(r'Height [km]', fontsize=16)
ax[1].set_ylabel(r'Pressure [bar]', fontsize=16)
ax[2].plot(height/1000, my_coupling.myatmmodel.rho_ode)
ax[2].set_xlabel(r'Height [km]', fontsize=16)
ax[2].set_ylabel(r'Density [kg/m$^3$]', fontsize=16)
plt.tight_layout()
fig.savefig('Atmosphere.pdf', bbox_inches='tight', format='pdf', dpi=1000)
plt.show()
plt.close(fig)


