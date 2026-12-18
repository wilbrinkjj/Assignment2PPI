import os
#Change these according to your installation
os.add_dll_directory(r"C:\msys64\ucrt64\bin")
os.environ['GASTLI_input_data_path'] = r"Users\ADMIN\Documents\DELFT\gastli_input_data" + "\\"

# Import coupling module
import gastli.Coupling as cpl
import gastli.constants as cte
# Other Python modules
import numpy as np
import pandas as pd
import subprocess, sys
import matplotlib.pyplot as plt
# Initialise coupling class
my_coupling = cpl.coupling(pow_law_formass=0.28)

# Input for interior
# Gliese 12b Mass in Earth masses
M_P = 0.95
# Internal temperature
# This mimics an Earth-like internal heat flux
Tintpl = 30
# Equilibrium temperature
# Calculated blackbody temperature
Teqpl = 317
# Core mass fraction
# High number. 0.9999 would have envelope with atmospheric mass
CMF = 0.999
core_iron_fraction = 0.37

# Envelope log-metallicity can approximate heavier atmosphere
log_FeHpl = 2.4
Z_env_planet = 0.95
# C/O ratio is solar (and CO2)
CO_planet = 0.55

#Atmo
#The k_IR effect is small, but keeping it high helps convergence
k_IR = 0.1
g_IR = 0.018


#Variable parameters
Z_env_range = np.array([0.5, 0.75, 0.95])
CO_range = np.array([0.1, 0.55, 0.7])
k_IR_range = np.array([0.01, 0.05, 0.1, 0.15, 0.2])
g_IR_range = np.array([0.01, 0.015, 0.02, 0.025])
Tint_range = np.array([20, 30, 50])
cif_range = np.array([0.37, 0.5, 0.65])


#sensitivity to Z_env and CO
n_model = len(Z_env_range)*len(CO_range)
counter = 0
for i_CO, CO_r in enumerate(CO_range):
    for i_Z, Z_env in enumerate(Z_env_range):
        filepath = 'Output/Run_Z_' + "{:4.2f}".format(Z_env) + '_CO_' + "{:4.2f}".format(CO_r) + '.dat'
        counter +=1
        if not os.path.isfile(filepath):
            print(f"Run {counter} of {n_model}")
            failed_counter = 0
            R_guess = 0.95
            p_guess = 0.28
            retry = True
            while retry:
                try:
                    res = subprocess.run([sys.executable, "run_one.py", str(M_P),  str(g_IR), str(core_iron_fraction), str(92), str(Z_env), str(CO_r), str(k_IR), str(Tintpl), str(p_guess), str(R_guess), filepath], timeout=600)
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

#read data
T_matr = np.zeros((len(CO_range), len(Z_env_range)))
R_matr = np.zeros_like(T_matr)
rho_matr = np.zeros_like(T_matr)
for i_CO, CO_r in enumerate(CO_range):
    for i_Z, Z_env in enumerate(Z_env_range):
        filepath = 'Output/Run_Z_' + "{:4.2f}".format(Z_env) + '_CO_' + "{:4.2f}".format(CO_r) + '.dat'
        data = pd.read_csv(filepath, sep='\s+', header=0)
        T_matr[i_CO, i_Z] = data['T[K]'].iloc[0]
        R_matr[i_CO, i_Z] = data['R[R_Earth]'].iloc[0]
        rho_matr[i_CO, i_Z] = data['rho[kg/m3]'].iloc[0]

fig, ax = plt.subplots(1, 3)
px = 1/plt.rcParams['figure.dpi']  # compute pixel size for figure sizing
fig.set_figheight(600*px)
fig.set_figwidth(1200*px)
for i_Z, Z_env in enumerate(Z_env_range):
    ax[0].plot(CO_range, R_matr[:,i_Z])
    ax[1].plot(CO_range, T_matr[:,i_Z])
    ax[2].plot(CO_range, rho_matr[:,i_Z])

ax[0].set_xlabel('C/O ratio')
ax[1].set_xlabel('C/O ratio')
ax[2].set_xlabel('C/O ratio')
ax[0].set_ylabel(r'M [$M_\oplus$]')
ax[1].set_ylabel(r'$T_{surf}$ [K]')
ax[2].set_ylabel(r'$\rho_{surf}$ [kg/m$^3$]')
ax[0].legend([f"Zenv = {Zenv}" for Zenv in Z_env_range])
plt.suptitle('sensitivity of R, T and rho to C/O and Zenv')
plt.tight_layout()
plt.savefig('sensitivity_ZCO.png')


#sensitivity to k_IR and g_IR
n_model = len(k_IR_range)*len(g_IR_range)
counter = 0
for i_k, k in enumerate(k_IR_range):
    for i_g, g in enumerate(g_IR_range):
        filepath = 'Output/Run_k_' + "{:4.2f}".format(k) + '_g_' + "{:5.3f}".format(g) + '.dat'
        counter +=1
        if not os.path.isfile(filepath):
            print(f"Run {counter} of {n_model}")
            failed_counter = 0
            R_guess = 0.95
            p_guess = 0.28
            retry = True
            while retry:
                try:
                    res = subprocess.run([sys.executable, "run_one.py", str(M_P),  str(g), str(core_iron_fraction), str(92), str(Z_env_planet), str(CO_planet), str(k), str(Tintpl), str(p_guess), str(R_guess), filepath], timeout=600)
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


#read data
T_matr = np.zeros((len(k_IR_range), len(g_IR_range)))
R_matr = np.zeros_like(T_matr)
rho_matr = np.zeros_like(T_matr)
for i_k, k in enumerate(k_IR_range):
    for i_g, g in enumerate(g_IR_range):
        filepath = 'Output/Run_k_' + "{:4.2f}".format(k) + '_g_' + "{:5.3f}".format(g) + '.dat'
        data = pd.read_csv(filepath, sep='\s+', header=0)
        T_matr[i_k, i_g] = data['T[K]'].iloc[0]
        R_matr[i_k, i_g] = data['R[R_Earth]'].iloc[0]
        rho_matr[i_k, i_g] = data['rho[kg/m3]'].iloc[0]

fig, ax = plt.subplots(1, 3)
px = 1/plt.rcParams['figure.dpi']  # compute pixel size for figure sizing
fig.set_figheight(600*px)
fig.set_figwidth(1200*px)
for i_g, g in enumerate(g_IR_range):
    ax[0].plot(k_IR_range, R_matr[:,i_g])
    ax[1].plot(k_IR_range, T_matr[:,i_g])
    ax[2].plot(k_IR_range, rho_matr[:,i_g])

ax[0].set_xlabel('k_IR')
ax[1].set_xlabel('k_IR')
ax[2].set_xlabel('k_IR')
ax[0].set_ylabel(r'M [$M_\oplus$]')
ax[1].set_ylabel(r'$T_{surf}$ [K]')
ax[2].set_ylabel(r'$\rho_{surf}$ [kg/m$^3$]')
ax[0].legend([f"k_IR = {g}" for g in g_IR_range])
plt.suptitle('sensitivity of R, T and rho to k_IR and g_IR ')
plt.tight_layout()
plt.savefig('sensitivity_gk.png')




#sensitivity to Tint and core iron fraction
n_model = len(Tint_range)*len(cif_range)
counter = 0
for i_cif, cif in enumerate(cif_range):
    for i_Tint, Tint in enumerate(Tint_range):
        filepath = 'Output/Run_Tint_' + str(Tint) + '_g_' + "{:4.2f}".format(cif) + '.dat'
        counter +=1
        if not os.path.isfile(filepath):
            print(f"Run {counter} of {n_model}")
            failed_counter = 0
            R_guess = 0.95
            p_guess = 0.28
            retry = True
            while retry:
                try:
                    res = subprocess.run([sys.executable, "run_one.py", str(M_P),  str(g_IR), str(cif), str(92), str(Z_env_planet), str(CO_planet), str(k_IR), str(Tint), str(p_guess), str(R_guess), filepath], timeout=600)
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


#read data
T_matr = np.zeros((len(Tint_range), len(cif_range)))
R_matr = np.zeros_like(T_matr)
rho_matr = np.zeros_like(T_matr)
for i_cif, cif in enumerate(cif_range):
    for i_Tint, Tint in enumerate(Tint_range):
        filepath = 'Output/Run_Tint_' + str(Tint) + '_g_' + "{:4.2f}".format(cif) + '.dat'
        data = pd.read_csv(filepath, sep='\s+', header=0)
        T_matr[i_Tint, i_cif] = data['T[K]'].iloc[0]
        R_matr[i_Tint, i_cif] = data['R[R_Earth]'].iloc[0]
        rho_matr[i_Tint, i_cif] = data['rho[kg/m3]'].iloc[0]

fig, ax = plt.subplots(1, 3)
px = 1/plt.rcParams['figure.dpi']  # compute pixel size for figure sizing
fig.set_figheight(600*px)
fig.set_figwidth(1200*px)
for i_cif, cif in enumerate(cif_range):
    ax[0].plot(Tint_range, R_matr[:,i_cif])
    ax[1].plot(Tint_range, T_matr[:,i_cif])
    ax[2].plot(Tint_range, rho_matr[:,i_cif])

ax[0].set_xlabel(r'$T_{int}')
ax[1].set_xlabel(r'$T_{int}')
ax[2].set_xlabel(r'$T_{int}')
ax[0].set_ylabel(r'M [$M_\oplus$]')
ax[1].set_ylabel(r'$T_{surf}$ [K]')
ax[2].set_ylabel(r'$\rho_{surf}$ [kg/m$^3$]')
ax[0].legend([f"CIF = {cif}" for cif in cif_range])
plt.suptitle('sensitivity of R, T and rho to core iron fraction and internal temperature')
plt.tight_layout()
plt.savefig('sensitivity_cif_Tint.png')

