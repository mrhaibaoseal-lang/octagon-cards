// 改過門檻（rules.cjs）後跑：確認使用者挑過的錯還抓得到、認可過的動作沒被誤擋。
//   node regress.cjs [對照組資料夾]   對照組是存好的量測數字，含動作資料，不進 repo
const fs = require('fs'), path = require('path'), zlib = require('zlib'), RULES = require('./rules.cjs');
const dir = process.argv[2] || '/mnt/project-files/gameplay/檢查對照組';
const ANY = '*';
// [檔名, 段名, 一定要抓到的, 可以不過的（認可版填允許的例外）, 說明]
const CASES = [
  ['站立_認可', ANY, [], [], '使用者認可的五招'],
  ['纏鬥_認可', ANY, [], ['脖子太長'], '使用者認可的四段；脖子是後來才定的標準'],
  ['站立_第1版', 'low', ['低頭', '脖子太長'], null, '使用者說頭低著看地板'],
  ['站立_第1版', 'high', ['低頭', '脖子太長', '兩腳離地', '大腿絞住'], null, '使用者說頭太低、髖部不像人'],
  ['站立_第2版', 'high', ['脖子太長', '大腿絞住'], null, '抬頭後，踢腿時髖部絞住'],
  ['站立_第3版', ANY, ['脖子太長'], null, '使用者說脖子長得不合理'],
  ['地面_第2版', 'mnt', ['手臂轉圈', '穿進對方'], null, '使用者說側壓轉騎乘的手臂又轉一圈'],
  ['地面_第2版', 'tap', ['手臂轉圈'], null, '十字固的手臂轉圈'],
  ['籠邊_頭歪', 'turn', ['頭歪太多'], null, '使用者說頭歪太誇張'],
  ['地面_單腿抱摔', 'sgl', ['手臂穿過頭'], null, '使用者說單腿抱摔完全不行；手臂穿過對方的頭'],
  ['籠邊_撫平前', ANY, ['手抽動'], null, '使用者說手一直抽動'],
  ['地面_手臂穿腿', ANY, ['手臂穿過腿'], null, '十字固跨腿穿過自己的手臂、雙腿抱摔左手穿過大腿（自己查到的）'],
];
const cache = {}, load = f => cache[f] ||= JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(dir, f + '.json.gz'))));
let wrong = 0;
for (const [file, take, must, allow, note] of CASES) for (const T of load(file).filter(T => take == ANY || T.take == take)) {
  const bad = RULES.filter(r => (r.judge(T) || []).some(x => x.bad)).map(r => r.id);
  const missed = must.filter(id => !bad.includes(id)), extra = allow ? bad.filter(id => !allow.includes(id)) : [];
  if (missed.length || extra.length) wrong++;
  console.log(`${missed.length || extra.length ? '✗' : '✓'} ${file} ${T.take}｜${note}${missed.length ? '｜沒抓到：' + missed.join('、') : ''}${extra.length ? '｜誤擋：' + extra.join('、') : ''}`);
}
console.log(wrong ? `\n${wrong} 個對照組不對，先別用這組門檻。` : '\n對照組全部正確。'); process.exit(wrong ? 1 : 0);
