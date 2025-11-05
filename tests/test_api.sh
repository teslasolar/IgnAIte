#!/bin/bash
# KONOMI API Test Suite
# Tests all REST API endpoints

GATEWAY_URL="http://localhost:8088/main/system/webdev/api"

echo "🏭 KONOMI API Test Suite"
echo "========================="
echo ""

# Test 1: GET status
echo "Test 1: GET /api (status)"
curl -s -X GET "$GATEWAY_URL" | python -m json.tool
echo ""
echo ""

# Test 2: Create BlockArray
echo "Test 2: POST /api (create array 10x10x10)"
curl -s -X POST "$GATEWAY_URL" \
  -H "Content-Type: application/json" \
  -d '{"action":"create","size":[10,10,10]}' | python -m json.tool
echo ""
echo ""

# Test 3: Set value in BlockArray
echo "Test 3: POST /api (set value)"
curl -s -X POST "$GATEWAY_URL" \
  -H "Content-Type: application/json" \
  -d '{"action":"set","x":5,"y":5,"z":5,"value":42}' | python -m json.tool
echo ""
echo ""

# Test 4: Get value from BlockArray
echo "Test 4: POST /api (get value)"
curl -s -X POST "$GATEWAY_URL" \
  -H "Content-Type: application/json" \
  -d '{"action":"get","x":5,"y":5,"z":5}' | python -m json.tool
echo ""
echo ""

# Test 5: Create cubes
echo "Test 5: POST /api (create 10 cubes)"
curl -s -X POST "$GATEWAY_URL" \
  -H "Content-Type: application/json" \
  -d '{"action":"create_cube","count":10}' | python -m json.tool
echo ""
echo ""

# Test 6: Process cube
echo "Test 6: POST /api (process cube)"
curl -s -X POST "$GATEWAY_URL" \
  -H "Content-Type: application/json" \
  -d '{"action":"proc","id":1,"v":"NEU","txt":"sensor alarm high temperature"}' | python -m json.tool
echo ""
echo ""

# Test 7: Matrix multiplication
echo "Test 7: POST /api (matrix multiply)"
curl -s -X POST "$GATEWAY_URL" \
  -H "Content-Type: application/json" \
  -d '{"action":"matmul","a":[[1,2],[3,4]],"b":[[5,6],[7,8]]}' | python -m json.tool
echo ""
echo ""

# Test 8: Text encoding
echo "Test 8: POST /api (encode text)"
curl -s -X POST "$GATEWAY_URL" \
  -H "Content-Type: application/json" \
  -d '{"action":"encode","text":"temperature sensor alarm"}' | python -m json.tool
echo ""
echo ""

# Test 9: System status
echo "Test 9: POST /api (detailed status)"
curl -s -X POST "$GATEWAY_URL" \
  -H "Content-Type: application/json" \
  -d '{"action":"status"}' | python -m json.tool
echo ""
echo ""

echo "✅ Test suite completed!"
