import os, sys
os.add_dll_directory(r"C:\msys64\ucrt64\bin")
import numpy as np
import gastli.Coupling as cpl
import subprocess
os.environ['GASTLI_input_data_path'] = r"Users\ADMIN\Documents\DELFT\gastli_input_data" + "\\"

mass, g_IR, cif, Psurf, Z_env, CO_ratio, k_IR, Tintpl, pow_l, R_guess = map(float, sys.argv[1:11])
file_name = sys.argv[11]

#HARDCODED
Rjup, Teqpl = 11.2, 328.
CMF = 0.999

my_coupling = cpl.coupling(pow_law_formass=pow_l)
my_coupling.main(mass, CMF, Teqpl, Tintpl, CO=CO_ratio, FeH_flag=False, Zenv=Z_env, P_surf=Psurf, core_water_frac=0.00, core_iron_frac=cif, Rguess=R_guess, guillot=True, gamma=g_IR, kappa_IR=k_IR)

data = np.zeros((1,5))
i = my_coupling.myplanet.intrf[1] - 1
r = my_coupling.myplanet.r
R = r[i]/6371000
T_surf = my_coupling.T_surf
rho_surf = my_coupling.myatmmodel.rho_ode[-1]
R_bulk = my_coupling.Rbulk_Rjup*Rjup
Rtot = my_coupling.Rtot
data[0,0] = R
data[0,1] = T_surf
data[0,2] = rho_surf
data[0,3] = R_bulk
data[0,4] = Rtot
header0 = 'R[R_Earth] T[K] rho[kg/m3] Rbulk[R_Earth] Rtot[R_earth]'
np.savetxt(file_name, data, header=header0, comments='',fmt = '%1.4e')
