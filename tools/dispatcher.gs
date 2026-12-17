/**
 * Livekoora refresh dispatcher (Google Apps Script).
 *
 * Lives in the Apps Script project "livekoora-refresh-dispatch" on
 * chatgptplussaid@gmail.com. Kept here as a copy so the code is not stranded
 * in the Apps Script editor.
 *
 * What it does: POSTs to the GitHub Actions workflow_dispatch endpoint for the
 * refresh workflow every 5 minutes, so the site gets fresh data even when
 * GitHub throttles the repo's own */5 cron (it lands every 70-95 minutes).
 *
 * The token is NOT in this file. It sits in Script Properties under GH_TOKEN:
 * a fine-grained token, repository techlumenhq/football-ar only, permission
 * Actions: Read and write. Rotation due 14 January 2027.
 *
 * To deploy: paste this into the Apps Script editor, set the GH_TOKEN script
 * property, then run dispatchRefresh once to authorise and install the trigger.
 */
const REPO = 'techlumenhq/football-ar';
const WORKFLOW = 'refresh.yml';
const REF = 'main';

function dispatchRefresh() {
  ensureTrigger_();
  const token = PropertiesService.getScriptProperties().getProperty('GH_TOKEN');
  if (!token) {
    throw new Error('GH_TOKEN script property is missing');
  }
  const url = 'https://api.github.com/repos/' + REPO + '/actions/workflows/' + WORKFLOW + '/dispatches';
  const res = UrlFetchApp.fetch(url, {
    method: 'post',
    contentType: 'application/json',
    headers: {
      Authorization: 'Bearer ' + token,
      Accept: 'application/vnd.github+json',
      'X-GitHub-Api-Version': '2022-11-28'
    },
    payload: JSON.stringify({ ref: REF }),
    muteHttpExceptions: true
  });
  const code = res.getResponseCode();
  Logger.log('dispatch ' + code + ' ' + res.getContentText());
  if (code !== 204) {
    throw new Error('dispatch failed: HTTP ' + code + ' ' + res.getContentText());
  }
}

/** Self-healing: make sure exactly one 5-minute trigger exists. */
function ensureTrigger_() {
  try {
    const triggers = ScriptApp.getProjectTriggers();
    const mine = triggers.filter(function (t) {
      return t.getHandlerFunction() === 'dispatchRefresh';
    });
    if (mine.length === 1) {
      return;
    }
    mine.forEach(function (t) { ScriptApp.deleteTrigger(t); });
    ScriptApp.newTrigger('dispatchRefresh').timeBased().everyMinutes(5).create();
    Logger.log('installed 5-minute trigger; total now ' + ScriptApp.getProjectTriggers().length);
  } catch (e) {
    Logger.log('trigger check failed: ' + e);
  }
}
