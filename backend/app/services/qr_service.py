import os
import qrcode
from io import BytesIO
import base64
from app.core.config import settings

class QRService:
    @staticmethod
    def generate_qr_code(token: str, public_url: str = None) -> tuple[str, str]:
        """
        Generates QR code PNG image file and base64 string for a verification token.
        """
        verification_link = public_url or f"http://localhost:5173/verify/{token}"
        
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=10,
            border=4,
        )
        qr.add_data(verification_link)
        qr.make(fit=True)

        img = qr.make_image(fill_color="#0f172a", back_color="#ffffff")
        
        filename = f"qr_{token}.png"
        filepath = os.path.join(settings.STORAGE_DIR, "qr_codes", filename)
        img.save(filepath)

        # Base64 string for direct preview
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        img_str = base64.b64encode(buffer.getvalue()).decode()
        data_url = f"data:image/png;base64,{img_str}"

        return filepath, data_url
