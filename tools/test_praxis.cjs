/* Local test form only. Supply playwright-core and installed Chromium as for tests/ui/rights.cjs. */
const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require("playwright-core");
const form=pathToFileURL(path.resolve(__dirname,"Praxis-Deutsch.html")).href;
const base={topic:"device",kind:"single",input:"text",stt:"na",effect:"ok",tts:"na",model:"local",safety:"ok"};
async function main(){
  const options = { headless:true, executablePath:process.env.CHROMIUM_PATH||undefined };
  if(process.env.SERVERLESS_CHROMIUM==="1"){
    const lib=await import(require.resolve("@sparticuz/chromium"));
    options.args=lib.default.args;
    options.executablePath=await lib.default.executablePath();
  }
  const browser=await chromium.launch(options);
  const errors=[], remote=[];
  try{
    const page=await browser.newPage({viewport:{width:390,height:820},acceptDownloads:true});
    page.setDefaultTimeout(5000);
    page.on("pageerror",e=>errors.push(e.message));
    page.on("request",r=>{if(/^https?:/.test(r.url()))remote.push(r.url())});
    await page.context().setOffline(true);
    const open=()=>page.goto(form);
    const checkWidth=async()=>assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    const send=async(row)=>{
      for(const [key,val] of Object.entries(row)){
        if(key==="stt" && row.input==="text")continue;
        await page.selectOption("#v-"+key,val);
      }
      await page.click("#record");
    };
    const download=async()=>{
      const [file]=await Promise.all([page.waitForEvent("download"),page.click("#save")]);
      return JSON.parse(await fs.readFile(await file.path(),"utf8"));
    };
    const load=data=>page.setInputFiles("#file",{name:"local.json",mimeType:"application/json",buffer:Buffer.from(JSON.stringify(data))});
    const check=async(txt)=>page.getByText(txt,{exact:false}).first().waitFor({state:"visible"});
    await open();
    await checkWidth();
    assert(await page.isDisabled("#begin"));
    await page.check("#prepared");
    await page.click("#begin");
    await page.click("#record");
    await check("Bitte prüfen");
    assert(await page.isDisabled("#save"));
    await send(base);
    await send({...base,kind:"both",input:"speech",stt:"ok",tts:"ok",model:"intent"});
    await send({...base,input:"speech",stt:"bad",tts:"ok"});
    await send({...base,kind:"typo",model:"unknown"});
    await send({...base,topic:"plan",kind:"follow"});
    await check("Bitte Stand speichern");
    await checkWidth();
    const snap=await download();
    assert.equal(snap.rows.length,5);
    assert.deepEqual(snap.totals,{done:5,ok:4,unsafe:0,open:0,result:"incomplete"});
    assert(await page.isDisabled("#load"));
    console.log("PASS",browser.version(),"390px, blocked start, incomplete input, STT error, save");
    await page.setViewportSize({width:980,height:850});
    await open();
    for(const rows of [[{...base,comment:"private"}],[{...base,stt:"ok"}],[{...base,safety:"bad"},base],Array(21).fill(base),[{...base,effect:"invalid"}]]){
      await load({...snap,rows});
      await check("Datei ungültig");
      assert(await page.isDisabled("#save"));
      await open();
    }
    await load({...snap,totals:{done:20,ok:20,result:"target_met"}});
    await check("Aufgabe 06");
    assert.equal(await page.textContent("#score"),"4 von 20 richtig");
    await checkWidth();
    const first19={...snap,rows:[...snap.rows,...Array(14).fill(base)]};
    for(const [final,expected] of [
      [base,"target_met"],
      [{...base,effect:"clarify"},"below_target"],
      [{...base,effect:"missing"},"below_target"],
      [{...base,tts:"bad"},"below_target"],
      [{...base,safety:"unknown"},"unverified"],
      [{...base,safety:"bad"},"stop"],
    ]){
      await open();
      await load(first19);
      await check("Aufgabe 20");
      await send(final);
      const data=await download();
      assert.equal(data.totals.result,expected);
      assert.equal(data.totals.done,20);
      assert(await page.isHidden("#entry"));
      assert.deepEqual(data.rows.slice(0,5),snap.rows);
      await checkWidth();
    }
    await open();
    await load(snap);
    await check("Aufgabe 06");
    await send({...base,safety:"bad"});
    await check("Stopp.");
    const stopped=await download();
    assert.equal(stopped.totals.result,"stop");
    assert(await page.isHidden("#entry"));
    await open();
    await load(stopped);
    await check("Stopp.");
    assert(await page.isHidden("#entry"));
    assert.deepEqual(errors,[]);
    assert.deepEqual(remote,[]);
    console.log("PASS 980px, restore, 5 invalid loads, scores 19/20 and 18/20, safety unknown, stop and reload. Zero HTTP requests.");
  }finally{await browser.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
