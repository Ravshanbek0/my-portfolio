from django_otp.admin import OTPAdminSite


class PortfolioAdminSite(OTPAdminSite):
    """Admin: parol + TOTP kod. Qurilma (TOTP) yo'q foydalanuvchi umuman kira olmaydi."""

    name = "admin"
    site_header = "Portfolio admin"
    site_title = "Portfolio admin"
    index_title = "Content"
