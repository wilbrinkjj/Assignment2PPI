# Import coupling module

# Other Python modules
import numpy as np
import os
import subprocess, sys

os.add_dll_directory(r"C:\msys64\ucrt64\bin")
os.environ['GASTLI_input_data_path'] = r"Users\ADMIN\Documents\DELFT\gastli_input_data" + "\\"

import gastli.Thermal_evolution as therm

#Data
M_g12 = 0.95
R_g12 = 0.93
T_eq_g12 = 317
age_g12 = 7

#Error bars
M_g12_eplus = 0.3
M_g12_eminus = 0.3
R_g12_eplus = 0.06
R_g12_eminus = 0.06
T_eq_g12_eplus = 8
T_eq_g12_eminus = 8
age_g12_plus = 2.8
age_g12_minus = 2.2

Rearth = 6378000
#I don't know why they are here
Rjup = 11.2
Mjup = 318.

# Input for interior
## mass in Mearth units
M_array = np.array([0.6, 0.8, 1, 1.2, 1.4])
## CMF
CMF = 0.999
## log(Fe/H)
log_FeHs = 2.4
Z_env_g12 = 0.95
CO_g12 = 0.55
## Tint, copy manually in run_one
T_int_array = np.array([20, 35, 70])
## Teq
T_eq_array = np.array([300, 334]) #not used for now
#Atmospheric parameters
k_IR = 0.1
g_IR_array = np.array([0.01, 0.015, 0.02, 0.025, 0.03, 0.035])
CIF_array = np.array([0.25, 0.3, 0.37, 0.45, 0.5, 0.57, 0.65])
P_surf_array = np.array([10, 50, 100])


# Loop for forward models
n_mrel = len(M_array)*len(T_int_array)*len(CIF_array)*len(g_IR_array)
counter = 0
for i_g_IR, g_IR in enumerate(g_IR_array):
    for i_cif, cif in enumerate(CIF_array):
        for i_mass, M_P in enumerate(M_array):
            for i_Psurf, Psurf in enumerate(P_surf_array):
                counter = counter+1
                # File with thermal evolution of each model
                file_name = "Output/thermal_sequence_g_IR_" + "{:5.3f}".format(g_IR) + "_cif_" + "{:4.2f}".format(cif) + "_mass_" + "{:4.2f}".format(M_P) + "_Psurf_" + str(Psurf) + ".dat"
                # Check that file does not exist to avoid overwrite
                answer = os.path.isfile(file_name)
                if not answer:
                   # Print message to monitor progress
                   print('---------------')
                   print('CIF = ', cif)
                   print('g_IR = ', g_IR)
                   print('Mass [Mearth] = ', M_P)
                   print('Sequence = ', counter, ' out of ', n_mrel)
                   print('---------------')
                   #Run model as external script to catch crashes
                   retry = True
                   failed_counter = 0
                   R_guess = 1
                   p_guess = 0.28
                   while retry:
                       try:
                           res = subprocess.run([sys.executable, "run_one.py", str(M_P),  str(g_IR), str(cif), str(Psurf), str(Z_env_g12), str(CO_g12), str(k_IR), str(p_guess), str(R_guess), file_name], timeout=600)
                           if not os.path.isfile(file_name):
                               raise Exception('No output')
                           else:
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

                   #log failure
                   if not os.path.isfile(file_name):
                       with open("Output/failed.txt", "a") as fl:
                            fl.write(file_name + "\n")



print("Finished generating models")
# Python modules
import pandas as pd
import h5py

# Arrays of grid
## mass in Mearth units


n_masses  = len(M_array)
n_g_IR = len(g_IR_array)
n_P_surf= len(P_surf_array)
n_cif = len(CIF_array)
n_T_int = len(T_int_array)


# Create file
f = h5py.File("my_forward_model_grid.hdf5", "w")
# Data sets
data_set_Rtot = f.create_dataset("Rtot", (n_g_IR, n_cif, n_P_surf, n_masses, n_T_int), dtype='f')
data_set_Rbulk = f.create_dataset("Rbulk", (n_g_IR, n_cif, n_P_surf, n_masses, n_T_int), dtype='f')
data_set_age = f.create_dataset("age", (n_g_IR, n_cif, n_P_surf, n_masses, n_T_int), dtype='f')
data_set_Tsurf = f.create_dataset("Tsurf", (n_g_IR, n_cif, n_P_surf, n_masses, n_T_int), dtype='f')
data_set_Mtot = f.create_dataset("Mtot", (n_g_IR, n_cif, n_P_surf, n_masses, n_T_int), dtype='f')
data_set_Zplanet = f.create_dataset("Zplanet", (n_g_IR, n_cif, n_P_surf, n_masses, n_T_int), dtype='f')
data_set_Zenv = f.create_dataset("Zenv", (n_g_IR, n_cif, n_P_surf, n_masses, n_T_int), dtype='f')
data_set_cr= f.create_dataset("CoreR", (n_g_IR, n_cif, n_P_surf, n_masses, n_T_int), dtype='f')
data_set_cg = f.create_dataset("CoreG", (n_g_IR, n_cif, n_P_surf, n_masses, n_T_int), dtype='f')
# Assign arrays for grid
f['CIF'] = CIF_array
f['Psurf'] = P_surf_array
f['gIR'] = g_IR_array
f['mass'] = M_array
f['Tint'] = T_int_array
# Prepare loop to read output files and fill in data sets
for i_g_IR, g_IR in enumerate(g_IR_array):
    for i_cif, cif in enumerate(CIF_array):
        for i_mass, M_P in enumerate(M_array):
            for i_Psurf, Psurf in enumerate(P_surf_array):
                file_name = "Output/thermal_sequence_g_IR_" + "{:5.3f}".format(g_IR) + "_cif_" + "{:4.2f}".format(cif) + "_mass_" + "{:4.2f}".format(M_P) + "_Psurf_" + str(Psurf) + ".dat"
                # Read file
                data = pd.read_csv(file_name, sep='\s+', header=0)
                rtot = data['Rtot_earth']
                rbulk = data['Rbulk_earth']
                age = data['Age_Gyrs']
                tsurf = data['Tsurf_K']
                mtot = data['Mtot_earth']
                zplanet = data['Zplanet']
                zenv = data['Zenv']
                rcore = data['core_radius_km']
                gcore = data['g_core']
                # Fill data set
                data_set_Rtot[i_g_IR, i_cif, i_Psurf, i_mass, :] = rtot
                data_set_Rbulk[i_g_IR, i_cif, i_Psurf, i_mass, :] = rbulk
                data_set_age[i_g_IR, i_cif, i_Psurf, i_mass, :] = age
                data_set_Tsurf[i_g_IR, i_cif, i_Psurf, i_mass, :] = tsurf
                data_set_Mtot[i_g_IR, i_cif, i_Psurf, i_mass, :] = mtot
                data_set_Zplanet[i_g_IR, i_cif, i_Psurf, i_mass, :] = zplanet
                data_set_Zenv[i_g_IR, i_cif, i_Psurf, i_mass, :] = zenv
                data_set_cr[i_g_IR, i_cif, i_Psurf, i_mass, :] = rcore
                data_set_cg[i_g_IR, i_cif, i_Psurf, i_mass, :] = gcore

# End of loop, now attach dimensions to grid data sets
f['Rtot'].dims[0].attach_scale(f['gIR'])
f['Rtot'].dims[1].attach_scale(f['CIF'])
f['Rtot'].dims[2].attach_scale(f['Psurf'])
f['Rtot'].dims[3].attach_scale(f['mass'])
f['Rtot'].dims[4].attach_scale(f['Tint'])
## Interior radius
f['Rbulk'].dims[0].attach_scale(f['gIR'])
f['Rbulk'].dims[1].attach_scale(f['CIF'])
f['Rbulk'].dims[2].attach_scale(f['Psurf'])
f['Rbulk'].dims[3].attach_scale(f['mass'])
f['Rbulk'].dims[4].attach_scale(f['Tint'])
## Age (Gyrs)
f['age'].dims[0].attach_scale(f['gIR'])
f['age'].dims[1].attach_scale(f['CIF'])
f['age'].dims[2].attach_scale(f['Psurf'])
f['age'].dims[3].attach_scale(f['mass'])
f['age'].dims[4].attach_scale(f['Tint'])
## Surface temperature (K)
f['Tsurf'].dims[0].attach_scale(f['gIR'])
f['Tsurf'].dims[1].attach_scale(f['CIF'])
f['Tsurf'].dims[2].attach_scale(f['Psurf'])
f['Tsurf'].dims[3].attach_scale(f['mass'])
f['Tsurf'].dims[4].attach_scale(f['Tint'])
## Total mass (Jupiter units)
f['Mtot'].dims[0].attach_scale(f['gIR'])
f['Mtot'].dims[1].attach_scale(f['CIF'])
f['Mtot'].dims[2].attach_scale(f['Psurf'])
f['Mtot'].dims[3].attach_scale(f['mass'])
f['Mtot'].dims[4].attach_scale(f['Tint'])
## Total metal mass fraction
f['Zplanet'].dims[0].attach_scale(f['gIR'])
f['Zplanet'].dims[1].attach_scale(f['CIF'])
f['Zplanet'].dims[2].attach_scale(f['Psurf'])
f['Zplanet'].dims[3].attach_scale(f['mass'])
f['Zplanet'].dims[4].attach_scale(f['Tint'])
## Envelope metal mass fraction
f['Zenv'].dims[0].attach_scale(f['gIR'])
f['Zenv'].dims[1].attach_scale(f['CIF'])
f['Zenv'].dims[2].attach_scale(f['Psurf'])
f['Zenv'].dims[3].attach_scale(f['mass'])
f['Zenv'].dims[4].attach_scale(f['Tint'])

f['CoreR'].dims[0].attach_scale(f['gIR'])
f['CoreR'].dims[1].attach_scale(f['CIF'])
f['CoreR'].dims[2].attach_scale(f['Psurf'])
f['CoreR'].dims[3].attach_scale(f['mass'])
f['CoreR'].dims[4].attach_scale(f['Tint'])

f['CoreG'].dims[0].attach_scale(f['gIR'])
f['CoreG'].dims[1].attach_scale(f['CIF'])
f['CoreG'].dims[2].attach_scale(f['Psurf'])
f['CoreG'].dims[3].attach_scale(f['mass'])
f['CoreG'].dims[4].attach_scale(f['Tint'])
# Close file
f.close()

# import modules
import h5py
from scipy.interpolate import RegularGridInterpolator
import matplotlib.pyplot as plt
import emcee
# Load data
file_name = "my_forward_model_grid.hdf5"
file = h5py.File(file_name, 'r')
## datasets
data_set_Rtot = file['Rtot'][()]
data_set_Rbulk = file['Rbulk'][()]
data_set_age = file['age'][()]
data_set_Tsurf = file['Tsurf'][()]
data_set_Mtot = file['Mtot'][()]
data_set_Zplanet = file['Zplanet'][()]
data_set_Zenv = file['Zenv'][()]
data_set_CoreR = file['CoreR'][()]
data_set_CoreG = file['CoreG'][()]
## arrays (points in grid)
CIFs = file['CIF'][()]
Psurfs= file['Psurf'][()]
gIRs = file['gIR'][()]
masses = file['mass'][()]
Tints = file['Tint'][()]

# Create functions for interpolation
rtot = RegularGridInterpolator((gIRs,CIFs,Psurfs,masses,Tints), data_set_Rtot, bounds_error=False, fill_value=None)
rbulk = RegularGridInterpolator((gIRs,CIFs,Psurfs,masses,Tints), data_set_Rbulk, bounds_error=False, fill_value=None)
age = RegularGridInterpolator((gIRs,CIFs,Psurfs,masses,Tints), data_set_age, bounds_error=False, fill_value=None)
tsurf = RegularGridInterpolator((gIRs,CIFs,Psurfs,masses,Tints), data_set_Tsurf, bounds_error=False, fill_value=None)
mtot = RegularGridInterpolator((gIRs,CIFs,Psurfs,masses,Tints), data_set_Mtot, bounds_error=False, fill_value=None)
zplanet = RegularGridInterpolator((gIRs,CIFs,Psurfs,masses,Tints), data_set_Zplanet, bounds_error=False, fill_value=None)
zenv = RegularGridInterpolator((gIRs,CIFs,Psurfs,masses,Tints), data_set_Zenv, bounds_error=False, fill_value=None)
rcore = RegularGridInterpolator((gIRs,CIFs,Psurfs,masses,Tints), data_set_CoreR, bounds_error=False, fill_value=None)
gcore = RegularGridInterpolator((gIRs,CIFs,Psurfs,masses,Tints), data_set_CoreG, bounds_error=False, fill_value=None)
# Forward model function
def forward_model(gIR,CIF,Psurf,mass,Tint):
    '''
    Forward model
    '''
    pts = np.zeros((1, 5))
    pts[:, 0] = gIR
    pts[:, 1] = CIF
    pts[:, 2] = Psurf
    pts[:, 3] = mass
    pts[:, 4] = Tint
    model_R = rcore(pts)/Rearth
    R_mod = model_R[0]
    model_Mtot = mtot(pts)
    Mtot_mod = model_Mtot[0]
    model_age = age(pts)
    age_mod = model_age[0]
    return R_mod, Mtot_mod, age_mod

# Log-likelihood
## Mass, radius and age: mean and uncertainties
mean_mass = M_g12
e_M_minus = M_g12_eminus
e_M_plus = M_g12_eplus

age_planet = age_g12
e_age_minus = age_g12_minus
e_age_plus = age_g12_plus

mean_rad = R_g12
e_rad_minus = R_g12_eminus
e_rad_plus = R_g12_eplus

x = np.asarray([])
y = np.asarray([mean_mass,mean_rad,age_planet])
yerr = np.asarray([e_M_plus,e_M_minus,e_rad_plus,e_rad_minus,e_age_plus,e_age_minus])
## Function for likelihood
def log_likelihood(theta, x, y, yerr):
    gIR,CIF,Psurf,mass_mod,Tint = theta
    R_mod, Mtot_mod, age_mod  = forward_model(gIR,CIF,Psurf,mass_mod,Tint)
    Mdata = y[0]
    Rdata = y[1]
    age_data = y[2]
    sigma_Mplus = yerr[0]
    sigma_Mminus = yerr[1]
    sigma_Rplus = yerr[2]
    sigma_Rminus = yerr[3]
    sigma_age_plus = yerr[4]
    sigma_age_minus = yerr[5]
    if Mtot_mod > Mdata:
       sigma_M = sigma_Mplus
    else:
       sigma_M = sigma_Mminus
    if R_mod > Rdata:
       sigma_R = sigma_Rplus
    else:
       sigma_R = sigma_Rminus
    if age_mod > age_data:
       sigma_age = sigma_age_plus
    else:
       sigma_age = sigma_age_minus
    # Likelihood
    L = -0.5 * ( ((Mtot_mod - Mdata) / sigma_M) ** 2 + \
              ((R_mod - Rdata) / sigma_R) ** 2+\
              ((age_mod - age_planet) / sigma_age)**2 )
    return L

# Priors
## Max and min limits
gIR_min = min(g_IR_array)
gIR_max = max(g_IR_array)
CIF_min = min(CIF_array)
CIF_max = max(CIF_array)
Psurf_min = min(P_surf_array)
Psurf_max = max(P_surf_array)
mass_min = min(M_array)
mass_max = max(M_array)
Tint_min = min(T_int_array)
Tint_max = max(T_int_array)
# Function of prior knowledge (bounds)
def log_prior(theta):
    gIR,CIF,Psurf,mass_mod,Tint= theta
    if min(g_IR_array) < gIR < max(g_IR_array) and min(P_surf_array) < Psurf < max(P_surf_array) and min(masses) < mass_mod < max(masses) and Tint_min < Tint < Tint_max and min(CIF_array) < CIF < max(CIF_array):
        return 0.0
    return -np.inf


#Probability function
def log_probability(theta, x, y, yerr):
     lp = log_prior(theta)
     if not np.isfinite(lp):
        return -np.inf
     return lp + log_likelihood(theta, x, y, yerr)


#Define walkers
nwlk = 48
pos = np.zeros((nwlk, 5))
pos[:,0] = np.random.uniform(gIR_min, gIR_max, nwlk)                   # g_IR: uniform
pos[:,1] = np.random.uniform(CIF_min, CIF_max, nwlk)             # CIF: uniform
pos[:,2] = np.random.uniform(Psurf_min, Psurf_max, nwlk)        # Pressure: uniform
pos[:,3] = np.random.normal(M_g12, max(e_M_plus,e_M_minus), nwlk)  # mass: normal
pos[:,4] = np.random.uniform(Tint_min, Tint_max, nwlk)                 # Tint: uniform
nwalkers, ndim = pos.shape
# Define steps
nsteps = int(100000)
backend = emcee.backends.HDFBackend("chain.h5"); backend.reset(nwalkers, ndim)
# emcee main functions
sampler = emcee.EnsembleSampler(
nwalkers, ndim, log_probability, args=(x, y, yerr), backend=backend)
sampler.run_mcmc(pos, nsteps, progress=True)

tau = sampler.get_autocorr_time(tol=0)

#convergence plot
fig, axes = plt.subplots(ndim, figsize=(10, 11), sharex=True)
samples = sampler.get_chain()
labels = ["g_IR", "Core iron fraction", "Pressure [bar]", "Mass [M_Earth]", "Tint [K]"]
for i in range(ndim):
    ax = axes[i]
    ax.plot(samples[:, :, i], "k", alpha=0.3)
    ax.set_xlim(0, len(samples))
    ax.set_ylabel(labels[i])
    ax.yaxis.set_label_coords(-0.1, 0.5)
axes[-1].set_xlabel("step number")
fig.savefig(f'Output/emcee_convergence_{nwlk}_{nsteps}.pdf',bbox_inches='tight',format='pdf', dpi=1000)
plt.close(fig)

# Obtain input parameter samples
ndiscard = int(2 * max(tau))
nthin = int(max(tau)/2)
flat_samples = sampler.get_chain(discard=ndiscard, thin=nthin, flat=True)
n = flat_samples.shape[0]
gIR_sample = flat_samples[:, 0]
CIF_sample = flat_samples[:, 1]
Psurf_sample = flat_samples[:, 2]
mass_sample = flat_samples[:, 3]
tint_sample = flat_samples[:, 4]
# Output parameter
## Initialise arrays
age_sample = np.zeros_like(CIF_sample)
tsurf_sample = np.zeros_like(CIF_sample)
rcore_sample = np.zeros_like(CIF_sample)
## Interpolate
pts = np.zeros((n, 5))
pts[:, 0] = gIR_sample
pts[:, 1] = CIF_sample
pts[:, 2] = Psurf_sample
pts[:, 3] = mass_sample
pts[:, 4] = tint_sample
age_sample = age(pts)
tsurf_sample = tsurf(pts)
rcore_sample = rcore(pts)
# Save all samples in output file
data = np.zeros((n,8))
data[:,0] = gIR_sample
data[:,1] = CIF_sample
data[:,2] = mass_sample
data[:,3] = age_sample
data[:,4] = tint_sample
data[:,5] = tsurf_sample
data[:,6] = rcore_sample
data[:,7] = Psurf_sample
np.savetxt(f'samples_{nwlk}_{nsteps}.dat', data,\
        header='g_IR CIF Mass[M_Earth] Age[Gyr] Tint[K] Tsurf[K] Rcore[m] Psurf[bar]', comments='',fmt='%1.4e')

# python modules
import pandas as pd
import numpy as np
import corner
# Read samples file
data = pd.read_csv(f'samples_{nwlk}_{nsteps}.dat', sep='\s+')
g_IR = data['g_IR']
CIF = data['CIF']
M = data['Mass[M_Earth]']
R = data['Rcore[m]']
age = data['Age[Gyr]']
Tint = data['Tint[K]']
Psurf = data['Psurf[bar]']
Tsurf = data['Tsurf[K]']
# Account for atmospheric mass (this is usually negligible)
'''
CMF = 0.999
Matm = M - Mbulk
Menv_int = Mbulk * (1-CMF)
EMF_recalc = (Menv_int + Matm)/M
x_core = 1. - EMF_recalc
Zplanet = x_core + EMF_recalc*Zenv
'''
# Corner input
flat_samples = np.zeros((len(CIF), 8))
flat_samples[:,0] = g_IR
flat_samples[:,1] = CIF
flat_samples[:,2] = M
flat_samples[:,3] = R/Rearth
flat_samples[:,4] = age
flat_samples[:,5] = Tint
flat_samples[:,6] = Tsurf
flat_samples[:,7] = Psurf
# Plot it.
figure = corner.corner(flat_samples, labels=[r"$\gamma_{IR}$", r"Core iron fraction", r"M [$M_\oplus$] ", r"R [$R_\oplus$] ", r"Age [Gyr]", r"$T_{int}$ [K] ", r"$T_{surf}$ [K] ", r"$P_{surf}$ [bar]"], quantiles=[0.16, 0.5, 0.84], truths=[np.nan, np.nan, M_g12, R_g12, age_g12, np.nan, np.nan, np.nan],show_titles=True, title_kwargs={"fontsize": 14},label_kwargs={"fontsize": 16})
figure.savefig(f'corner_plot_{nwlk}_{nsteps}.pdf',bbox_inches='tight',format='pdf', dpi=150)
