// Run against an isolated preview_server.py with synthetic credentials.
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {createRequire} from 'node:module';
const {chromium}=createRequire(import.meta.url)(process.env.PLAYWRIGHT_MODULE||'playwright');
const base=process.env.NEST_URL;
assert.equal(new URL(base).hostname,'127.0.0.1');
const creds=JSON.parse(await readFile(process.env.NEST_TEST_DATA_DIR+'/credentials.json'));
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_EXECUTABLE});
try {
  for (const width of [1100,390]) {
    const context=await browser.newContext({viewport:{width,height:840}});
    context.setDefaultTimeout(10000);
    const login=await context.request.post(base+'/api/session',{headers:{Authorization:'Bearer '+creds.browser_token}});
    assert.equal(login.status(),200);
    const page=await context.newPage();
    await page.goto(base);
    await page.getByRole('button',{name:'领养宝宝'}).click();
    await page.getByLabel('定制模样').check();
    await page.getByLabel('体型',{exact:true}).selectOption('sphynx');
    await page.getByLabel('肤色',{exact:true}).selectOption('custom');
    await page.getByLabel('颜色描述').fill('雾蓝');
    await page.getByLabel('宠物自身左眼').selectOption('purple');
    await page.getByLabel('宠物自身右眼').selectOption('amber');
    await page.getByLabel('配饰',{exact:true}).selectOption('custom');
    await page.getByLabel('配饰描述').fill('小帆船吊坠');
    assert.match(await page.locator('#appearancePreview').innerText(),/斯芬克斯.*雾蓝.*紫色.*琥珀.*小帆船/);
    await page.locator('#petName').fill('测试宝宝');
    const reply=page.waitForResponse(r=>r.url()===base+'/api/adoptions' && r.request().method()==='POST');
    await page.getByRole('button',{name:'接回家',exact:true}).click();
    const response=await reply;
    assert.equal(response.status(),200);
    const result=await response.json();
    assert.equal(result.status,'preparing');
    assert.equal(result.pet.appearance.eyes_left,'purple');
    assert.equal(result.pet.appearance.color_description,'雾蓝');
    await page.locator('#adoptDialog').waitFor({state:'hidden'});
    await page.getByRole('button',{name:'领养宝宝'}).click();
    await page.locator('#kind').selectOption('egg');
    assert.equal(await page.getByLabel('定制模样').isVisible(),false);
    await context.close();
    console.log('Passed browser adoption at width',width);
  }
} finally {await browser.close();}
