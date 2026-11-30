/**
 * Google Sheets helper for the website translation spreadsheet.
 * Sheet columns: key | en | ar | tr
 * Add this in Extensions > Apps Script, then reload the spreadsheet.
 */
function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('Website translations')
    .addItem('Fill missing translation drafts', 'fillMissingDrafts')
    .addToUi();
}

function onEdit(event) {
  if (!event || !event.range) return;

  const sheet = event.range.getSheet();
  const row = event.range.getRow();
  const column = event.range.getColumn();
  if (row < 2 || column !== 2) return; // Only react to edits in English.

  setDraftFormulas_(sheet, row);
}

function fillMissingDrafts() {
  const sheet = SpreadsheetApp.getActiveSheet();
  const lastRow = sheet.getLastRow();
  if (lastRow < 2) return;

  for (let row = 2; row <= lastRow; row += 1) {
    if (sheet.getRange(row, 2).getValue()) setDraftFormulas_(sheet, row);
  }
}

function setDraftFormulas_(sheet, row) {
  const english = sheet.getRange(row, 2).getA1Notation();
  const arabic = sheet.getRange(row, 3);
  const turkish = sheet.getRange(row, 4);

  if (!arabic.getFormula() && !arabic.getValue()) {
    arabic.setFormula(`=IF(${english}="","",GOOGLETRANSLATE(${english},"en","ar"))`);
  }
  if (!turkish.getFormula() && !turkish.getValue()) {
    turkish.setFormula(`=IF(${english}="","",GOOGLETRANSLATE(${english},"en","tr"))`);
  }
}
