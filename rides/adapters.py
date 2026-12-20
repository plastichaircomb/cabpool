from allauth.core.exceptions import ImmediateHttpResponse
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.contrib import messages
from django.shortcuts import redirect

BITS_DOMAIN="@pilani.bits-pilani.ac.in"


class BitsOnlyAdapter(DefaultSocialAccountAdapter):
    def pre_social_login(self,request,sociallogin):
        email=(sociallogin.user.email or "").lower()
        if email.endswith(BITS_DOMAIN)==False:
            messages.error(request, "Only @pilani.bits-pilani.ac.in accounts can sign in.")
            raise ImmediateHttpResponse(redirect("account_login"))