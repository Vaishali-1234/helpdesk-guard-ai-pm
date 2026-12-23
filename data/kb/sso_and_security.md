# Single Sign-On (SSO) & SAML 2.0 Setup

## Supported Identity Providers
SAML 2.0 SSO is available on the **CloudNote Team** and **Enterprise** plans. Supported providers include Okta, Azure AD (Entra ID), Google Workspace, and OneLogin.

## Configuration Steps
1. Open **Admin Console > Security > Authentication**.
2. Copy the **ACS URL** and **Entity ID** from CloudNote into your identity provider.
3. Upload your IdP **X.509 certificate** or metadata XML file into CloudNote.
4. Click **Test SAML Connection** before enabling **Enforce SSO for all members**.

## Emergency Owner Bypass
Workspace Owners retain a backup magic-link login URL in case an IdP certificate expires unexpectedly.
