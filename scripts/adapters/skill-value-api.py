#!/usr/bin/env python3
"""Stateless, tool-free text APIs for the synthetic Skill value experiment.

No shell, agent SDK, tools, browser, external integrations, automatic retry,
provider fallback, user files, or user data. Keys are read from environment at
request time and never serialized or printed. The existing isolated Codex
adapter and its security checks are intentionally not changed.
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request

MAX_PROMPT_BYTES=250_000
MAX_RESPONSE_BYTES=1_000_000
PROVIDERS={'openai':'OPENAI_API_KEY','anthropic':'ANTHROPIC_API_KEY','gemini':'GEMINI_API_KEY'}
MODEL_ID=re.compile(r'^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$')


class ApiError(ValueError):
    """A bounded, non-secret failure code; do not print provider raw errors."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Credentials must never be forwarded to redirected hosts.
        return None


def parameters(provider, model, max_output_tokens):
    if provider not in PROVIDERS or not isinstance(model,str) or not MODEL_ID.fullmatch(model):
        raise ApiError('invalid provider or model ID')
    if not isinstance(max_output_tokens,int) or isinstance(max_output_tokens,bool) or not 512<=max_output_tokens<=8192:
        raise ApiError('invalid bounded output token budget')
    api={'openai':'responses-v1','anthropic':'messages-2026-10-21','gemini':'generateContent-v1beta'}[provider]
    return {'provider':provider,'model':model,'api':api,'max_output_tokens':max_output_tokens,'tools':'none','state':'stateless','format':'plain-json-prompt'}


def build_request(provider,model,prompt,max_output_tokens,key):
    parameters(provider,model,max_output_tokens)
    if not isinstance(prompt,str) or not prompt.strip() or len(prompt.encode('utf-8'))>MAX_PROMPT_BYTES:
        raise ApiError('prompt exceeds pilot bound')
    if not isinstance(key,str) or not key or len(key)>4096 or any(c.isspace() for c in key):
        raise ApiError('missing or invalid configured provider credential')
    headers={'Content-Type':'application/json','Accept':'application/json'}
    if provider=='openai':
        url='https://api.openai.com/v1/responses'
        headers['Authorization']='Bearer '+key
        body={'model':model,'input':prompt,'max_output_tokens':max_output_tokens,'store':False}
    elif provider=='anthropic':
        url='https://api.anthropic.com/v1/messages'
        headers.update({'Authorization':'Bearer '+key,'anthropic-version':'2026-10-21'})
        body={'model':model,'messages':[{'role':'user','content':prompt}],'max_tokens':max_output_tokens}
    else:
        url='https://generativelanguage.googleapis.com/v1beta/models/'+model+':generateContent'
        headers['x-goog-api-key']=key
        body={'contents':[{'role':'user','parts':[{'text':prompt}]}],'generationConfig':{'maxOutputTokens':max_output_tokens,'candidateCount':1}}
    return urllib.request.Request(url,data=json.dumps(body,ensure_ascii=False).encode('utf-8'),headers=headers,method='POST')


def _counts(usage,mapping):
    if not isinstance(usage,dict): return None
    out={}
    for key,dest in mapping.items():
        v=usage.get(key)
        if isinstance(v,int) and not isinstance(v,bool) and v>=0:out[dest]=v
    return out or None


def extract(provider,response):
    """Only model-visible text. Explicit non-text/tool output is never executed."""
    if not isinstance(response,dict): raise ApiError('unexpected response envelope')
    if provider=='openai':
        actual=response.get('model');texts=[]
        if response.get('status')!='completed': raise ApiError('model response not completed')
        for item in response.get('output',[]):
            if item.get('type')=='reasoning': continue
            if item.get('type')!='message' or item.get('role')!='assistant':raise ApiError('unexpected non-message output')
            for part in item.get('content',[]):
                if part.get('type')!='output_text' or not isinstance(part.get('text'),str):raise ApiError('no usable text output')
                texts.append(part['text'])
        usage=_counts(response.get('usage'),{'input_tokens':'input','output_tokens':'output','total_tokens':'total'})
    elif provider=='anthropic':
        actual=response.get('model');texts=[]
        if response.get('stop_reason')!='end_turn':raise ApiError('message did not finish normally')
        for block in response.get('content',[]):
            if block.get('type') in ('thinking','redacted_thinking'):continue
            if block.get('type')!='text' or not isinstance(block.get('text'),str):raise ApiError('unexpected non-text output')
            texts.append(block['text'])
        usage=_counts(response.get('usage'),{'input_tokens':'input','output_tokens':'output','cache_creation_input_tokens':'cache_creation_input','cache_read_input_tokens':'cache_read_input'})
    elif provider=='gemini':
        actual=response.get('modelVersion');texts=[];candidates=response.get('candidates',[])
        if len(candidates)!=1 or candidates[0].get('finishReason')!='STOP':raise ApiError('candidate did not finish normally')
        for part in candidates[0].get('content',{}).get('parts',[]):
            if any(k in part for k in ('functionCall','functionResponse','executableCode','codeExecutionResult')):raise ApiError('unexpected tool output')
            if part.get('thought') is True:continue
            if not isinstance(part.get('text'),str):raise ApiError('unexpected non-text output')
            texts.append(part['text'])
        usage=_counts(response.get('usageMetadata'),{'promptTokenCount':'input','candidatesTokenCount':'output','totalTokenCount':'total','thoughtsTokenCount':'reasoning','cachedContentTokenCount':'cache_read_input'})
    else:raise ApiError('unknown provider')
    if not isinstance(actual,str) or not actual.strip() or len(actual)>256 or not texts or not ''.join(texts).strip():
        raise ApiError('missing actual model or text')
    return {'actual_model':actual,'text':'\n'.join(texts),'reported_tokens':usage}


def call(provider,model,prompt,max_output_tokens,timeout):
    if not isinstance(timeout,int) or not 15<=timeout<=600:raise ApiError('invalid timeout')
    p=parameters(provider,model,max_output_tokens)
    req=build_request(provider,model,prompt,max_output_tokens,os.environ.get(PROVIDERS[provider],''))
    opener=urllib.request.build_opener(NoRedirect())
    try:
        with opener.open(req,timeout=timeout) as response:
            if response.status!=200:raise ApiError('provider HTTP '+str(response.status))
            raw=response.read(MAX_RESPONSE_BYTES+1)
    except urllib.error.HTTPError as e:
        raise ApiError('provider HTTP '+str(e.code)) from None
    except (urllib.error.URLError,TimeoutError,OSError):
        raise ApiError('provider transport unavailable') from None
    if len(raw)>MAX_RESPONSE_BYTES:raise ApiError('provider response exceeds pilot bound')
    try: return extract(provider,json.loads(raw))
    except (TypeError,KeyError,IndexError,AttributeError,json.JSONDecodeError,UnicodeDecodeError):
        raise ApiError('invalid provider response envelope') from None
