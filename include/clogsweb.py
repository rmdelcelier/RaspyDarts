#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Envoyer mes journaux, page of the borne (served by include/cgallery.py) : the borne on a network
without Internet. Its QR code (écran F9 > Envoyer mes journaux > Avec un téléphone sur le même
réseau) opens it on a phone of this network :
- the name and what goes wrong, typed on the phone (both needed) ;
- « Récupérer les journaux » (needed first) : the archive made by the borne (include/clogsend.py,
  prepare) kept in the page ;
- « Envoyer » : sent to RaspyHub by the phone itself (its mobile data : the API allows it, CORS) ;
  without Internet on the phone : said, the archive stays in the page (Wi-Fi off, Envoyer again),
  or « Enregistrer sur le téléphone ».
The archive is given PAGE_LIFE after it was made, then the page asks to make it again on the borne.

Addresses : /journaux (the page), /journaux/archive (the archive)
"""
import html
import json

from include import clogsend

TEXTS = ('logs-page-title', 'logs-page-intro', 'logs-name', 'logs-comment', 'logs-page-get', 'logs-page-got',
         'logs-page-send', 'logs-page-save', 'logs-page-needed', 'logs-page-get-error', 'logs-page-no-internet',
         'logs-sending', 'logs-sent-title', 'logs-sent-code', 'logs-sent-id', 'logs-sent-give',
         'logs-error-too-large', 'logs-error-too-many', 'logs-error-refused', 'logs-page-expired', 'logs-explain',
         'logs-explain-keep')

STYLE = """
.logs{padding:8px 16px 24px;max-width:640px}
.logs label{display:block;margin:12px 0 4px;font-weight:bold}
.logs input,.logs textarea{width:100%;box-sizing:border-box;font-size:1em;padding:8px;border-radius:4px;border:0}
.logs .note{font-size:.85em;color:#bbb}
.logs .big{padding:0;margin-top:14px}
.logs .big button,.logs .big a{font-size:1em;padding:10px 14px}
.logs .go{background:#2e6b3a}
.logs .hidden{display:none}
.logs #state{min-height:1.4em}
.logs .bad{color:#ff8a7a}
.logs .code{font-size:3em;font-weight:bold;letter-spacing:.1em;margin:8px 0}
"""

SCRIPT = """
const $ = id => document.getElementById(id);
let archive = null;
function state(text, bad) { $('state').textContent = text || ''; $('state').className = bad ? 'bad' : ''; }
$('name').value = localStorage.getItem('raspydarts-logs-name') || '';
// The limits of RaspyHub when the phone reaches it (how long the logs are kept : 0 = until deleted)
fetch(M.api + '/limits', {headers: {'X-API-Key': M.key}}).then(reply => reply.ok ? reply.json() : null).then(limits => {
  if (!limits) return;
  const days = limits.retention_days;
  if (days === 0) $('explain').textContent = T['logs-explain-keep'];
  else if (days > 0) $('explain').textContent = T['logs-explain'].replace('{days}', days);
  if (limits.name_max > 0) $('name').maxLength = limits.name_max;
  if (limits.comment_max > 0) $('comment').maxLength = limits.comment_max;
}).catch(() => {});
$('get').onclick = async () => {
  state('');
  try {
    const reply = await fetch('/journaux/archive', {cache: 'no-store'});
    if (!reply.ok) throw new Error(reply.status);
    archive = await reply.blob();
  } catch (error) { state(T['logs-page-get-error'], true); return; }
  $('got').textContent = T['logs-page-got'].replace('{size}', Math.max(1, Math.round(archive.size / 1024)));
  $('send').disabled = false;
  const save = $('save');
  save.href = URL.createObjectURL(archive);
  save.classList.remove('hidden');
};
$('send').onclick = async () => {
  const name = $('name').value.trim(), comment = $('comment').value.trim();
  if (!name || !comment) { state(T['logs-page-needed'], true); return; }
  localStorage.setItem('raspydarts-logs-name', name);
  const form = new FormData();
  form.append('machine_id', M.id); form.append('version', M.version); form.append('name', name);
  form.append('comment', comment); form.append('infos', M.infos); form.append('source', 'page-borne');
  form.append('logs', archive, 'journaux.tar.gz');
  $('send').disabled = true;
  state(T['logs-sending']);
  let reply, body = {};
  try {
    reply = await fetch(M.api + '/', {method: 'POST', headers: {'X-API-Key': M.key}, body: form});
  } catch (error) { state(T['logs-page-no-internet'], true); $('send').disabled = false; return; }
  try { body = await reply.json(); } catch (error) { body = {}; }
  if (reply.ok && body.code) {
    const done = $('done');
    done.querySelector('.code').textContent = body.code;
    $('form').classList.add('hidden');
    done.classList.remove('hidden');
    return;
  }
  const errors = {too_large: 'logs-error-too-large', too_many: 'logs-error-too-many'};
  state(T[errors[body.error] || 'logs-error-refused'], true);
  $('send').disabled = false;
};
"""


def get(handler, conf, parts):
    '''
    The GET of the addresses of this page : True if answered
    '''
    if parts == ['journaux']:
        page(handler, conf)
        return True
    if parts == ['journaux', 'archive']:
        if clogsend.page_meta() is None:
            handler.send(410, 'gone', 'text/plain; charset=utf-8')
        else:
            handler.send_file(clogsend.PAGE_ARCHIVE, 'application/gzip')
        return True
    return False


def page(handler, conf):
    from include import cgallery    # pylint: disable=import-outside-toplevel
    _ = conf['_']
    texts = {key: _(key) for key in TEXTS}
    meta = clogsend.page_meta()
    title = texts['logs-page-title']
    if meta is None:
        body = f'<div class="logs"><p>{html.escape(texts["logs-page-expired"])}</p></div>'
        return handler.send(200, cgallery.page(conf, title, f'<style>{STYLE}</style>{body}', back=False, warn=False))
    limits = meta.get('limits') or clogsend.LIMITS
    ident = meta.get('machine_id', '?')
    # Given to the script : what goes with the archive (never the secrets : masked in it already)
    data = {'id': ident, 'version': meta.get('version', ''), 'infos': meta.get('infos', ''),
            'api': meta.get('api', clogsend.API), 'key': meta.get('key', clogsend.API_KEY)}
    escape = lambda key: html.escape(texts[key])    # pylint: disable=unnecessary-lambda-assignment
    body = (f'<div class="logs"><div id="form"><p>{escape("logs-page-intro")}</p>'
            f'<label for="name">{escape("logs-name")}</label>'
            f'<input id="name" maxlength="{int(limits.get("name_max") or 40)}" autocomplete="name">'
            f'<label for="comment">{escape("logs-comment")}</label>'
            f'<textarea id="comment" rows="5" maxlength="{int(limits.get("comment_max") or 1000)}"></textarea>'
            f'<p class="note" id="explain">{html.escape(clogsend.explanation(_, limits))}</p>'
            f'<div class="big"><button id="get">{escape("logs-page-get")}</button></div>'
            f'<p id="got"></p>'
            f'<div class="big"><button id="send" class="go" disabled>{escape("logs-page-send")}</button>'
            f'<a id="save" class="hidden" download="journaux-{html.escape(ident[:8])}.tar.gz">{escape("logs-page-save")}</a></div>'
            f'<p id="state"></p></div>'
            f'<div id="done" class="hidden"><h2>{escape("logs-sent-title")}</h2><p>{escape("logs-sent-code")}</p>'
            f'<p class="code"></p><p>{html.escape(texts["logs-sent-id"].replace("{id}", ident))}</p>'
            f'<p>{escape("logs-sent-give")}</p></div></div>')
    # </script> can not end the script early : < written < in the JSON
    values = (f'const T = {json.dumps(texts, ensure_ascii=False)};\nconst M = {json.dumps(data, ensure_ascii=False)};'
              .replace('<', '\\u003c'))
    script = f'<script>{values}{SCRIPT}</script>'
    handler.send(200, cgallery.page(conf, title, f'<style>{STYLE}</style>{body}{script}', back=False, warn=False))
