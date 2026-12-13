// ClosingScores v1.17 (Mat 12/13/2026): a=config takes the IF day rows from the Raven Band Hub's Settings tab,
// so the yearly IF switch is typed in ONE place. Board Settings rows of the same names are only a backup.
const fs = require('fs'), a = require('assert'), path = require('path');
const LOG = '1GeHtIMEPq2RIuceFiaXBoGpsz9tYpx442Q7AbzYp79E', HUB = '1uy6VzYC09kEKagKUM9pXm7qduuny06wLRWd776cvyRU';
function sheet(rows) {
  return { getLastRow: () => rows.length, getRange: (r, c, nr, nc) => ({ getDisplayValues: () => rows.slice(r - 1, r - 1 + nr).map(x => x.slice(c - 1, c - 1 + nc).map(String)) }) };
}
let board = [], hub = [], hubOpens = 0, hubBroken = false;
global.SpreadsheetApp = { openById: id => {
  if (id === HUB) { hubOpens++; if (hubBroken) throw new Error('no access'); return { getSheetByName: n => n === 'Settings' ? sheet(hub) : null }; }
  if (id === LOG) return { getSheetByName: n => n === 'Board Settings' && board.length ? sheet(board) : null };
  throw new Error('unexpected sheet ' + id);
} };
const cache = {};
global.CacheService = { getScriptCache: () => ({ get: k => cache[k] || null, put: (k, v) => { cache[k] = v; } }) };
const props = { closingKey: 'K'.repeat(20) };
global.PropertiesService = { getScriptProperties: () => ({ getProperty: k => props[k] || null, setProperty: (k, v) => props[k] = v }) };
global.ContentService = { MimeType: { JSON: 'j' }, createTextOutput: s => ({ setMimeType: () => JSON.parse(s) }) };
global.LockService = { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) };
global.Session = { getScriptTimeZone: () => 'America/New_York' };
global.Logger = { log() {} };
eval(fs.readFileSync(path.join(__dirname, '..', 'apps-script', 'ClosingScores.gs'), 'utf8'));
const cfg = () => doGet({ parameter: { a: 'config', k: props.closingKey } }).config;
const fresh = () => { Object.keys(cache).forEach(k => delete cache[k]); };

// 1. Hub has the rows: they come through under the board's names, and win over Board Settings
board = [['Name', 'Value'], ['Method book PDF link', 'https://x'], ['IF day', 'Monday'], ['if switch date', '2/2/2027']];
hub = [['Setting', 'Value'], ['Warm-up Packets', 'x'], ['IF Day', 'Tuesday'], ['IF Day After Switch', 'Thursday'], ['IF Switch Date', '1/5/2027']];
let c = cfg();
a.equal(c['IF day'], 'Tuesday', 'Hub IF Day wins over Board Settings');
a.equal(c['IF day after switch'], 'Thursday');
a.equal(c['IF switch date'], '1/5/2027', 'Hub switch date wins');
a.ok(!('if switch date' in c), 'the Board Settings row with other letter case is replaced, not doubled');
a.equal(c['Method book PDF link'], 'https://x', 'other Board Settings rows untouched');
a.ok(!('Warm-up Packets' in c), 'only the IF rows are taken from the Hub');

// 2. saved 10 minutes: a second config call doesn't open the Hub again
const n = hubOpens; cfg(); a.equal(hubOpens, n, 'Hub read is cached');

// 3. a blank Hub row keeps the Board Settings value
fresh(); hub = [['IF Day', ''], ['IF Switch Date', '1/5/2027']];
c = cfg(); a.equal(c['IF day'], 'Monday', 'blank Hub row → Board Settings value stays'); a.equal(c['IF switch date'], '1/5/2027');

// 4. Hub can't be opened: Board Settings still served, nothing breaks
fresh(); hubBroken = true;
c = cfg(); a.equal(c['IF day'], 'Monday'); a.equal(c['if switch date'], '2/2/2027'); a.equal(c['Method book PDF link'], 'https://x');
hubBroken = false;

// 5. no Board Settings tab at all: Hub rows still come through
fresh(); board = []; hub = [['IF Day', 'Tuesday'], ['IF Day After Switch', 'Thursday'], ['IF Switch Date', '1/5/2027']];
a.deepEqual(cfg(), { 'IF day': 'Tuesday', 'IF day after switch': 'Thursday', 'IF switch date': '1/5/2027' });

// 6. key still required
a.equal(doGet({ parameter: { a: 'config', k: 'nope' } }).ok, false);
console.log('config_if_gs_test: ok');
