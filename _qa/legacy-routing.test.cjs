const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const { resolve } = require('node:path');
const root = resolve(__dirname, '..');
const site = 'https://mystiqueduncan-beep.github.io/-/';
const read = file => fs.readFileSync(resolve(root, file), 'utf8');
const redirect = read('assets/legacy-mobile-redirect.js');

test('all six retired URLs preserve bookmarks, section links and unrelated search data', () => {
  for (const [alias, dest, hash, expectedHash] of [
    ['mobile.html','index.html','#profile','#top'],
    ['mobile/index.html','index.html','#career','#career'],
    ['mobile-trend.html','trend.html','#market','#market'],
    ['mobile/trend.html','trend.html','#roadmap','#roadmap'],
    ['mobile-contact.html','contact.html','#top',''],
    ['mobile/contact.html','contact.html','#education','#education'],
  ]) {
    const source = read(alias);
    const target = source.match(/data-destination="([^"]+)"/)?.[1];
    assert.equal(target, (alias.includes('/')?'../':'') + dest, alias);
    assert.ok(source.includes('url=' + target), alias+' no-script target');
    assert.ok(source.includes('href="' + target + '"'), alias+' manual link');
    assert.ok(source.includes('rel="canonical" href="' + site + dest + '"'));
    assert.doesNotMatch(source, /ai-assistant|page-mobile|mobile-home\.bundle/);
    let result;
    vm.runInNewContext(redirect,{
      URL, document:{currentScript:{dataset:{destination:target}}},
      location:{href:site+alias+'?view=mobile&ref=class'+hash,replace:next=>{result=next}},
    });
    assert.equal(result,site+dest+'?ref=class'+expectedHash,alias);
    if (expectedHash) assert.ok(read(dest).includes('id="'+expectedHash.slice(1)+'"'));
  }
});
test('public pages use canonical navigation on every device and the project action meets AA contrast', () => {
  for (const page of ['index.html','trend.html','contact.html']) {
    assert.doesNotMatch(read(page), /src="assets\/view-(?:router|mode-switch)\.js|href="[^"]+\?view=(mobile|desktop|auto)"/);
  }
  const block=read('assets/home-action-buttons.css').match(/\.home-action-pill--project\s*\{[^}]*background:[^}]*\}/)?.[0];
  assert.ok(block);
  const luminance=hex=>[0,2,4].map((s,i)=>{
    const c=parseInt(hex.substring(s,s+2),16)/255;
    return (c<=0.04045 ? c/12.92 : ((c+0.055)/1.055)**2.4)*[0.2126,0.7152,0.0722][i];
  }).reduce((a,b)=>a+b,0);
  const fg=block.match(/\bcolor:\s*#([0-9a-f]{6})/)?.[1];
  const bg=block.match(/background:\s*#([0-9a-f]{6})/)?.[1];
  assert.ok(fg&&bg);
  assert.ok((luminance(fg)+0.05)/(luminance(bg)+0.05)>=4.5);
});
