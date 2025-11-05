#!/bin/bash
# Stress test: Create and process 1000 cubes
# Target: <1s API response, stable operation

GATEWAY_URL="http://localhost:8088/main/system/webdev/api"

echo "🎲 KONOMI 1000 Cube Stress Test"
echo "================================"
echo ""

# Create 1000 cubes
echo "Creating 1000 cubes..."
START=$(date +%s%N)
curl -s -X POST "$GATEWAY_URL" \
  -H "Content-Type: application/json" \
  -d '{"action":"create_cube","count":1000}' > /tmp/create_result.json
END=$(date +%s%N)

CREATE_TIME=$(( (END - START) / 1000000 ))
echo "✓ Created 1000 cubes in ${CREATE_TIME}ms"
cat /tmp/create_result.json | python -m json.tool
echo ""

# Process 100 random cubes
echo "Processing 100 random cubes..."
TOTAL_TIME=0
SUCCESS_COUNT=0

for i in $(seq 1 100); do
  CUBE_ID=$((RANDOM % 1000))
  VERTEX=("NEU" "NED" "NWU" "NWD" "SEU" "SED" "SWU" "SWD" "CTR")
  V=${VERTEX[$((RANDOM % 9))]}

  START=$(date +%s%N)
  RESULT=$(curl -s -X POST "$GATEWAY_URL" \
    -H "Content-Type: application/json" \
    -d "{\"action\":\"proc\",\"id\":$CUBE_ID,\"v\":\"$V\",\"txt\":\"test $i\"}")
  END=$(date +%s%N)

  TIME=$(( (END - START) / 1000000 ))
  TOTAL_TIME=$((TOTAL_TIME + TIME))

  if echo "$RESULT" | grep -q '"success":true'; then
    SUCCESS_COUNT=$((SUCCESS_COUNT + 1))
  fi

  if [ $((i % 10)) -eq 0 ]; then
    echo "  Processed $i/100 cubes... (avg: $((TOTAL_TIME / i))ms)"
  fi
done

AVG_TIME=$((TOTAL_TIME / 100))
echo ""
echo "Results:"
echo "  Total processed: 100"
echo "  Successful: $SUCCESS_COUNT"
echo "  Average time: ${AVG_TIME}ms"
echo "  Total time: ${TOTAL_TIME}ms"
echo ""

# Check targets
echo "Target validation:"
if [ $AVG_TIME -lt 1000 ]; then
  echo "  ✓ <1s API response: PASS (${AVG_TIME}ms)"
else
  echo "  ✗ <1s API response: FAIL (${AVG_TIME}ms)"
fi

if [ $SUCCESS_COUNT -eq 100 ]; then
  echo "  ✓ Stability: PASS (100% success)"
else
  echo "  ✗ Stability: FAIL (${SUCCESS_COUNT}% success)"
fi

echo ""
echo "✅ Stress test completed!"
