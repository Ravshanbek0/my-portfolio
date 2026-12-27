from django.contrib.admin import apps as admin_apps


class PortfolioAdminConfig(admin_apps.AdminConfig):
    """Standart admin saytni OTP (2FA) talab qiladigan sayt bilan almashtiradi."""

    default_site = "apps.common.admin_site.PortfolioAdminSite"
