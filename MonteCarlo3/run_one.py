import os, sys
os.add_dll_directory(r"C:\msys64\ucrt64\bin")
import numpy as np
import gastli.Thermal_evolution as therm
import subprocess
os.environ['GASTLI_input_data_path'] = r"Users\ADMIN\Documents\DELFT\gastli_input_data" + "\\"

mass, g_IR, cif, Psurf, Z_env, CO_ratio, k_IR, pow_l, R_guess = map(float, sys.argv[1:10])
file_name = sys.argv[10]

#HARDCODED
Rjup, Teqpl = 11.2, 317.
Tint_array = Tint_array = np.array([20, 35, 70])
CMF = 0.999

my_therm_obj = therm.thermal_evolution(pow_law_formass=pow_l)
my_therm_obj.main(mass, CMF, Teqpl, Tint_array, CO=CO_ratio, FeH_flag=False, Zenv=Z_env, core_water_frac=0., core_iron_frac=cif, Rguess=R_guess, Tguess=800., guillot=True, kappa_IR=k_IR, gamma=g_IR, P_surf=Psurf)
my_therm_obj.solve_thermal_evol_eq()
data = np.zeros((len(my_therm_obj.f_S), 13))
data[:, 0] = my_therm_obj.f_S
data[:, 1] = my_therm_obj.s_mean_TE
data[:, 2] = my_therm_obj.s_top_TE
data[:, 3] = my_therm_obj.Tint_array
data[:, 4] = my_therm_obj.Rtot_TE*Rjup
data[:, 5] = my_therm_obj.Rbulk_TE*Rjup
data[:, 6] = my_therm_obj.Tsurf_TE
data[:, 7] = my_therm_obj.age_points
data[:, 8] = my_therm_obj.Zenv_TE
data[:, 9] = my_therm_obj.Mtot_TE
tmm = CMF + (1-CMF)*my_therm_obj.Zenv_TE
data[:, 10] = tmm
data[:,11] = my_therm_obj.r_core
data[:,12] = my_therm_obj.g_core
header0 = 'f_S s_mean_TE s_top_TE Tint_K Rtot_earth Rbulk_earth Tsurf_K Age_Gyrs Zenv Mtot_earth Zplanet core_radius_km g_core'
np.savetxt(file_name, data, header=header0, comments='',fmt = '%1.4e')
