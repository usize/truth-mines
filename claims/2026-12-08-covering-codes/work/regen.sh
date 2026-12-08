#!/bin/bash
cd /Users/Shared/eight-hours/1208-7bd306 && python3 work/gen_claim.py >/dev/null && cat work/claim_table.md work/claim_tail.md > submission/CLAIM.md && grep -c "^| K_" submission/CLAIM.md
