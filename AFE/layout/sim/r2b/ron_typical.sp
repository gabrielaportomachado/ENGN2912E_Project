* Ron of the DAC drivers
.include /foss/designs/ENGN2912E_Project/AFE/amp/spice/models_typical.spice
.temp 27
Vdd vdd 0 3.3
* NMOS: gate 3.3, source 0, drain at 10 mV ; PMOS: gate 0, source vdd, drain vdd-10mV ; also mid-plate (drain near rail +-50 mV)
Vdn dn 0 0.01
Xn dn vdd 0 0 nfet_03v3 L=0.28u W=1u nf=1 ad=0.18p as=0.18p pd=2.36u ps=2.36u
Vdp dp 0 3.29
Xp dp 0 vdd vdd pfet_03v3 L=0.28u W=1u nf=1 ad=0.18p as=0.18p pd=2.36u ps=2.36u
.control
op
let rn = 0.01/abs(i(Vdn))
let rp = 0.01/abs(i(Vdp))
print rn rp rp/rn
.endc
.end
