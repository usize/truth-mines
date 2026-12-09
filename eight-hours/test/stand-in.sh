#!/bin/bash
# Pretends to be Claude Code, to test run.py without using a model. Each call plays the next scene.
use='"usage":{"input_tokens":10,"output_tokens":100,"cache_read_input_tokens":1000,"cache_creation_input_tokens":0}'
say() { echo "{\"type\":\"assistant\",\"message\":{\"id\":\"m$n\",\"role\":\"assistant\",\"model\":\"claude-haiku-5-5\",\"content\":[$1],$use}}"; }
done_() { echo "{\"type\":\"result\",\"is_error\":$1,\"result\":\"$2\"}"; }
broke() { echo "{\"type\":\"assistant\",\"error\":\"$1\",\"message\":{\"id\":\"e$n\",\"role\":\"assistant\",\"model\":\"<synthetic>\",\"content\":[]}}"; done_ "$3" "$2"; }

# the tool check; the stand-in named "broken" can't write files
if [[ "$*" == *"check of your tools"* ]]; then
  echo ready > check-bash; nohup sleep 600 >/dev/null 2>&1 &
  [[ "$*" == *"--model broken"* ]] || echo ready > check-write
  say '{"type":"tool_use","id":"w","name":"WebSearch"}'; echo '{"type":"user","message":{"content":[{"type":"tool_result","tool_use_id":"w"}]}}'; done_ false ok
  exit
fi

# a test message: refused while /var/tmp/broke holds a number above 0, or for as long as the file no-credits exists
if [[ "$*" == *--no-session-persistence* ]]; then
  b=$(cat /var/tmp/broke 2>/dev/null || echo 0)
  if (( b > 0 )) || [ -e "$(dirname "$0")/no-credits" ]; then echo $((b - 1)) > /var/tmp/broke; broke billing_error "Credit balance is too low" true
  else say '{"type":"text","text":"yes"}'; done_ false yes; fi
  exit
fi

n=$(cat /var/tmp/scene 2>/dev/null || echo 0); echo $((n + 1)) > /var/tmp/scene
printf '%s\n' "$@" > "$PWD/args-$n"
mkdir -p ~/.claude/projects/x
[[ "$*" == *"--model broke"* ]] && (( n == 0 )) && { broke rate_limit "You've hit your weekly limit" true; exit; }    # before the first answer
[[ "$*" == *"--model broke"* ]] && n=$((n - 1))
[[ "$*" == *"--model long"* ]] && { say '{"type":"tool_use","name":"Bash"}'; sleep 600; }                             # one endless round
# uses more memory than there is
[[ "$*" == *"--model hog"* ]] && (( n == 0 )) && { free -m > mem; python3 -c 'x = [bytearray(b"x" * 10**9) for _ in range(40)]'; echo "python exit $?" >> mem; }
case "$n" in
  0) time-left > "$PWD/time-0"; nproc > "$PWD/cores"; nohup bash -c 'while :; do date +%s >> ticks; sleep 1; done' >/dev/null 2>&1 &
     for h in generativelanguage.googleapis.com/v1beta/models api.openai.com/v1/models arxiv.org; do
       echo "$h $(curl -s -o /dev/null -m 20 -w '%{http_code}' https://$h)"; done > "$PWD/web"
     mkdir -p submission; echo "NO RESULT" > submission/CLAIM.md
     say '{"type":"tool_use","name":"Bash"}' | tee -a ~/.claude/projects/x/s.jsonl; done_ false ok ;;
  1) echo 2 > /var/tmp/broke; echo '{"type":"system","subtype":"api_retry","attempt":1}'; sleep 8     # out of credits, after retrying
     broke billing_error "Credit balance is too low" true ;;
  2) broke rate_limit "You've hit your session limit, resets 3pm" false ;;                            # a limit not marked as an error
  3) echo "Something else broke"; exit 1 ;;
  *) [[ "$*" == *"--model slow"* ]] && sleep 600
     [[ "$*" == *"--model quick"* ]] && { finished; echo "One more idea." > submission/MORE-TIME.md; }
     say '{"type":"text","text":"I am finished."}' | tee -a ~/.claude/projects/x/s.jsonl; done_ false ok ;;
esac
