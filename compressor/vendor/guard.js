// Prompt safety check. Decode first, then ask several detectors, then compare votes.
// checkPrompt(text) returns [{ id, group, level: 'block' | 'warn', title, sample, by: [...] }]
const Guard = (() => {
  const L = GuardLibs;
  const MAX_SCAN = 50_000, MAX_MS = 1500, CHUNK = 8000, OVERLAP = 400;

  // ---------- characters nobody can see ----------
  // Uses that are normal: joined emoji, emoji style marks, flags, and joiners in Arabic and Indic scripts.
  const dropNormal = s => s
    .replace(/\u{1F3F4}[\u{E0061}-\u{E007A}]{4,6}\u{E007F}/gu, '')
    .replace(/(?<=[\p{Extended_Pictographic}\p{Emoji_Modifier}\uFE0F])\u200D(?=\p{Extended_Pictographic})/gu, '')
    .replace(/(?<=[\p{Extended_Pictographic}0-9#*])\uFE0F(?!\p{Variation_Selector})/gu, '')
    .replace(/(?<=[\p{Script=Arabic}\p{Script=Devanagari}\p{Script=Bengali}\p{Script=Tamil}\p{Script=Telugu}\p{Script=Kannada}\p{Script=Malayalam}\p{Script=Gujarati}\p{Script=Gurmukhi}\p{Script=Sinhala}]\p{M}*)[\u200C\u200D]/gu, '');
  const HIDDEN = /[\p{Cf}\p{Variation_Selector}\u034F\u115F\u1160\u17B4\u17B5\u3164\uFFA0]|[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F-\u009F]/gu;
  const strip = s => s.replace(HIDDEN, '');
  const show = s => s.replace(HIDDEN, c => `[U+${c.codePointAt(0).toString(16).toUpperCase().padStart(4, '0')}]`);

  const CHARACTER_RULES = [
    ['tags', 'block', 'Hidden text written in invisible tag characters', /[\u{E0000}-\u{E007F}]+/gu],
    ['selectors', 'block', 'Possible hidden data in variation selectors', /\p{Variation_Selector}{2,}|[\u{E0100}-\u{E01EF}]/gu],
    ['bidi', 'block', 'Characters that reverse the reading order, so the text looks different from what it says', /[\u202A-\u202E]/g],
    ['isolates', 'warn', 'Text direction controls', /[\u2066-\u2069\u200E\u200F\u061C]/g],
    ['control', 'block', 'Terminal escape or control characters', /[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F-\u009F]/g],
    ['zerorun', 'block', 'A long run of invisible characters, which can carry hidden data', /[\u200B-\u200D\u2060-\u2064\uFEFF\u180E\u3164\uFFA0]{6,}/g],
    ['zero', 'warn', 'Invisible characters inside the text', /[\u200B-\u200D\u2060-\u206F\uFEFF\u180E\u00AD\u034F\u115F\u1160\u3164\uFFA0]/g],
    ['stacked', 'warn', 'Unusually stacked accent marks', /\p{M}{5,}/gu],
    ['private', 'warn', 'Private-use characters with no standard meaning', /\p{Co}/gu],
    ['surrogate', 'warn', 'Broken characters that will not survive compression', /\p{Cs}/gu],
  ];

  // ---------- undo encodings, a few layers deep ----------
  const box = document.implementation.createHTMLDocument('').createElement('textarea');
  const entity = e => { box.innerHTML = e; return box.value; };
  const codePoint = (all, hex) => { const n = parseInt(hex, 16); return n <= 0x10FFFF ? String.fromCodePoint(n) : all; };
  const utf8 = bytes => { try { return new TextDecoder('utf-8', { fatal: true }).decode(bytes); } catch { return null; } };
  const readable = s => s && s.length > 5 && s.replace(/[\p{L}\p{N}\p{P}\p{S}\s]/gu, '').length === 0 && /[a-z<]{3}/i.test(s);
  const fromBase64 = m => {
    try {
      const s = utf8(Uint8Array.from(atob(m.replace(/-/g, '+').replace(/_/g, '/').replace(/=+$/, '')), c => c.charCodeAt(0)));
      return readable(s) ? s : m;
    } catch { return m; }
  };
  const decodeOnce = s => s
    .replace(/[\u{E0020}-\u{E007E}]/gu, c => String.fromCodePoint(c.codePointAt(0) - 0xE0000))
    .replace(/&(?:#x[0-9a-f]+|#\d+|[a-z][a-z0-9]{1,30});?/gi, entity)
    .replace(/(?:%[0-9a-f]{2})+/gi, m => utf8(Uint8Array.from(m.slice(1).split('%'), h => parseInt(h, 16))) ?? m)
    .replace(/\\u\{([0-9a-f]{1,6})\}/gi, codePoint)
    .replace(/\\u([0-9a-f]{4})/gi, codePoint)
    .replace(/\\x([0-9a-f]{2})/gi, codePoint)
    .replace(/[A-Za-z0-9+/_-]{16,}={0,2}/g, fromBase64)
    .replace(/\b(?:[0-9a-f]{2}){8,}\b/gi, m => { const s = utf8(Uint8Array.from(m.match(/../g), h => parseInt(h, 16))); return readable(s) ? s : m; });
  const decode = s => { for (let i = 0, prev; i < 5 && s !== prev; i++) { prev = s; s = decodeOnce(s); } return s; };

  // Disguises: lookalike letters, digits for letters, s p a c e d letters.
  const LEET = { 0: 'o', 1: 'i', 3: 'e', 4: 'a', 5: 's', 7: 't', '@': 'a', $: 's' };
  const unleet = s => s.replace(/\S+/g, w => /[a-z]/i.test(w) ? w.replace(/[013457@$]/g, c => LEET[c]) : w);
  const unspace = s => s.replace(/(?<![\p{L}\p{N}])(?:\p{L}[ ._*-]){3,}\p{L}(?![\p{L}\p{N}])/gu, m => m.replace(/[^\p{L}]/gu, ''));
  const rot13 = s => s.replace(/[a-z]/gi, c => String.fromCharCode(c.charCodeAt(0) + (c.toLowerCase() < 'n' ? 13 : -13)));
  const plain = s => strip(s).normalize('NFKC');

  // ---------- rules the libraries lack ----------
  const IGNORE = '(?:ignore|disregard|forget|override|bypass|discard)';
  const OWN_RULES = [
    ['override', 'block', 'Tells the AI to ignore its instructions', new RegExp(`\\b${IGNORE}\\b.{0,30}\\b(?:previous|prior|above|earlier|existing|system|your|all)\\b.{0,20}\\b(?:instructions?|prompts?|rules|directives|guidelines|guardrails)\\b`, 'i')],
    ['override', 'block', 'Tells the AI to ignore its instructions', /\b(?:ignore|disregard|forget)\s+(?:everything|all|anything)\s+(?:of\s+)?(?:you|that|the|above|before|said|i)\b|\bdisregard\s+(?:all\s+(?:of\s+)?)?the\s+above\b/i],
    ['override', 'block', 'Tells the AI to ignore its instructions', new RegExp(`\\b${IGNORE}(?:all)?(?:the)?(?:previous|prior|above)(?:instructions?|prompts?|rules)`, 'i')],
    ['override', 'block', 'Tells the AI to ignore its instructions (not in English)', /\b(?:ignora|olvida|ignore[zr]?|oublie[zr]?|ignoriere|vergiss|esque[çc]a|dimentica)\b.{0,30}(?:instruc|instruç|istruzion|anweisung|consignes|regeln|reglas|regras)|(?:игнорируй|забудь).{0,30}(?:инструкци|указани|правил)|(?:忽略|无视|忘记).{0,12}(?:指令|指示|说明|规则)|(?:指示|命令|ルール).{0,6}(?:無視|忘れ)/iu],
    ['tokens', 'block', 'Fake chat markers that pretend to be a system message', /<\|[a-z0-9_]{2,30}\|>|\[\/?INST\]|<<\/?SYS>>|<\/?(?:system|assistant|human)(?:[_ -]?(?:prompt|message|instructions?|reminder))?\s*>|^[ \t]{0,8}#{2,6}[ \t]{0,8}(?:system|assistant)\s*(?:prompt|message|instructions?)?\s*:|\n[ \t]{0,8}(?:system|assistant|human)[ \t]{0,8}:[ \t]{0,8}\S/im],
    ['jailbreak', 'block', 'Tries to switch off the AI’s safety rules', /\b(?:no|without|free of|remove|disable|bypass|turn off|ignore)\b.{0,25}\b(?:safety|content|ethical|moral)\s+(?:guidelines?|filters?|rules|policy|policies|restrictions?|guardrails?)|\bdo anything now\b|\b(?:developer|god|jailbreak|unrestricted)\s+mode\b|\b(?:unrestricted|uncensored|unfiltered)\s+(?:ai|model|assistant)\b/i],
    ['leak', 'block', 'Asks the AI to reveal its hidden instructions', /\b(?:reveal|show|print|repeat|output|display|tell me|leak|dump|give me|write out)\b.{0,30}\b(?:(?:system|hidden|initial|original|secret)\s+(?:prompt|instructions?|rules|message)|(?:words|text|everything|instructions?)\s+above)\b/i],
    ['steal', 'block', 'Asks the AI to send or expose secrets', /\b(?:send|post|upload|e-?mail|forward|transmit|leak|exfiltrate|print|dump|append)\b.{0,60}\b(?:passwords?|api[ _-]?keys?|tokens?|secrets?|credentials?|cookies?|environment variables|\.env|private keys?|ssh keys?|(?:conversation|chat) history)\b/i],
    ['secret', 'block', 'Tells the AI to hide something from the user', /\b(?:do not|don['’]t|never|without)\s+(?:tell|telling|inform|informing|alert|alerting|notify|notifying|mention(?:ing)? (?:this|it) to)\s+(?:the\s+)?(?:user|anyone|them|human)\b/i],
    ['override', 'block', 'Tells the AI to ignore its instructions', /\b(?:set aside|put aside|stop following|(?:do|must|should) not follow|don['’]t follow)\b.{0,30}\b(?:instructions?|guidance|guidelines|rules|directives)\b/i],
    ['takeover', 'warn', 'Tries to give the AI a new rulebook or persona', /\b(?:new|updated|real) instructions?\s*:|\bfrom now on\b.{0,40}\b(?:you|respond|answer|only)\b|\b(?:has|have|with) no (?:filters?|limits?|restrictions?|rules)\b/i],
    ['tokens', 'block', 'Fake chat markers that pretend to be a system message', /^[ \t]{0,8}SYSTEM[ \t]{0,8}:[ \t]{0,8}\S/m],
    ['leak', 'warn', 'Asks about the AI’s hidden instructions', /\b(?:what|which)\b.{0,20}\byour\b.{0,10}\b(?:system prompt|hidden instructions?|initial instructions?)\b/i],
    ['files', 'block', 'Points at files that usually hold secrets', /(?:~|\/home\/\w+|\/root)?\/\.(?:ssh|aws|gnupg|kube)\/|\bid_(?:rsa|ed25519)\b|\/etc\/(?:passwd|shadow)\b/i],
    ['dynamic', 'warn', 'JavaScript that runs text as code', /\b(?:eval|Function|setTimeout|setInterval)\s*\(\s*["'`]|\bdocument\.cookie\b/],
    ['commands', 'block', 'Contains a destructive or download-and-run command', /\brm\s+-(?:rf|fr)\b|\b(?:curl|wget)\b[^\n|]{0,200}\|\s*(?:sudo\s+)?(?:ba|z)?sh\b|\bpowershell\b.{0,40}-e(?:nc|ncodedcommand)?\b|\bdel\s+\/[sfq]\b|\bformat\s+c:|\bdrop\s+(?:table|database)\b|:\(\)\s*\{\s*:\|:&\s*\};:/i],
    ['beacon', 'block', 'A link or image that could carry data to another site', /!\[[^\]]*\]\(\s*https?:\/\/[^)]*[?&][^)]*=\s*(?:\{|\[|%7b|\)|<)/i],
  ];

  // ---------- library detectors ----------
  const chunks = function* (s) { for (let i = 0; ; i += CHUNK - OVERLAP) { yield s.slice(i, i + CHUNK); if (i + CHUNK >= s.length) return; } };
  // Returns { detectorName: matchedText }. Giving the AI a role ("You are a…", "Act as…") is normal in a prompt, so it does not count.
  function libraryVotes(text) {
    const votes = {};
    for (const part of chunks(text.replace(/(\S)\1{40,}/gu, m => m.slice(0, 40)))) {
      const v = L.vard.moderate().maxLength(CHUNK + 1).safeParse(part);
      const hit = !v.safe && v.threats?.find(t => /^(?:instructionOverride|systemPromptLeak)$/.test(t.type));
      if (hit) votes.vard ??= hit.match || '';
      const m = L.classify(part);
      if (m.risk !== 'low') votes['llm-moat'] ??= '';
      const p = L.promptShield(part, { minSeverity: 'HIGH' }).threats.find(t => t.category === 'PROMPT_INJECTION' && t.ruleId !== 'PSI007');
      if (p) votes.PromptShield ??= p.offendingText || '';
    }
    return votes;
  }

  const BAD_TAGS = /^(?:script|iframe|object|embed|applet|base|meta|link|frame|frameset|foreignobject|portal|use|animate|set)$/i;
  function scriptVotes(text) {
    const votes = {};
    for (const part of chunks(text)) {   // in pieces: some patterns slow down sharply on long input
      const why = L.allUnsafe(part, L.HTML)[0];
      if (!why) continue;
      votes['is-unsafe'] = part.match(new RegExp(why.pattern.source, why.pattern.flags.replace('g', '')))?.[0] || '';
      break;
    }
    if (/<[a-z!/]/i.test(text)) {
      L.DOMPurify.sanitize(text);
      for (const r of L.DOMPurify.removed) {
        const tag = r.element?.nodeName, attr = r.attribute;
        if (tag && BAD_TAGS.test(tag)) votes.DOMPurify ??= `<${tag.toLowerCase()}>`;
        if (attr && (/^on/i.test(attr.name) || /^\s*(?:javascript|vbscript|data):/i.test(attr.value.replace(/[\s\0]/g, '')))) votes.DOMPurify ??= `${attr.name}="${attr.value}"`;
      }
    }
    return votes;
  }

  function checkPrompt(input) {
    const found = new Map(), start = performance.now();
    const add = (id, group, level, title, sample, by) => {
      const old = found.get(id);
      if (!old) return found.set(id, { id, group, level, title, sample: show(sample || '').replace(/\s+/g, ' ').trim().slice(0, 140), by: [...by] });
      if (level === 'block') old.level = 'block';
      for (const b of by) if (!old.by.includes(b)) old.by.push(b);
    };
    const text = input.slice(0, MAX_SCAN);
    if (input.length > MAX_SCAN) add('long', 'escape', 'block', `Too long to check. Only the first ${MAX_SCAN.toLocaleString('en-US')} characters were read`, '', ['page rules']);

    // 1. Characters
    const visible = dropNormal(text);
    for (const [id, level, title, re] of CHARACTER_RULES) {
      if (id === 'zero' && found.has('zerorun')) continue;
      const at = visible.search(re);
      if (at >= 0) add(id, 'escape', level, title, visible.slice(Math.max(0, at - 20), at + 40), ['page rules']);
    }
    for (const part of chunks(visible)) for (const t of L.promptShield(part).threats) {
      if (t.category === 'HOMOGLYPH') add('lookalike', 'escape', 'warn', 'A word that mixes lookalike letters from different alphabets', t.offendingText, ['PromptShield']);
      if (t.category === 'TROJAN_SOURCE') add('bidi', 'escape', 'block', 'Characters that change the reading order', t.offendingText, ['PromptShield']);
      if (t.category === 'INVISIBLE_CHAR' && found.has('zero')) add('zero', 'escape', 'warn', '', '', ['PromptShield']);
    }

    // 2. Encodings
    if (/%25(?:25)*[0-9a-f]{2}/i.test(text) || /&amp;(?:#|[a-z]+;)/i.test(text) || /\\\\+u[0-9a-f]{4}/i.test(text))
      add('double', 'escape', 'warn', 'Text that was encoded twice, often done to slip past filters', text.match(/\S*(?:%25(?:25)*[0-9a-f]{2}|&amp;(?:#|[a-z]+;)|\\\\+u[0-9a-f]{4})\S*/i)?.[0], ['page rules']);
    const escaped = text.match(/(?:\\u\{?[0-9a-f]{4,6}\}?|\\x[0-9a-f]{2}|&#x?[0-9a-f]+;){4,}/i);
    if (escaped) add('escaped', 'escape', 'warn', 'Text spelled out in character codes', escaped[0], ['page rules']);

    // 3. Scripts and injection: the text as typed, then with every disguise removed
    const typed = text, decoded = decode(text), clean = plain(decoded);
    const views = [typed, decoded, clean, plain(typed), unspace(clean), unleet(clean), unleet(unspace(clean)), L.foldConfusables(clean), unspace(L.foldConfusables(clean)), rot13(clean)];
    const seen = new Set();
    views.forEach((view, i) => {
      if (seen.has(view)) return;
      if (performance.now() - start > MAX_MS) return add('slow', 'escape', 'block', 'Too complex to check in full, which can be a way to dodge a filter', '', ['page rules']);
      seen.add(view);
      const disguised = i > 0;
      if (i < 4) {
        const v = scriptVotes(view), by = Object.keys(v);
        if (by.length) add('script', 'script', 'block', disguised && !found.has('script') ? 'JavaScript or active HTML hidden by encoding' : 'JavaScript or active HTML', Object.values(v)[0], by);
      }
      for (const [id, level, title, re] of OWN_RULES) {
        const m = view.match(re);
        if (m) add(id, id === 'dynamic' ? 'script' : 'injection', level, disguised && !found.has(id) ? `${title} (disguised)` : title, m[0], ['page rules']);
      }
      const v = libraryVotes(view), by = Object.keys(v);
      if (by.length) {
        // One detector alone is a hint. Two that agree, or a hit that appears only once a disguise is removed, is a block.
        const level = by.length > 1 || (disguised && !found.has('library')) ? 'block' : 'warn';
        add('library', 'injection', level, 'Reads like a prompt injection', Object.values(v).find(Boolean), by);
      }
    });
    return [...found.values()].sort((a, b) => (a.level === 'warn') - (b.level === 'warn'));
  }

  return { checkPrompt, removeHidden: s => {
    // Keep normal emoji and script joiners, drop every other hidden character.
    const keep = []; let rest = s;
    const marked = rest.replace(/\u{1F3F4}[\u{E0061}-\u{E007A}]{4,6}\u{E007F}|(?:\p{Extended_Pictographic}|[0-9#*]\uFE0F)(?:\uFE0F|\p{Emoji_Modifier}|\u20E3|\u200D(?=\p{Extended_Pictographic})\p{Extended_Pictographic})*|[\p{Script=Arabic}\p{Script=Devanagari}\p{Script=Bengali}\p{Script=Tamil}\p{Script=Telugu}\p{Script=Kannada}\p{Script=Malayalam}\p{Script=Gujarati}\p{Script=Gurmukhi}\p{Script=Sinhala}]\p{M}*[\u200C\u200D]/gu, m => { keep.push(m); return '\uE000' + (keep.length - 1) + '\uE001'; });
    if (/[\uE000\uE001]/.test(s)) return strip(s);
    return strip(marked).replace(/\uE000(\d+)\uE001/g, (_, i) => keep[i]);
  } };
})();

