"""Illustrative independent two-proportion normal approximation, no field data."""
from math import ceil, sqrt
from statistics import NormalDist

control, treatment = .70, .75
n = 100
delta = treatment - control
p = (control + treatment) / 2
z = NormalDist().inv_cdf
variance = control * (1-control) + treatment * (1-treatment)
margin = z(.975) * sqrt(variance/n)
per_arm = ceil(((z(.975)*sqrt(2*p*(1-p)) + z(.80)*sqrt(variance))/delta)**2)
print(f"95% interval: {100*(delta-margin):.1f} to {100*(delta+margin):.1f} pp")
print("Planned riders per arm:", per_arm)
