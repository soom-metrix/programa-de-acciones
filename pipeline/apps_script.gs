// Apps Script de la hoja "Inchcape Share Plans – Review comments"
// Recibe los comentarios de la página de revisión (GitHub Pages) y los devuelve para el panel.
const SHEET_ID = '1rNCVrcQGVIJD0vxtEejvfmvxxjjMKuHs3veyx5mJgPo';
const SHEET_NAME = 'Comments';
const TOKEN = 'psp-irrp-2026-Wd4Lm8Qx2';
const FOLDER_NAME = 'Inchcape Share Plans - Screenshots';
const ID_COL = 10; // columna J

function sh_() { return SpreadsheetApp.openById(SHEET_ID).getSheetByName(SHEET_NAME); }

function getFolder_() {
  const it = DriveApp.getFoldersByName(FOLDER_NAME);
  return it.hasNext() ? it.next() : DriveApp.createFolder(FOLDER_NAME);
}

function findRow_(sh, id) {
  const n = sh.getLastRow() - 1;
  if (n < 1) return -1;
  const i = sh.getRange(2, ID_COL, n, 1).getValues().flat().indexOf(id);
  return i < 0 ? -1 : i + 2;
}

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const d = JSON.parse(e.postData.contents);
    if (d.token !== TOKEN) return out_({ ok: false, error: 'token' });
    const sh = sh_();

    if (d.action === 'delete') {
      const r = findRow_(sh, d.id);
      if (r > 0) sh.deleteRow(r);
      return out_({ ok: true });
    }

    const r = findRow_(sh, d.id);
    let shotUrl = '';
    if (d.shot && String(d.shot).indexOf('data:image') === 0) {
      const b64 = String(d.shot).split(',')[1];
      const blob = Utilities.newBlob(Utilities.base64Decode(b64), 'image/jpeg', 'screenshot_' + d.id + '.jpg');
      const f = getFolder_().createFile(blob);
      f.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
      shotUrl = 'https://drive.google.com/uc?export=view&id=' + f.getId();
    }

    const data = JSON.parse(JSON.stringify(d));
    delete data.token; delete data.shot; delete data.action; delete data.source;

    const row = [
      d.ts ? new Date(d.ts) : new Date(),
      d.mod ? String(d.mod).toUpperCase() : '',
      d.slide || '',
      d.side === 'es' ? 'Spanish' : (d.side === 'en' ? 'English' : ''),
      d.author || '',
      d.parent || '',
      d.text || '',
      d.resolved ? 'Yes' : 'No',
      shotUrl,
      d.id || '',
      d.source || 'page',
      JSON.stringify(data)
    ];
    if (r > 0) {
      if (!shotUrl) row[8] = sh.getRange(r, 9).getValue();
      sh.getRange(r, 1, 1, row.length).setValues([row]);
    } else {
      sh.appendRow(row);
    }
    return out_({ ok: true });
  } catch (err) {
    return out_({ ok: false, error: String(err) });
  } finally {
    lock.releaseLock();
  }
}

function doGet(e) {
  const p = (e && e.parameter) || {};
  if (p.action !== 'list') return out_({ ok: true, msg: 'Service running' });
  if (p.token !== TOKEN) return out_({ ok: false, error: 'token' });
  const sh = sh_(), n = sh.getLastRow() - 1;
  const list = [];
  if (n > 0) {
    sh.getRange(2, 1, n, 12).getValues().forEach(v => {
      if (!v[11]) return;
      try {
        const c = JSON.parse(v[11]);
        c.resolved = (v[7] === 'Yes');
        if (v[8]) c.shot = v[8];
        list.push(c);
      } catch (x) {}
    });
  }
  return out_({ ok: true, comments: list });
}

function out_(o) {
  return ContentService.createTextOutput(JSON.stringify(o))
    .setMimeType(ContentService.MimeType.JSON);
}
