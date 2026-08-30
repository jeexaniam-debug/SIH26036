from app.engines.oiml_r76.rules import OIMLR76Rules

class OIMLR76Calculator:
    def __init__(self, verification_scale_interval_e: float, capacity_kg: float, accuracy_class: str = "III"):
        self.e = verification_scale_interval_e  # e in kg
        self.capacity = capacity_kg  # in kg
        self.accuracy_class = accuracy_class

    def evaluate_single_accuracy_test(self, reference_load: float, observed_value: float, is_initial: bool = True) -> dict:
        """
        Evaluate an individual load test against MPE.
        """
        error = round(observed_value - reference_load, 6)
        load_in_e = reference_load / self.e if self.e > 0 else 0
        mpe_e = OIMLR76Rules.calculate_mpe(load_in_e, is_initial_verification=is_initial)
        mpe_allowed_kg = round(mpe_e * self.e, 6)
        
        is_pass = abs(error) <= (mpe_allowed_kg + 1e-9)
        result_str = "PASS" if is_pass else "FAIL"
        
        remarks = f"Observed error {error:+.4f} kg is within allowed MPE (+/-{mpe_allowed_kg:.4f} kg)" if is_pass \
            else f"Observed error {error:+.4f} kg exceeds allowed MPE (+/-{mpe_allowed_kg:.4f} kg)"

        return {
            "name": f"Accuracy Test ({reference_load} kg)",
            "reference_load": reference_load,
            "observed_value": observed_value,
            "error": error,
            "mpe_allowed": mpe_allowed_kg,
            "result": result_str,
            "remarks": remarks
        }

    def evaluate_repeatability(self, reference_load: float, observations: list[float], is_initial: bool = True) -> dict:
        """
        Repeatability test (OIML R 76 Clause 3.6.1):
        The difference between maximum and minimum observed values for the same load shall not exceed |MPE|.
        """
        if not observations:
            return {"result": "PASS", "remarks": "No observations provided"}
            
        max_val = max(observations)
        min_val = min(observations)
        diff = round(max_val - min_val, 6)
        
        load_in_e = reference_load / self.e
        mpe_e = OIMLR76Rules.calculate_mpe(load_in_e, is_initial)
        mpe_allowed_kg = round(mpe_e * self.e, 6)
        
        is_pass = diff <= (mpe_allowed_kg + 1e-9)
        result_str = "PASS" if is_pass else "FAIL"
        
        remarks = f"Repeatability range {diff:.4f} kg <= allowed MPE limit {mpe_allowed_kg:.4f} kg" if is_pass \
            else f"Repeatability range {diff:.4f} kg exceeds allowed MPE limit {mpe_allowed_kg:.4f} kg"

        return {
            "name": f"Repeatability Test ({reference_load} kg)",
            "reference_load": reference_load,
            "observed_value": sum(observations)/len(observations),
            "error": diff,
            "mpe_allowed": mpe_allowed_kg,
            "result": result_str,
            "remarks": remarks
        }

    def evaluate_eccentricity(self, reference_load: float, corner_observations: list[dict], is_initial: bool = True) -> list[dict]:
        """
        Eccentricity / Corner Load Test (OIML R 76 Clause 3.6.2):
        Load = 1/3 Capacity applied at off-center locations. Error at each corner <= MPE.
        """
        results = []
        load_in_e = reference_load / self.e
        mpe_e = OIMLR76Rules.calculate_mpe(load_in_e, is_initial)
        mpe_allowed_kg = round(mpe_e * self.e, 6)

        for obs in corner_observations:
            corner_name = obs.get("corner", "Corner")
            obs_val = obs.get("observed_value", reference_load)
            err = round(obs_val - reference_load, 6)
            is_pass = abs(err) <= (mpe_allowed_kg + 1e-9)
            
            results.append({
                "name": f"Eccentricity Test ({corner_name})",
                "reference_load": reference_load,
                "observed_value": obs_val,
                "error": err,
                "mpe_allowed": mpe_allowed_kg,
                "result": "PASS" if is_pass else "FAIL",
                "remarks": f"Corner error {err:+.4f} kg within MPE +/-{mpe_allowed_kg:.4f} kg" if is_pass else f"Corner error {err:+.4f} kg exceeds MPE +/-{mpe_allowed_kg:.4f} kg"
            })
            
        return results
