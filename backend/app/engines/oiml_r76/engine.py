from app.engines.oiml_r76.calculator import OIMLR76Calculator
from app.schemas import ValidationResultResponse, TestValidationDetail

class OIMLR76Engine:
    """
    Main Orchestrator Engine for OIML R-76 Validation
    """
    def __init__(self, verification_scale_interval_e: float, capacity_kg: float, accuracy_class: str = "III"):
        self.calculator = OIMLR76Calculator(
            verification_scale_interval_e=verification_scale_interval_e,
            capacity_kg=capacity_kg,
            accuracy_class=accuracy_class
        )
        self.e = verification_scale_interval_e
        self.capacity = capacity_kg
        self.accuracy_class = accuracy_class

    def validate_inspection_data(self, inspection_id: int, test_results: list) -> ValidationResultResponse:
        """
        Validate all test measurements recorded for an inspection.
        """
        validation_details = []
        overall_pass = True

        for tr in test_results:
            test_name = tr.test_name
            ref_load = tr.reference_load
            obs_val = tr.observed_value
            
            # Accuracy evaluation
            if "ACCURACY" in test_name.upper() or "LOAD" in test_name.upper():
                eval_res = self.calculator.evaluate_single_accuracy_test(ref_load, obs_val)
                validation_details.append(TestValidationDetail(**eval_res))
                if eval_res["result"] != "PASS":
                    overall_pass = False

            # Repeatability evaluation
            elif "REPEATABILITY" in test_name.upper():
                obs_list = [obs_val]
                if tr.details and isinstance(tr.details, dict) and "observations" in tr.details:
                    obs_list = tr.details["observations"]
                eval_res = self.calculator.evaluate_repeatability(ref_load, obs_list)
                validation_details.append(TestValidationDetail(**eval_res))
                if eval_res["result"] != "PASS":
                    overall_pass = False

            # Eccentricity evaluation
            elif "ECCENTRICITY" in test_name.upper() or "CORNER" in test_name.upper():
                corner_obs = [{"corner": tr.test_name, "observed_value": obs_val}]
                if tr.details and isinstance(tr.details, dict) and "corner_observations" in tr.details:
                    corner_obs = tr.details["corner_observations"]
                eval_list = self.calculator.evaluate_eccentricity(ref_load, corner_obs)
                for eval_res in eval_list:
                    validation_details.append(TestValidationDetail(**eval_res))
                    if eval_res["result"] != "PASS":
                        overall_pass = False

            # Generic test fallback
            else:
                eval_res = self.calculator.evaluate_single_accuracy_test(ref_load, obs_val)
                validation_details.append(TestValidationDetail(**eval_res))
                if eval_res["result"] != "PASS":
                    overall_pass = False

        # If no tests were recorded, fallback pass check
        if not validation_details:
            overall_pass = False

        return ValidationResultResponse(
            inspection_id=inspection_id,
            standard="OIML R 76-1:2006",
            instrument_class=self.accuracy_class,
            verification_scale_interval_e=self.e,
            capacity_kg=self.capacity,
            overall_result="PASS" if overall_pass else "FAIL",
            tests=validation_details,
            report_ready=True
        )
