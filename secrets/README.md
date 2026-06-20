# CyberKavach AI secrets

Generate the RS256 signing keys before starting the backend:

```powershell
.\scripts\generate-jwt-keys.ps1
```

Keep `jwt_private.pem`, `jwt_public.pem`, and the PII encryption key outside source control.
