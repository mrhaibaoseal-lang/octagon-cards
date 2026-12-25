cd /home/user/octagon-cards/pipeline/stock_test/check
printf '%s\n' low_m low_t mid_m mid_t high_m high_t block_m block_t back_m back_t ko_m ko_t | xargs -P2 -I{} sh -c 'timeout 200 node check.cjs /tmp/w_chk2 {} --fast --page y2.html >/tmp/chk_{}.log 2>&1'
touch /tmp/chk.done
