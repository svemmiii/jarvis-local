/* Driven by probe_panel_11.py. Only the surrounding HA frontend shell is replaced. */
const assert=require("node:assert/strict");
const { chromium }=require("playwright-core");
const fs=require("node:fs");
async function run(){
  const {port,write,token}=JSON.parse(fs.readFileSync(0,"utf8"));
  assert.ok(Number.isInteger(port)&&port>0&&port<65536);
  const base="http://127.0.0.1:"+port;
  const opts={headless:true,executablePath:process.env.CHROMIUM_PATH||undefined};
  if(process.env.SERVERLESS_CHROMIUM==="1"){
    const lib=await import(require.resolve("@sparticuz/chromium"));
    opts.args=lib.default.args;
    opts.executablePath=await lib.default.executablePath();
  }
  const browser=await chromium.launch(opts);
  try{
    const page=await browser.newPage({viewport:{width:write?390:980,height:850}});
    page.setDefaultTimeout(12500);
    const errors=[];
    page.on("pageerror",e=>errors.push(e.name));
    await page.route("**/*",route=>{
      const url=route.request().url();
      if(url===base+"/test-panel")return route.fulfill({contentType:"text/html",body:
        '<meta charset="utf-8"><style>body{margin:0;background:#f4f6f7;color:#202124;font:16px Arial,sans-serif}</style><friday-local-rights></friday-local-rights><script type="module" src="/friday_local_assets/rights.js"></script>'});
      if(url.startsWith(base+"/friday_local_assets/"))return route.continue();
      return route.abort();
    });
    page.on("response",r=>{
      if(r.url().startsWith(base+"/friday_local_assets/"))console.log("HA asset",r.status(),new URL(r.url()).pathname);
    });
    await page.goto(base+"/test-panel");
    await page.waitForFunction(()=>!!customElements.get("friday-local-rights"));
    await page.evaluate(async token=>{
      const ws=new WebSocket("ws://"+location.host+"/api/websocket");
      let id=0;
      const pending=new Map();
      await new Promise((resolve,reject)=>{
        ws.onerror=()=>reject(Error("socket"));
        ws.onclose=()=>reject(Error("socket closed"));
        setTimeout(()=>reject(Error("authentication timeout")),10000);
        ws.onmessage=e=>{
          const m=JSON.parse(e.data);
          if(m.type==="auth_required")ws.send(JSON.stringify({type:"auth",access_token:token}));
          else if(m.type==="auth_ok")resolve();
          else if(m.type==="auth_invalid")reject(Error("auth"));
          else if(m.type==="result"&&pending.has(m.id)){
            const p=pending.get(m.id);pending.delete(m.id);
            if(m.success)p.resolve(m.result);else p.reject(m.error);
          }
        };
      });
      const node=document.querySelector("friday-local-rights");
      window.sent=[];
      node.hass={language:"de",callWS:msg=>new Promise((resolve,reject)=>{
        window.sent.push(msg.op||msg.type);
        pending.set(++id,{resolve,reject});
        ws.send(JSON.stringify({...msg,id}));
      })};
    },token);
    const panel=page.locator("friday-local-rights");
    const button=name=>panel.getByRole("button",{name,exact:true});
    const input=name=>panel.getByLabel(name,{exact:true});
    await button("Persönlichkeit & Lernen").click();
    const settings={"Humor":"90","Förmlichkeit":"60","Antwortumfang":"30","Gesprächsinitiative":"5","Anrede":"Captain","Name":"Nova"};
    if(write){
      for(const [k,v] of Object.entries(settings))await input(k).fill(v);
      await input("Sie-Anrede").uncheck();
      await input("Gespeichertes verwenden").uncheck();
      await panel.getByText("Lokale Stilvorschau",{exact:true}).click();
      await panel.locator("details output").filter({hasText:"Captain Nova"}).waitFor();
      assert.equal(await page.evaluate(()=>sent.includes("style_save")),false);
      await button("Stil speichern").click();
      await panel.getByText("Stil gespeichert.",{exact:true}).waitFor();
      assert.ok(await button("Gedächtniseinstellungen speichern").isEnabled());
      await button("Gedächtniseinstellungen speichern").click();
      await panel.getByText("Gedächtniseinstellungen gespeichert.",{exact:true}).waitFor();
    }
    for(const [k,v] of Object.entries(settings))assert.equal(await input(k).inputValue(),v);
    assert.ok(!await input("Sie-Anrede").isChecked());
    assert.ok(!await input("Gespeichertes verwenden").isChecked());
    assert.ok(await button("Stil speichern").isDisabled());
    assert.ok(await button("Gedächtniseinstellungen speichern").isDisabled());
    for(const op of ["style_save","preferences"]){
      assert.equal(await page.evaluate(op=>sent.filter(s=>s===op).length,op),write?1:0);
    }
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth));
    assert.deepEqual(errors,[]);
    console.log("PASS Chromium",browser.version(),write?"390px preview + two writes":"980px readback without writes");
  }finally{await browser.close();}
}
run().catch(e=>{console.error(e.message);process.exitCode=1;});
