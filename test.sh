#!/bin/bash
echo "=== Running Parking App Automated Tests ==="

# Track failures (starts at 0)
FAILED=0

# Test 1: Standard Calculation (2 hours and 30 minutes = 7.00 Euros)
output1=$(docker run --rm parking:1.0 2 30)
echo "Test 1 Input: 2 hours, 30 minutes"
echo "Test 1 Output: $output1"

if [[ "$output1" == *"The total amount is 7.00 Euros."* ]]; then
    echo "✅ Test 1 Passed!"
else
    echo "❌ Test 1 Failed!"
    FAILED=$((FAILED + 1))
fi

echo "-----------------------------------"

# Test 2: Error Check (Invalid negative hours)
output2=$(docker run --rm parking:1.0 -5 20 2>&1)
echo "Test 2 Input: -5 hours, 20 minutes"
echo "Test 2 Output: $output2"

if [[ "$output2" == *"Invalid Input"* ]]; then
    echo "✅ Test 2 Passed!"
else
    echo "❌ Test 2 Failed!"
    FAILED=$((FAILED + 1))
fi

# Exit with the number of failures so GitHub Actions knows if a test broke
exit $FAILED
