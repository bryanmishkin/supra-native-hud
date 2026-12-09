#!/bin/sh
# Isolated local socket tests, with inert factory senders; no vehicle connection.
set -eu
: "${RESULTS:?Set a new output directory}"
test ! -e "$RESULTS"
mkdir "$RESULTS"
sh /source/environment/test-handoff-abis.sh > "$RESULTS/abi-tests.log" 2>&1
cp -R /tmp/hook-abi "$RESULTS/abi"
for abi in nav hmi; do
 python3 /source/tests/broker_failure_recovery.py "$RESULTS/abi/$abi" --role "$abi" --output "$RESULTS/$abi-errors.json"
 python3 /source/tests/broker_backlog_recovery.py "$RESULTS/abi/$abi" --role "$abi" --output "$RESULTS/$abi-backlog.json" > "$RESULTS/$abi-backlog.log"
done
for test in test_factory_lease test_factory_coverage_evidence; do
 g++ -std=c++98 -Wall -Wextra -Werror -I/source/src /source/src/factory_lease.cpp "/source/tests/$test.cpp" -o "$RESULTS/$test"
 "$RESULTS/$test"
done
