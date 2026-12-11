# OIDC values for the Keycloak cookie session

Do not put real client secrets or issued credentials in this repo. Record them only in local `.env`.

Sign-in is a confidential Keycloak client. The API exchanges the authorization code and keeps the tokens. The browser only receives an httpOnly session cookie.

## Backend env names

- `OIDC_ISSUER` — `https://<keycloak-host>/realms/<realm>`
- `OIDC_CLIENT_ID`
- `OIDC_CLIENT_SECRET`
- `OIDC_REDIRECT_URI` — `http://localhost:<frontend port>/api/auth/callback`
- `OIDC_POST_LOGOUT_REDIRECT_URI` — `http://localhost:<frontend port>/login`
- `OIDC_AUDIENCE` — `account` for the current Keycloak client
- `OIDC_EMAIL_CLAIM` — `email`
- `OIDC_SESSION_SECRET` — random string used to sign the short-lived login cookie
- `OIDC_SCOPE` — optional, defaults to `openid profile email`

The SharePoint Azure app is a different registration. Do not reuse it for this login.
