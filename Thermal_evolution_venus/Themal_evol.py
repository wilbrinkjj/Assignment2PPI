import os
#Change these according to your installation
os.add_dll_directory(r"C:\msys64\ucrt64\bin")
os.environ['GASTLI_input_data_path'] = r"Users\ADMIN\Documents\DELFT\gastli_input_data" + "\\"

# Import GASTLI thermal module
import gastli.Thermal_evolution as therm
import gastli.constants as cte
# Other Python modules
import numpy as np
# Create thermal evolution class object
my_therm_obj = therm.thermal_evolution(pow_law_formass=0.28)
# Input for interior
M_P = 0.815     # Earth units
# Equilibrium temperatures
Teqpl = 328.
# Core mass fraction
CMF = 0.999
Z_env = 0.95
Tint_array = np.asarray([15, 20, 30, 40, 50, 70, 90, 120, 150, 200, 250])
# Run sequence of interior models at different internal temperatures
rerun = True
if not os.path.isfile('thermal_sequence_Venus.dat') or rerun:
    my_therm_obj.main(M_P, CMF, Teqpl, Tint_array, FeH_flag=False, core_water_frac=0., core_iron_frac=0.37, guillot=True, gamma=0.018, kappa_IR=0.1, P_surf=92, Zenv=Z_env, CO=0.55, Rguess=1)
    # Recommended: save sequence of interior models in case thermal evol eq. solver stops
    Rjup = 11.2  # Jupiter radius in Earth units
    data = np.zeros((len(my_therm_obj.f_S),8))
    data[:,0] = my_therm_obj.f_S
    data[:,1] = my_therm_obj.s_mean_TE
    data[:,2] = my_therm_obj.s_top_TE
    data[:,3] = my_therm_obj.Tint_array
    data[:,4] = my_therm_obj.Rtot_TE*Rjup
    data[:,5] = my_therm_obj.Rbulk_TE*Rjup
    data[:,6] = my_therm_obj.Tsurf_TE
    data[:,7] = my_therm_obj.r_core/cte.constants.r_e
    fmt = '%1.4e','%1.4e','%1.4e','%1.4e','%1.4e','%1.4e','%1.4e', '%1.4e'
    np.savetxt('thermal_sequence_Venus.dat', data,header='f_S s_mean_TE s_top_TE Tint Rtot Rbulk Tsurf Rcore',comments='',fmt=fmt)

# Import GASTLI thermal module
import gastli.Thermal_evolution as therm
# Other Python modules
import numpy as np
import matplotlib.pyplot as plt
from scipy import interpolate
import pandas as pd
# Create thermal evolution class
my_therm_obj = therm.thermal_evolution()
# Read in data saved in step 1
data = pd.read_csv('thermal_sequence_Venus.dat', sep='\s+',header=None,skiprows=1)
my_therm_obj.f_S = data[0]
my_therm_obj.s_mean_TE = data[1]
my_therm_obj.s_top_TE = data[2]
my_therm_obj.Tint_array = data[3]
my_therm_obj.Rtot_TE = data[4]
my_therm_obj.Rbulk_TE = data[5]
my_therm_obj.Tsurf_TE = data[6]
my_therm_obj.r_core = data[7]
my_therm_obj.solve_thermal_evol_eq(t_Gyr=np.linspace(2.1e-6, 7., 1000))
# Plot thermal evolution
fig = plt.figure(figsize=(6, 6))
ax = fig.add_subplot(1, 1, 1)
plt.title(r"Envelope composition: 20 $\times$ solar")
plt.plot(my_therm_obj.t_Gyr, my_therm_obj.Rtot_solution, '-', color='springgreen', linewidth=4.) #,label="CMF = 0.9")
plt.plot(my_therm_obj.age_points, my_therm_obj.r_core, 'o', color='springgreen', markeredgecolor='k')
plt.text(5, 1,"CMF = 0.999")
# HAT-P-26 b radius and age data
yerr = np.zeros((2,1))
yerr[0,0] = 0.
yerr[1,0] = 0.
xerr = np.zeros((2,1))
xerr[0,0] = 1.
xerr[1,0] = 1.
plt.errorbar([4.5],[0.95], yerr, xerr,'X',color='black',label="HAT-P-26 b")
plt.legend()
plt.ylabel(r'Radius [$R_{\oplus}$]', fontsize=14)
plt.xlabel(r'Age [Gyrs]', fontsize=14)
plt.xlim(0.,7)
plt.ylim(0.,2.)
# Save figure
fig.savefig('thermal_evolution_HATP26b_20xsolar.pdf', bbox_inches='tight', format='pdf', dpi=1000)
plt.close(fig)

# Plot thermal evolution
fig = plt.figure(figsize=(19, 6))
# Entropy
ax = fig.add_subplot(1, 3, 1)
plt.plot(my_therm_obj.t_Gyr, my_therm_obj.S_solution/1e6, linestyle='solid', color='black',linewidth=4)
plt.plot(my_therm_obj.age_points, my_therm_obj.s_top_TE/1e6, 'o', color='grey', markeredgecolor='k')
plt.ylabel(r'Entropy [MJ/kg/K]', fontsize=14)
plt.xlabel(r'Age [Gyrs]', fontsize=14)
ax.set_xscale('log')
plt.xlim(1e-2,12.)
plt.ylim(0.03,0.12)
plt.legend()
# Internal (or intrinsic) temperature
ax = fig.add_subplot(1, 3, 2)
plt.plot(my_therm_obj.t_Gyr, my_therm_obj.Tint_solution, linestyle='solid', color='black',linewidth=4)
plt.plot(my_therm_obj.age_points, my_therm_obj.Tint_array, 'o', color='grey', markeredgecolor='k')
plt.ylabel(r'T$_{int}$ [K]', fontsize=14)
plt.xlabel(r'Age [Gyrs]', fontsize=14)
ax.set_xscale('log')
plt.xlim(1e-2,12.)
plt.ylim(0.,1000)
# Luminosity
ax = fig.add_subplot(1, 3, 3)
sigma = 5.67e-8
Lsun = 3.846e26
Lint = (4 * np.pi * sigma * (my_therm_obj.Rtot_TE*11.2*cte.constants.r_e)**2 * my_therm_obj.Tint_array**4)/Lsun
Lsolution = (4 * np.pi * sigma * (my_therm_obj.Rtot_solution*11.2*cte.constants.r_e)**2 *\
          my_therm_obj.Tint_solution**4)/Lsun
plt.plot(my_therm_obj.t_Gyr, Lsolution, linestyle='solid', color='black',linewidth=4)
plt.plot(my_therm_obj.age_points, Lint, 'o', color='grey', markeredgecolor='k')
plt.ylabel(r'Luminosity [L$_{sun}$]', fontsize=14)
plt.xlabel(r'Age [Gyrs]', fontsize=14)
ax.set_yscale('log')
ax.set_xscale('log')
plt.xlim(1e-2,12.)
# Save plot
fig.savefig('thermal_evolution_all.pdf', bbox_inches='tight', format='pdf', dpi=1000)
plt.close(fig)
