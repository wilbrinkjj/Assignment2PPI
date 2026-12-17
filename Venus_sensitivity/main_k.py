import os
import numpy as np
import subprocess, sys
import pandas as pd
import  matplotlib.pyplot as plt
#Change these according to your installation
os.add_dll_directory(r"C:\msys64\ucrt64\bin")
os.environ['GASTLI_input_data_path'] = r"Users\ADMIN\Documents\DELFT\gastli_input_data" + "\\"
import gastli.Coupling as cpl


# Input for interior
# Venus Mass in Earth masses
M_P = 0.815
# Internal temperature
# This mimics an Earth-like internal heat flux
Tintpl = np.array([25, 30, 35, 40])
# Equilibrium temperature
# I put Venus' blackbody temperature
Teqpl = 328
# Core mass fraction
# High number. 0.9999 would have envelope with atmospheric mass
CMF = 0.999

# Envelope log-metallicity can approximate heavier atmosphere
# I'd try putting it higher but it crashes
# It's the envelope so it shouldn't matter much
log_FeHpl = 2.4
Z_env_planet = 0.95
# C/O ratio is solar (and CO2)
CO_planet = 0.55

#Atmo
#The k_IR effect is small, but keeping it high helps convergence
k_IR = np.array([0.01, 0.05, 0.1, 0.15, 0.2])
g_IR = 0.018
# Run coupled interior-atmosphere model

n_model = len(Tintpl)*len(k_IR)
counter = 0
for i_T, Tint in enumerate(Tintpl):
    for i_k, k in enumerate(k_IR):
        filepath = 'Output2/Run_Tint_' + str(Tint) + '_k_IR_' + "{:4.2f}".format(k) + '.dat'
        counter +=1
        if not os.path.isfile(filepath):
            print(f"Run {counter} of {n_model}")
            failed_counter = 0
            R_guess = 0.95
            p_guess = 0.28
            retry = True
            while retry:
                try:
                    res = subprocess.run([sys.executable, "run_one.py", str(M_P),  str(g_IR), str(0.37), str(92), str(Z_env_planet), str(CO_planet), str(k), str(Tint), str(p_guess), str(R_guess), filepath], timeout=600)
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


T_matr = np.zeros((len(Tintpl), len(k_IR)))
R_matr = np.zeros((len(Tintpl), len(k_IR)))
rho_matr = np.zeros((len(Tintpl), len(k_IR)))
for i_T, Tint in enumerate(Tintpl):
    for i_k, k in enumerate(k_IR):
        filepath = 'Output2/Run_Tint_' + str(Tint) + '_k_IR_' + "{:4.2f}".format(k) + '.dat'
        data = pd.read_csv(filepath, sep='\s+', header=0)
        T_matr[i_T, i_k] = data['T[K]'].iloc[0]
        R_matr[i_T, i_k] = data['R[R_Earth]'].iloc[0]
        rho_matr[i_T, i_k] = data['rho[kg/m3]'].iloc[0]

fig, ax = plt.subplots(1, 3)
px = 1/plt.rcParams['figure.dpi']  # compute pixel size for figure sizing
fig.set_figheight(600*px)
fig.set_figwidth(1200*px)
for i_T, Tint in enumerate(Tintpl):
    ax[0].plot(k_IR, R_matr[i_T,:])
    ax[1].plot(k_IR, T_matr[i_T,:])
    ax[2].plot(k_IR, rho_matr[i_T,:])

ax[0].set_xlabel('k_IR')
ax[1].set_xlabel('k_IR')
ax[2].set_xlabel('k_IR')
ax[0].set_ylabel(r'R [$R_\oplus$]')
ax[1].set_ylabel(r'$T_{surf}$ [K]')
ax[2].set_ylabel(r'$\rho_{surf}$ [kg/m$^3$]')
ax[0].legend([f"Tint = {Tint} [K]" for Tint in Tintpl])
plt.suptitle('sensitivity of R and T to k_IR and Tint')
plt.tight_layout()
plt.savefig('sensitivity_kIR_Tint.png')
plt.show()
