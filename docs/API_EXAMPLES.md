# API Examples

## Register
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"user@example.com","password":"SecurePass123"}'
```

## Add Target
```bash
curl -X POST http://localhost:8000/api/v1/targets \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H 'Content-Type: application/json' \
  -d '{"domain":"example.com"}'
```

## Verify Target
```bash
curl -X POST http://localhost:8000/api/v1/targets/1/verify \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

## Start Scan
```bash
curl -X POST http://localhost:8000/api/v1/scans \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H 'Content-Type: application/json' \
  -d '{"target_id":1}'
```
