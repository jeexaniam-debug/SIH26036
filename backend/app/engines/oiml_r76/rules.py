"""
OIML R 76-1:2006 Standard Rules for Non-Automatic Weighing Instruments (NAWI)
Specifically Class III (Medium Accuracy) Weighing Instruments
"""

class OIMLR76Rules:
    @staticmethod
    def calculate_mpe(load_in_e: float, is_initial_verification: bool = True) -> float:
        """
        Calculate Maximum Permissible Error (MPE) in units of 'e' according to Table 6 of OIML R 76-1:2006.
        Class III Instruments:
        - 0 <= m <= 500 e: MPE = +/- 0.5 e (Initial), +/- 1.0 e (In-service)
        - 500 e < m <= 2000 e: MPE = +/- 1.0 e (Initial), +/- 2.0 e (In-service)
        - 2000 e < m <= 10000 e: MPE = +/- 1.5 e (Initial), +/- 3.0 e (In-service)
        """
        m = abs(load_in_e)
        if m <= 500:
            mpe_in_e = 0.5 if is_initial_verification else 1.0
        elif m <= 2000:
            mpe_in_e = 1.0 if is_initial_verification else 2.0
        elif m <= 10000:
            mpe_in_e = 1.5 if is_initial_verification else 3.0
        else:
            mpe_in_e = 1.5 if is_initial_verification else 3.0
            
        return mpe_in_e

    @staticmethod
    def get_max_zero_setting_error(e_in_kg: float) -> float:
        """Zero setting error shall not exceed +/- 0.25 e."""
        return 0.25 * e_in_kg
