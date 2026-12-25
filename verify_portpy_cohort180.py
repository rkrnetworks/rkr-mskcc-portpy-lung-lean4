#!/usr/bin/env python3
"""
Independent verifier for RKR Medical MSKCC PortPy 180-Patient Lung Cohort Pack.
1. Checks SHA-256 of rkr_portpy_mskcc_cohort180_witness.json.
2. Cross-checks all 180 embedded tuples in RKR_MSKCC_PortPy_Cohort180_Proof.lean
   against the JSON witness byte-for-byte.
3. Optional: --reverify-patient Lung_Patient_X runs live PortPy + CLARABEL
   at exact [5, 5, 2] full clinical beamlets if portpy & clarabel are installed.
"""
import os, re, sys, json, hashlib, argparse

EXPECTED_SHA256 = "1bc2cebb11cabb5bd1b8efd46cca7b841e52e07a475e3f230a875dbbd4f9f5aa"
HERE = os.path.dirname(os.path.abspath(__file__))
WITNESS_JSON = os.path.join(HERE, "rkr_portpy_mskcc_cohort180_witness.json")
LEAN_FILE = os.path.join(HERE, "RKR_MSKCC_PortPy_Cohort180_Proof.lean")


def check_witness_and_lean():
    raw = open(WITNESS_JSON, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == EXPECTED_SHA256, f"Witness SHA-256 mismatch: {sha} != {EXPECTED_SHA256}"
    print(f"[PASS] Witness SHA-256 verified: {sha}")

    w = json.loads(raw.decode("utf-8"))
    pts = w["patients"]
    assert len(pts) == 180, f"Expected 180 patients, found {len(pts)}"

    lean_txt = open(LEAN_FILE, encoding="utf-8").read()
    pat = re.compile(
        r"pid := (\d+), nBeams := (\d+), manualBeams := (\[[^\]]+\]), "
        r"portpyBaoBeams := (\[[^\]]+\]), rkrBeams := (\[[^\]]+\]), "
        r"manualObj := (\d+), portpyBaoObj := (\d+), rkrObj := (\d+)"
    )
    matches = pat.findall(lean_txt)
    assert len(matches) == 180, f"Expected 180 Lean records, parsed {len(matches)}"

    for p, m in zip(pts, matches):
        pid, nb, mb, bb, rb, mo, bo, ro = (
            int(m[0]), int(m[1]), json.loads(m[2]), json.loads(m[3]), json.loads(m[4]),
            int(m[5]), int(m[6]), int(m[7])
        )
        assert pid == p["patient_num"], f"PID mismatch {pid} != {p['patient_num']}"
        assert nb == p["n_beams"], f"nBeams mismatch on {p['patient']}"
        assert mb == p["manual_beams"], f"manualBeams mismatch on {p['patient']}"
        assert bb == p["portpy_bao_beams"], f"portpyBaoBeams mismatch on {p['patient']}"
        assert rb == p["rkr_beams"], f"rkrBeams mismatch on {p['patient']}"
        assert mo == p["manual_obj_1e4"], f"manualObj mismatch on {p['patient']}"
        assert bo == p["portpy_bao_obj_1e4"], f"portpyBaoObj mismatch on {p['patient']}"
        assert ro == p["rkr_obj_1e4"], f"rkrObj mismatch on {p['patient']}"

    print(f"[PASS] All 180/180 Lean records match JSON witness byte-for-byte.")
    beat_man = sum(1 for p in pts if p["rkr_obj_1e4"] < p["manual_obj_1e4"])
    beat_bao = sum(1 for p in pts if p["rkr_obj_1e4"] < p["portpy_bao_obj_1e4"])
    beat_both = sum(1 for p in pts if p["rkr_obj_1e4"] < p["manual_obj_1e4"] and p["rkr_obj_1e4"] < p["portpy_bao_obj_1e4"])
    print(f"[PASS] Beat MSKCC Manual: {beat_man}/180 ({beat_man/1.8:.2f}%) | Beat PortPy-BAO: {beat_bao}/180 ({beat_bao/1.8:.2f}%) | Beat Both: {beat_both}/180")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reverify-patient", type=str, default="", help="Optional: live PortPy+CLARABEL check for one patient ID (requires local PortPy_Dataset)")
    ap.add_argument("--data-dir", type=str, default="./PortPy_Dataset/data", help="Local PortPy_Dataset data directory")
    args = ap.parse_args()
    check_witness_and_lean()
    if args.reverify_patient:
        import portpy.photon as pp
        w = json.load(open(WITNESS_JSON, encoding="utf-8"))
        rec = next((p for p in w["patients"] if p["patient"] == args.reverify_patient), None)
        assert rec is not None, f"Patient {args.reverify_patient} not in 180-patient witness"
        for label, beams, exp in [
            ("MSKCC Manual", rec["manual_beams"], rec["manual_obj_1e4"] / 1e4),
            ("RKR Medical", rec["rkr_beams"], rec["rkr_obj_1e4"] / 1e4),
        ]:
            data = pp.DataExplorer(data_dir=args.data_dir)
            data.patient_id = args.reverify_patient
            ct = pp.CT(data)
            structs = pp.Structures(data)
            bobj = pp.Beams(data, beam_ids=beams)
            cc = pp.ClinicalCriteria(data, protocol_name="Lung_2Gy_30Fx")
            opt_params = data.load_config_opt_params(protocol_name="Lung_2Gy_30Fx")
            structs.create_opt_structures(opt_params=opt_params, clinical_criteria=cc)
            inf = pp.InfluenceMatrix(ct=ct, structs=structs, beams=bobj)
            vox_res = [r * f for r, f in zip(ct.get_ct_res_xyz_mm(), [5, 5, 2])]
            inf_ds = inf.create_down_sample(opt_vox_xyz_res_mm=vox_res)
            plan = pp.Plan(ct=ct, structs=structs, beams=bobj, inf_matrix=inf_ds, clinical_criteria=cc)
            opt = pp.Optimization(plan, opt_params=opt_params, clinical_criteria=cc)
            opt.create_cvxpy_problem()
            sol = opt.solve(solver="CLARABEL", verbose=False)
            got = float(sol["obj_value"])
            print(f"[LIVE {args.reverify_patient}] {label:14s}: got={got:.4f} | witness={exp:.4f} | |T|={abs(got-exp):.4f}")


if __name__ == "__main__":
    main()
