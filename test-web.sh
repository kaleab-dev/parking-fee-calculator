#!/bin/sh
# Usage: sh test-web.sh
# The server must already be running: python server.py

URL="http://localhost:8000"
FAILED=0

# Reusable validation framework matching the teacher's example layout
check() {
  reply=$(curl -s "$URL$2")

  if echo "$reply" | grep -qF -- "$3"; then
    echo "PASS: $1"
  else
    echo "FAIL: $1 -> got '$reply', expected it to contain '$3'"
    FAILED=1
  fi
}

# ---------------------------------------------------------------
# The tests mapping out the Airport Parking Calculator endpoints
# ---------------------------------------------------------------

# A quick check that the website layout renders cleanly
check "home page loads"       "/"                               "Airport Parking Fee Calculator"

# Normal cases: standard core calculations
check "2 hrs 30 mins"         "/calculate?hrs=2&mins=30"        "The total amount is 7.00 Euros."
check "1 hr 15 mins"          "/calculate?hrs=1&mins=15"        "The total amount is 3.75 Euros."

# Edge cases: 24 hour flat fee limits and minimum boundary tests
check "exactly 24 hours"      "/calculate?hrs=24&mins=0"        "The total amount is 15.00 Euros."
check "exactly 5 hours"       "/calculate?hrs=5&mins=0"         "The total amount is 12.00 Euros."

# Error cases: ensuring structured input validations catch anomalies
check "abc text is rejected"  "/calculate?hrs=abc&mins=30"      "\"ok\": false"
check "over 24 hrs rejected"  "/calculate?hrs=25&mins=0"        "\"ok\": false"
check "negative input checked" "/calculate?hrs=-2&mins=30"       "\"ok\": false"

# ---------------------------------------------------------------
# The summary block
# ---------------------------------------------------------------

if [ "$FAILED" -eq 0 ]; then
  echo "All website tests passed"
else
  echo "Some website tests failed"
fi

exit $FAILED