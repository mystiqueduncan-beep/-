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
