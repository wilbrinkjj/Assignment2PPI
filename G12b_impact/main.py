import os
#Change these according to your installation
os.add_dll_directory(r"C:\msys64\ucrt64\bin")
os.environ['GASTLI_input_data_path'] = r"Users\ADMIN\Documents\DELFT\gastli_input_data" + "\\"

# Import coupling module
import gastli.Coupling as cpl
import gastli.constants as cte
import subprocess, sys
# Other Python modules
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
# Initialise coupling class
my_coupling = cpl.coupling(pow_law_formass=0.28)

# Input for interior
# Gliese 12b Mass in Earth masses
M_P = 0.9
# Internal temperature
# Median to hot due to impact
Tint_range = np.array([45, 100, 150, 200, 250, 300])
# Equilibrium temperature
# Calculated blackbody temperature
Teqpl = 317
# Core mass fraction
# High number. 0.9999 would have envelope with atmospheric mass
CMF = 0.999
core_iron_fraction = 0.48
Psurf = 55.46

# Envelope log-metallicity can approximate heavier atmosphere
# I'd try putting it higher but it crashes
log_FeHpl = 2.4
Z_env_planet = 0.95
# C/O ratio is solar (and CO2)
CO_planet = 0.55

#Atmo
#The k_IR effect is small, but keeping it high helps convergence
k_IR = 0.1
g_IR = 0.02
# Run coupled interior-atmosphere model
for i_T, Tint in enumerate(Tint_range):
    filepath = "Output/Run_Tint_" + str(Tint) + ".dat"
    if not os.path.isfile(filepath):
        print(f"Run {i_T + 1} of {len(Tint_range)}")
        failed_counter = 0
        R_guess = 0.95
        p_guess = 0.28
        retry = True
        while retry:
            try:
                res = subprocess.run([sys.executable, "run_one.py", str(M_P),  str(g_IR), str(core_iron_fraction), str(Psurf), str(Z_env_planet), str(CO_planet), str(k_IR), str(Tint), str(p_guess), str(R_guess), filepath], timeout=600)
                retry = False
            except:
                failed_counter += 1
                print("Failure ", failed_counter)
                #fudge with parameters if it crashes
                if failed_counter == 1:
                    R_guess = 0.7
                elif failed_counter == 2:
                    R_guess = 1.3
                elif failed_counter == 3:
                    p_guess = 0.27
                    R_guess = 1
                elif failed_counter == 4:
                    p_guess = 0.29
                elif failed_counter == 5:
                    p_guess = 0.27
                    R_guess = 0.7
                else: #give up
                    retry = False
                    failed_counter = 0

        if not os.path.isfile(filepath):
           with open("Output/failed.txt", "a") as fl:
                fl.write(filepath + "\n")

T_list = np.zeros_like(Tint_range)
R_list = np.zeros_like(Tint_range, dtype=float)
for i_T, Tint in enumerate(Tint_range):
    filepath = "Output/Run_Tint_" + str(Tint) + ".dat"
    data = pd.read_csv(filepath, sep='\s+', header=0)
    T_list[i_T] = data['T[K]'].iloc[0]
    R_list[i_T] = data['R[R_Earth]'].iloc[0]



fig, ax = plt.subplots(1,2)
ax[0].plot(Tint_range, T_list)
ax[1].plot(Tint_range, R_list)

ax[0].set_xlabel(r'$T_{int}$ [K]')
ax[1].set_xlabel(r'$T_{int}$ [K]')

ax[0].set_ylabel(r'$T_{surf}$ [K]')
ax[1].set_ylabel(r'R [$R_\oplus$]')

fig.suptitle("sensitivity of Radius and surface temperature to internal heat flux")
fig.tight_layout()
plt.savefig("Impact_sensitivity.pdf")
