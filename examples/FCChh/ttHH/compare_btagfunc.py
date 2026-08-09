import os
import numpy as np
import ROOT
import pandas as pd
 
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ======================= set these yourself =======================
INPUT = "examples/FCChh/ttHH/outputs/FCChh/ttHH/metadata/mg_ph8_*.root"
PNG_ETA = "tthh_v3.png"
PNG_E   = "tthh_v3.png"
PNG_PT  = "tthh_v3.png"
PNG_PHI = "tthh_v3.png"

# ==================================================================
APPLY_SELECTION = True 
IS_TTHH = True
#btag:sample are 0.2, 
#none: sample are 0.2 and I add cut for fastjet
#v2:sample fraction are 0.1, /mu=33
#v3 : fraction :1, /mu =14, weighted
 
os.makedirs("kin_plot/eta",    exist_ok=True)
os.makedirs("kin_plot/energy", exist_ok=True)
os.makedirs("kin_plot/pt",     exist_ok=True)
os.makedirs("kin_plot/phi",    exist_ok=True)


df = ROOT.RDataFrame("events", INPUT)

cols = ["n_bjets_loose", "n_bjets_85", "n_bjets_77", "n_bjets_70", "n_bjets_60",

        # --- selection variables ---
        "nLeptons", "n_el", "n_mu", "el1_pt", "mu1_pt", "HT", "n_jets", "MET",  

        #weight 
        "crossSection", "kfactor", "matchingEfficiency", "sumOfWeights",

        #kinematics
        "b1_pt",  "b2_pt",  "b3_pt",  "b4_pt",
        "tb1_pt", "tb2_pt", "tb3_pt", "tb4_pt",
        "b1_eta",  "b2_eta",  "b3_eta",  "b4_eta",
        "tb1_eta", "tb2_eta", "tb3_eta", "tb4_eta",
        "b1_phi",  "b2_phi",  "b3_phi",  "b4_phi",
        "tb1_phi", "tb2_phi", "tb3_phi", "tb4_phi",
        "b1_e",  "b2_e",  "b3_e",  "b4_e",
        "tb1_e", "tb2_e", "tb3_e", "tb4_e"]

if not IS_TTHH:
    cols.append("weight")

pdf = pd.DataFrame(df.AsNumpy(columns=cols))

if not IS_TTHH:                                        
    pdf["weight"] = pdf["weight"].apply(lambda v: float(np.ravel(v)[0]))

LUMI_PB  = 30000   # 30 ab^-1; must match Lumi: in the TRExFitter Job block
FRACTION = 1      

norm = (pdf["crossSection"] * pdf["kfactor"] * pdf["matchingEfficiency"]
        / pdf["sumOfWeights"] * LUMI_PB / FRACTION)

pdf["w"] = norm * (27.0 if IS_TTHH else pdf["weight"])


# ===================== selection =====================
# Lep_pt in the ntuple is mu1_pt+el1_pt, and one of those is an out-of-bounds
# read when the event has no lepton of that flavour. Rebuild it safely here.
lep_pt = np.where(pdf["n_el"] == 1, pdf["el1_pt"], pdf["mu1_pt"])
pdf["Lep_pt_fix"] = lep_pt
 

base_sel = ((pdf["nLeptons"] == 1)
            & (pdf["Lep_pt_fix"] >= 27)
            & ((pdf["HT"] + pdf["Lep_pt_fix"]) >= 700)
            & (pdf["n_jets"] >= 8)
            & (pdf["MET"] > 30))
 
sel_delphes = base_sel & (pdf["n_bjets_loose"] >= 3)
sel_fastjet = base_sel & (pdf["n_bjets_85"] >= 3)

if not APPLY_SELECTION:
    sel_delphes = pd.Series(True, index=pdf.index)
    sel_fastjet = pd.Series(True, index=pdf.index)

##########################################################################

# for eta, comparison plots: counts + all four leading-jet ranks
fig, axes = plt.subplots(2, 3, figsize=(15, 8))
axes = axes.flatten()

# panel 0: b-jet multiplicity comparison
axes[0].hist(pdf.loc[sel_delphes, "n_bjets_loose"], bins=range(0, 12), alpha=0.6, weights=pdf.loc[sel_delphes, "w"], label="Delphes tag (n_bjets_loose)")
axes[0].hist(pdf.loc[sel_fastjet, "n_bjets_85"], bins=range(0, 12), alpha=0.6, weights=pdf.loc[sel_fastjet, "w"], label="Truth tag 85% (n_bjets_85)")
axes[0].set_xlabel("Number of tagged b-jets")
axes[0].set_ylabel("Events")
axes[0].set_title("b-jet multiplicity")

# panels 1-4: pt comparison for each of the first four tagged jets
for i in range(1, 5):
    b_col, tb_col = f"b{i}_eta", f"tb{i}_eta"
    m_b  = sel_delphes & (pdf[b_col]  > -900)
    m_tb = sel_fastjet & (pdf[tb_col] > -900)
    ax = axes[i]
    ax.hist(pdf.loc[m_b, b_col], bins=40, range=(-5, 5), alpha=0.6, weights=pdf.loc[m_b, "w"], label=f"{b_col} (Delphes)")
    ax.hist(pdf.loc[m_tb, tb_col], bins=40, range=(-5, 5), alpha=0.6, weights=pdf.loc[m_tb, "w"],label=f"{tb_col} (FastJet)")
    ax.set_xlabel(f" Pseudorapidity of the {i}th b-jet")
    ax.set_ylabel("Events")
    ax.legend(fontsize=8)

axes[5].axis("off")  # unused 6th panel

plt.tight_layout()
outpath = os.path.join("kin_plot/eta", PNG_ETA)
plt.savefig(outpath, dpi=150)   #saving path
plt.close(fig)
print(f"\nSaved plot: {outpath}")
 
 
print(pdf["b1_eta"].min(), pdf["b1_eta"].max(), pdf["b1_eta"].mean())
print(pdf["tb1_eta"].min(), pdf["tb1_eta"].max(), pdf["tb1_eta"].mean())
 

##########################################################################


# energy
fig, axes = plt.subplots(2, 3, figsize=(15, 8))
axes = axes.flatten()

# panel 0: b-jet multiplicity comparison
axes[0].hist(pdf.loc[sel_delphes, "n_bjets_loose"], bins=range(0, 12), alpha=0.6, weights=pdf.loc[sel_delphes, "w"], label="Delphes tag (n_bjets_loose)")
axes[0].hist(pdf.loc[sel_fastjet, "n_bjets_85"], bins=range(0, 12), alpha=0.6, weights=pdf.loc[sel_fastjet, "w"], label="Truth tag 85% (n_bjets_85)")
axes[0].set_xlabel("Number of tagged b-jets")
axes[0].set_ylabel("Events")
axes[0].set_title("b-jet multiplicity")

# panels 1-4: pt comparison for each of the first four tagged jets
for i in range(1, 5):
    b_col, tb_col = f"b{i}_e", f"tb{i}_e"
    m_b  = sel_delphes & (pdf[b_col]  > -900)
    m_tb = sel_fastjet & (pdf[tb_col] > -900)
    ax = axes[i]
    ax.hist(pdf.loc[m_b, b_col], bins=40, range=(0, 1000), alpha=0.6, weights=pdf.loc[m_b, "w"], label=f"{b_col} (Delphes)")
    ax.hist(pdf.loc[m_tb, tb_col], bins=40, range=(0, 1000), alpha=0.6, weights=pdf.loc[m_tb, "w"], label=f"{tb_col} (FastJet)")
    ax.set_xlabel(f"energy of the {i}th b-jet")
    ax.set_ylabel("Events")
    ax.legend(fontsize=8)

axes[5].axis("off")  # unused 6th panel

plt.tight_layout()
outpath = os.path.join("kin_plot/energy", PNG_E)
plt.savefig(outpath, dpi=150)   #saving path
plt.close(fig)
print(f"\nSaved plot: {outpath}")



print(pdf["b1_e"].min(), pdf["b1_e"].max(), pdf["b1_e"].mean())
print(pdf["tb1_e"].min(), pdf["tb1_e"].max(), pdf["tb1_e"].mean())


##########################################################################

# pt
fig, axes = plt.subplots(2, 3, figsize=(15, 8))
axes = axes.flatten()

# panel 0: b-jet multiplicity comparison
axes[0].hist(pdf.loc[sel_delphes, "n_bjets_loose"], bins=range(0, 12), alpha=0.6, weights=pdf.loc[sel_delphes, "w"], label="Delphes tag (n_bjets_loose)")
axes[0].hist(pdf.loc[sel_fastjet, "n_bjets_85"], bins=range(0, 12), alpha=0.6, weights=pdf.loc[sel_fastjet, "w"], label="Truth tag 85% (n_bjets_85)")
axes[0].set_xlabel("Number of tagged b-jets")
axes[0].set_ylabel("Events")
axes[0].set_title("b-jet multiplicity")

# panels 1-4: pt comparison for each of the first four tagged jets
for i in range(1, 5):
    b_col, tb_col = f"b{i}_pt", f"tb{i}_pt"
    m_b  = sel_delphes & (pdf[b_col]  > -900)
    m_tb = sel_fastjet & (pdf[tb_col] > -900)
    ax = axes[i]
    ax.hist(pdf.loc[m_b, b_col], bins=40, range=(0, 400), alpha=0.6, weights=pdf.loc[m_b, "w"], label=f"{b_col} (Delphes)")
    ax.hist(pdf.loc[m_tb, tb_col], bins=40, range=(0, 400), alpha=0.6, weights=pdf.loc[m_tb, "w"], label=f"{tb_col} (FastJet)")
    ax.set_xlabel(f" pT of the {i}th b-jet")
    ax.set_ylabel("Events")
    ax.legend(fontsize=8)

axes[5].axis("off")  # unused 6th panel

plt.tight_layout()
outpath = os.path.join("kin_plot/pt", PNG_PT)
plt.savefig(outpath, dpi=150)   #saving path
plt.close(fig)
print(f"\nSaved plot: {outpath}")
 
 
print(pdf["b1_pt"].min(), pdf["b1_pt"].max(), pdf["b1_pt"].mean())
print(pdf["tb1_pt"].min(), pdf["tb1_pt"].max(), pdf["tb1_pt"].mean())




##########################################################################



# phi
fig, axes = plt.subplots(2, 3, figsize=(15, 8))
axes = axes.flatten()

# panel 0: b-jet multiplicity comparison
axes[0].hist(pdf.loc[sel_delphes, "n_bjets_loose"], bins=range(0, 12), alpha=0.6, weights=pdf.loc[sel_delphes, "w"], label="Delphes tag (n_bjets_loose)")
axes[0].hist(pdf.loc[sel_fastjet, "n_bjets_85"], bins=range(0, 12), alpha=0.6, weights=pdf.loc[sel_fastjet, "w"], label="Truth tag 85% (n_bjets_85)")
axes[0].set_xlabel("Number of tagged b-jets")
axes[0].set_ylabel("Events")
axes[0].set_title("b-jet multiplicity")

# panels 1-4: pt comparison for each of the first four tagged jets
for i in range(1, 5):
    b_col, tb_col = f"b{i}_phi", f"tb{i}_phi"
    m_b  = sel_delphes & (pdf[b_col]  > -900)
    m_tb = sel_fastjet & (pdf[tb_col] > -900)
    ax = axes[i]
    ax.hist(pdf.loc[m_b, b_col], bins=40, range=(-5, 5), alpha=0.6, weights=pdf.loc[m_b, "w"], label=f"{b_col} (Delphes)")
    ax.hist(pdf.loc[m_tb, tb_col] - np.pi, bins=40, range=(-5, 5), alpha=0.6, weights=pdf.loc[m_tb, "w"], label=f"{tb_col} (FastJet)")
    ax.set_xlabel(f" Azimuthal angle of the {i}th b-jet")
    ax.set_ylabel("Events")
    ax.legend(fontsize=8)

axes[5].axis("off")  # unused 6th panel

plt.tight_layout()
outpath = os.path.join("kin_plot/phi", PNG_PHI)
plt.savefig(outpath, dpi=150)   #saving path
plt.close(fig)
print(f"\nSaved plot: {outpath}")



print(pdf["b1_phi"].min(), pdf["b1_phi"].max(), pdf["b1_phi"].mean())
print(pdf["tb1_phi"].min(), pdf["tb1_phi"].max(), pdf["tb1_phi"].mean())

#python3 examples/FCChh/ttHH/compare_btagfunc.py 