import os
#Change these according to your installation
os.add_dll_directory(r"C:\msys64\ucrt64\bin")
os.environ['GASTLI_input_data_path'] = r"Users\ADMIN\Documents\DELFT\gastli_input_data" + "\\"

# Import coupling module
import gastli.Coupling as cpl
# Other Python modules
import numpy as np
# Initialise coupling class
my_coupling = cpl.coupling()

# Input for interior
# Tryin a 2 M_Earth planet
M_P = 2.
# Internal temperature
# I put the surface temperature
Tintpl = 288.
# Equilibrium temperature
# I put Earth's blackbody temperature
Teqpl = 255.
# Core mass fraction
# High number
CMF = 0.99

# Envelope log-metallicity is solar
# I'd try putting it higher but it crashes
log_FeHpl = 0
# C/O ratio is solar
CO_planet = 0.55
# Run coupled interior-atmosphere model
my_coupling.main(M_P, CMF, Teqpl, Tintpl, CO=CO_planet, log_FeH=log_FeHpl)

#This number is negative, which is probablt wrong
print(my_coupling.Rtot/11.2)

# more modules
import gastli.constants as cte
import matplotlib.pyplot as plt
# Jupiter radius in Earth radii
Rjup_Rearth = 11.2
xmax = Rjup_Rearth*my_coupling.Rbulk_Rjup
# Plot interior profiles
fig = plt.figure(figsize=(6, 30))
# Panel 1: gravity
ax = fig.add_subplot(5, 1, 1)
plt.plot(my_coupling.myplanet.r / cte.constants.r_e, my_coupling.myplanet.g, '-', color='lime')
plt.xlabel(r'Radius [$R_{\oplus}$]', fontsize=16)
plt.ylabel(r'Gravity acceleration [$m/s^{2}$]', fontsize=16)
plt.xlim(0, xmax)
plt.ylim(0, 1.1 * np.nanmax(my_coupling.myplanet.g))
# Panel 2: pressure
ax = fig.add_subplot(5, 1, 2)
plt.plot(my_coupling.myplanet.r / cte.constants.r_e, my_coupling.myplanet.P / 1e9, '-', color='blue')
plt.xlabel(r'Radius [$R_{\oplus}$]', fontsize=16)
plt.ylabel('Pressure [GPa]', fontsize=16)
plt.xlim(0, xmax)
plt.ylim(0, 1.1 * np.amax(my_coupling.myplanet.P / 1e9))
# Panel 3: temperature
ax = fig.add_subplot(5, 1, 3)
plt.plot(my_coupling.myplanet.r / cte.constants.r_e, my_coupling.myplanet.T, '-', color='magenta')
plt.xlabel(r'Radius [$R_{\oplus}$]', fontsize=16)
plt.ylabel('Temperature [K]', fontsize=16)
plt.xlim(0, xmax)
plt.ylim(0, 1.1 * np.amax(my_coupling.myplanet.T))
# Panel 4: density
ax = fig.add_subplot(5, 1, 4)
plt.plot(my_coupling.myplanet.r / cte.constants.r_e, my_coupling.myplanet.rho, '-', color='red')
plt.xlabel(r'Radius [$R_{\oplus}$]', fontsize=16)
plt.ylabel(r'Density [$kg/m^{3}$]', fontsize=16)
plt.xlim(0, xmax)
plt.ylim(0, 1.1 * np.nanmax(my_coupling.myplanet.rho))
# Panel 5: entropy
ax = fig.add_subplot(5, 1, 5)
plt.plot(my_coupling.myplanet.r / cte.constants.r_e, my_coupling.myplanet.entropy/1e6, '-', color='black')
plt.xlabel(r'Radius [$R_{\oplus}$]', fontsize=16)
plt.ylabel(r'Entropy [MJ/kg/K]', fontsize=16)
plt.xlim(0, xmax)
plt.ylim(0, 1.1 * np.nanmax(my_coupling.myplanet.entropy/1e6))
# Save figure
fig.savefig('interior_structure_profiles.pdf', bbox_inches='tight', format='pdf', dpi=1000)
plt.close(fig)
