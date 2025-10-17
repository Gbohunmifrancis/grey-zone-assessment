# Testing Guide - Production Features

This guide shows you how to test all the production-grade features implemented in the API.

## Prerequisites
```powershell
# Start the server
python manage.py runserver

# Open another PowerShell terminal for watching logs
Get-Content .\logs\api.log -Wait
```

## Test 1: Password Validation & Encryption

### Test Case 1.1: Weak Password
```powershell
$body = @{
    username = "testuser1"
    password = "123"
    password_confirm = "123"
    email = "test1@example.com"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/register/" -Method POST -ContentType "application/json" -Body $body
```

**Expected Result**: Error messages about password being too short, too common, and entirely numeric

### Test Case 1.2: Password Mismatch
```powershell
$body = @{
    username = "testuser2"
    password = "StrongPass123!"
    password_confirm = "DifferentPass456!"
    email = "test2@example.com"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/register/" -Method POST -ContentType "application/json" -Body $body
```

**Expected Result**: Error message "Password fields didn't match."

### Test Case 1.3: Valid Password (Encrypted)
```powershell
$body = @{
    username = "testuser3"
    password = "SecurePassword123!"
    password_confirm = "SecurePassword123!"
    email = "test3@example.com"
} | ConvertTo-Json

$response = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/register/" -Method POST -ContentType "application/json" -Body $body
$response

# Check if password is encrypted in database
sqlite3 db.sqlite3 "SELECT username, password FROM auth_user WHERE username='testuser3';"
```

**Expected Result**: 
- User created successfully
- Password in database starts with `pbkdf2_sha256$`

## Test 2: Email & Username Validation

### Test Case 2.1: Duplicate Email
```powershell
# First user
$body1 = @{
    username = "user1"
    password = "Password123!"
    password_confirm = "Password123!"
    email = "duplicate@example.com"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/register/" -Method POST -ContentType "application/json" -Body $body1

# Second user with same email
$body2 = @{
    username = "user2"
    password = "Password123!"
    password_confirm = "Password123!"
    email = "duplicate@example.com"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/register/" -Method POST -ContentType "application/json" -Body $body2
```

**Expected Result**: Error "A user with this email already exists."

## Test 3: CoinGecko API Integration & Logging

### Test Case 3.1: First Request (Live API)
```powershell
# Login first
$loginBody = @{
    username = "testuser3"
    password = "SecurePassword123!"
} | ConvertTo-Json

$tokenResponse = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/token/" -Method POST -ContentType "application/json" -Body $loginBody
$token = $tokenResponse.access

# Add Bitcoin
$headers = @{
    Authorization = "Bearer $token"
}

$assetBody = @{
    coingecko_id = "bitcoin"
    symbol = "BTC"
    quantity = "0.5"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/portfolio/assets/" -Method POST -Headers $headers -ContentType "application/json" -Body $assetBody

# Get portfolio (FIRST TIME - Live API)
$portfolio1 = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/portfolio/" -Method GET -Headers $headers
$portfolio1 | ConvertTo-Json -Depth 10
```

**Expected in Logs**:
```
[INFO] Fetching live prices from CoinGecko API for: bitcoin
[DEBUG] CoinGecko API URL: https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd
[INFO] Successfully fetched prices from CoinGecko: {'bitcoin': {'usd': ...}}
```

**Expected in Response**:
```json
{
  "data_source": "live_api",
  "fetched_at": "2025-10-17T20:15:30.123456",
  "price_data": {
    "bitcoin": {"usd": 67890}
  }
}
```

### Test Case 3.2: Second Request (Cached)
```powershell
# Get portfolio again (within 60 seconds - should use cache)
$portfolio2 = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/portfolio/" -Method GET -Headers $headers
$portfolio2 | ConvertTo-Json -Depth 10
```

**Expected in Logs**:
```
[INFO] Using cached prices for bitcoin
```

**Expected in Response**:
```json
{
  "data_source": "cached",
  "fetched_at": "2025-10-17T20:15:35.123456"
}
```

## Test 4: Asset Validation

### Test Case 4.1: Invalid Quantity (Zero)
```powershell
$assetBody = @{
    coingecko_id = "ethereum"
    symbol = "ETH"
    quantity = 0
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/portfolio/assets/" -Method POST -Headers $headers -ContentType "application/json" -Body $assetBody
```

**Expected Result**: Error "Quantity must be greater than zero."

### Test Case 4.2: Invalid Quantity (Too Large)
```powershell
$assetBody = @{
    coingecko_id = "ethereum"
    symbol = "ETH"
    quantity = 9999999999
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/portfolio/assets/" -Method POST -Headers $headers -ContentType "application/json" -Body $assetBody
```

**Expected Result**: Error "Quantity is too large. Maximum allowed is 999,999,999."

### Test Case 4.3: Duplicate Asset Prevention
```powershell
# Add Bitcoin (already added in Test 3.1)
$assetBody = @{
    coingecko_id = "bitcoin"
    symbol = "BTC"
    quantity = "1.0"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/portfolio/assets/" -Method POST -Headers $headers -ContentType "application/json" -Body $assetBody
```

**Expected Result**: Error "You already have bitcoin in your portfolio. Please update the existing asset instead."

### Test Case 4.4: Symbol Validation
```powershell
# Invalid symbol with numbers
$assetBody = @{
    coingecko_id = "ethereum"
    symbol = "ETH123"
    quantity = "1.0"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/portfolio/assets/" -Method POST -Headers $headers -ContentType "application/json" -Body $assetBody
```

**Expected Result**: Error "Symbol should only contain letters."

### Test Case 4.5: CoinGecko ID Validation
```powershell
# Invalid CoinGecko ID with special characters
$assetBody = @{
    coingecko_id = "bitcoin@#$"
    symbol = "BTC"
    quantity = "1.0"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/portfolio/assets/" -Method POST -Headers $headers -ContentType "application/json" -Body $assetBody
```

**Expected Result**: Error "CoinGecko ID can only contain letters, numbers, and hyphens."

## Test 5: Error Handling

### Test Case 5.1: Invalid CoinGecko ID (No Price Data)
```powershell
$assetBody = @{
    coingecko_id = "nonexistentcoin123"
    symbol = "FAKE"
    quantity = "100"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/portfolio/assets/" -Method POST -Headers $headers -ContentType "application/json" -Body $assetBody

# Get portfolio
$portfolio = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/portfolio/" -Method GET -Headers $headers
$portfolio | ConvertTo-Json -Depth 10
```

**Expected in Logs**:
```
[WARNING] No price data found for nonexistentcoin123
```

**Expected in Response**: Price will be 0 for that asset

### Test Case 5.2: Test Without Authentication
```powershell
# Try to get portfolio without token
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/portfolio/" -Method GET
```

**Expected Result**: 401 Unauthorized error

## Test 6: Complete Workflow Test

```powershell
# 1. Register
$registerBody = @{
    username = "fulltest"
    password = "CompleteTest123!"
    password_confirm = "CompleteTest123!"
    email = "fulltest@example.com"
} | ConvertTo-Json

$user = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/register/" -Method POST -ContentType "application/json" -Body $registerBody
Write-Host "✅ User registered: $($user.user.username)" -ForegroundColor Green

# 2. Login
$loginBody = @{
    username = "fulltest"
    password = "CompleteTest123!"
} | ConvertTo-Json

$tokens = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/token/" -Method POST -ContentType "application/json" -Body $loginBody
$token = $tokens.access
Write-Host "✅ Token obtained" -ForegroundColor Green

# 3. Add Bitcoin
$headers = @{ Authorization = "Bearer $token" }
$btcBody = @{
    coingecko_id = "bitcoin"
    symbol = "BTC"
    quantity = "0.5"
} | ConvertTo-Json

$btc = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/portfolio/assets/" -Method POST -Headers $headers -ContentType "application/json" -Body $btcBody
Write-Host "✅ Bitcoin added: $($btc.quantity) BTC" -ForegroundColor Green

# 4. Add Ethereum
$ethBody = @{
    coingecko_id = "ethereum"
    symbol = "ETH"
    quantity = "2.0"
} | ConvertTo-Json

$eth = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/portfolio/assets/" -Method POST -Headers $headers -ContentType "application/json" -Body $ethBody
Write-Host "✅ Ethereum added: $($eth.quantity) ETH" -ForegroundColor Green

# 5. Get Portfolio with Live Prices
$portfolio = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/portfolio/" -Method GET -Headers $headers
Write-Host "`n📊 PORTFOLIO SUMMARY" -ForegroundColor Cyan
Write-Host "Total Value: $$$($portfolio.total_portfolio_value)" -ForegroundColor Yellow
Write-Host "Data Source: $($portfolio.data_source)" -ForegroundColor Yellow
Write-Host "Fetched At: $($portfolio.fetched_at)" -ForegroundColor Yellow

Write-Host "`n💰 ASSETS:" -ForegroundColor Cyan
foreach ($asset in $portfolio.assets_with_prices) {
    Write-Host "  $($asset.symbol): $($asset.quantity) @ $$$($asset.current_price_usd) = $$$($asset.total_value_usd)" -ForegroundColor White
}

# 6. Update Bitcoin Quantity
$updateBody = @{
    quantity = "1.5"
} | ConvertTo-Json

$btcId = $btc.id
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/portfolio/assets/$btcId/" -Method PATCH -Headers $headers -ContentType "application/json" -Body $updateBody
Write-Host "`n✅ Bitcoin quantity updated to 1.5 BTC" -ForegroundColor Green

# 7. Get Updated Portfolio
$updatedPortfolio = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/portfolio/" -Method GET -Headers $headers
Write-Host "`n📊 UPDATED PORTFOLIO" -ForegroundColor Cyan
Write-Host "New Total Value: $$$($updatedPortfolio.total_portfolio_value)" -ForegroundColor Yellow
Write-Host "Data Source: $($updatedPortfolio.data_source) (should be 'cached' if within 60s)" -ForegroundColor Yellow
```

## Verification Checklist

After running the tests, verify:

### ✅ Password Security
- [ ] Weak passwords are rejected
- [ ] Passwords are hashed in database (starts with `pbkdf2_sha256$`)
- [ ] Password confirmation works
- [ ] Cannot see plain text password anywhere

### ✅ Validation
- [ ] Duplicate emails rejected
- [ ] Duplicate usernames rejected
- [ ] Duplicate assets prevented
- [ ] Invalid quantities rejected
- [ ] Invalid symbols rejected
- [ ] Invalid CoinGecko IDs rejected

### ✅ CoinGecko Integration
- [ ] First request fetches from API (check logs)
- [ ] Second request uses cache (check logs)
- [ ] Response includes `data_source` field
- [ ] Response includes `fetched_at` timestamp
- [ ] Logs show actual CoinGecko URL
- [ ] Logs show fetched prices

### ✅ Error Handling
- [ ] Graceful error messages
- [ ] Portfolio returns even if CoinGecko fails
- [ ] Appropriate HTTP status codes
- [ ] Detailed error messages in response

### ✅ Logging
- [ ] Logs created in `logs/` folder
- [ ] API calls logged with DEBUG level
- [ ] Errors logged with ERROR level
- [ ] Can view logs in real-time

## View Logs

```powershell
# View all logs
Get-Content .\logs\api.log

# View last 50 lines
Get-Content .\logs\api.log -Tail 50

# Watch logs in real-time
Get-Content .\logs\api.log -Wait

# Search for CoinGecko calls
Select-String -Path .\logs\api.log -Pattern "CoinGecko"

# Search for errors
Select-String -Path .\logs\api.log -Pattern "ERROR"
```

## Success Indicators

You should see in the logs:

```
[INFO] 2025-10-17 20:15:30 - Fetching live prices from CoinGecko API for: bitcoin,ethereum
[DEBUG] 2025-10-17 20:15:30 - CoinGecko API URL: https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum&vs_currencies=usd
[INFO] 2025-10-17 20:15:31 - Successfully fetched prices from CoinGecko: {'bitcoin': {'usd': 67890.12}, 'ethereum': {'usd': 3456.78}}
[INFO] 2025-10-17 20:15:31 - Portfolio 1 total value: $36234.56
[INFO] 2025-10-17 20:15:35 - Using cached prices for bitcoin,ethereum
```

This confirms:
1. ✅ CoinGecko API is being called
2. ✅ Prices are being fetched successfully
3. ✅ Caching is working
4. ✅ Portfolio calculations are correct
