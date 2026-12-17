# python modules
import pandas as pd
import numpy as np
import corner
# Read samples file
nwlk = 48
nsteps = 100000
Rearth = 6378000
M_g12 = 0.95
R_g12 = 0.93
T_eq_g12 = 317
age_g12 = 7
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
