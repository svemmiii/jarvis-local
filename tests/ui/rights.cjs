/* Standalone browser regression. npm install --no-save playwright-core@1.65.2
 * Run CHROMIUM_PATH=/path/to/chrome node tests/ui/rights.cjs from the repository.
 * HA's authenticated WebSocket transport is replaced by a deterministic fixture.
 */
const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
const path = require("node:path");
const { chromium } = require("playwright-core");
const assets = path.resolve(__dirname, "../../custom_components/friday_local/www");

async function main() {
  const options = { headless: true, executablePath: process.env.CHROMIUM_PATH || undefined };
  if (process.env.SERVERLESS_CHROMIUM === "1") {
    const browserPackage = await import(require.resolve("@sparticuz/chromium"));
    options.args = browserPackage.default.args;
    options.executablePath = await browserPackage.default.executablePath();
  }
  const browser = await chromium.launch(options);
  try {
    const page = await browser.newPage({ viewport: { width: 1024, height: 768 } });
    page.setDefaultTimeout(7500);
    const pageErrors = [];
    page.on("pageerror", (e) => pageErrors.push(e.message));
    await page.route("http://friday.test/**", async (route) => {
      const file = new URL(route.request().url()).pathname.split("/").pop();
      if (!file)
        return route.fulfill({
          contentType: "text/html",
          body: '<meta charset="utf-8"><style>body{margin:0;background:var(--primary-background-color,#fafafa);color:var(--primary-text-color,#202124);font:16px Roboto,Arial,sans-serif}</style><friday-local-rights></friday-local-rights><script type="module" src="/friday_local_assets/rights.js"></script>',
        });
      if (!["rights.js", "de.json", "en.json"].includes(file)) return route.abort();
      await route.fulfill({
        contentType: file.endsWith(".json") ? "application/json" : "text/javascript",
        body: await fs.readFile(path.join(assets, file)),
      });
    });
    const capture=async(name)=>{
      const folder=process.env.FRIDAY_UI_CAPTURE_DIR;
      if(folder){await fs.mkdir(folder,{recursive:true});await page.screenshot({path:path.join(folder,name+".png")});}
    };
    await page.goto("http://friday.test/");
    const size=Number(process.env.FRIDAY_UI_ROWS||1000);
    await page.evaluate(async (size) => {
      await customElements.whenDefined("friday-local-rights");
      window.messages = [];
      const style = {
        humor: 35,
        length: 40,
        formality: 85,
        initiative: 25,
        formal: true,
        honorific: "sir",
        profile_name: "",
      };
      const rows = Array.from({ length: size }, (_, i) => {
        const domain = i === 11 ? "switch" : i % 2 ? "light" : "sensor";
        return {
          id: domain + ".demo_" + i,
          name: "Fixture " + i,
          aliases: ["Alias " + i],
          device: "Device " + Math.floor(i/2),
          device_id: i < size-2 ? "dev-" + Math.floor(i/2) : "",
          area: i < 200 ? "Flur" : "Küche",
          kind: i % 2 ? "" : "temperature",
          inferred_role: i % 2 ? "" : "temperature",
          assignment: i === 100 ? "conflict" : "assigned",
          custom_room: i === 18 ? "Archive room" : "",
          identity: "fixture-"+i,
          origin: i===18?"manual":"locked",
          read_reason: i===18?"category":"",
          platform: "fixture",
          domain,
          default_control:domain==="light"?"lighting":"",
          function:domain==="light"?"lighting":"",
          needs_review:i===100,
          labels: i % 4 ? "" : "Markiert",
          assist: i % 4 === 0,
          bulk: i !== 100,
          control: i % 2 === 1,
          excluded: false,
          level: 0,
          shared: 0,
          role: "",
          ttl: 30,
        };
      });
      const node = document.querySelector("friday-local-rights");
      node.hass = {
        language: "de",
        callWS: async (msg) => {
          messages.push(structuredClone(msg));
          if (msg.type.endsWith("/personal")&&msg.op==="preview")return {policy:msg.changes,token:"proposed",readable:1,items:[["light.demo_1",0,2,["controls","readable"]]]};
          if(msg.type.endsWith("/personal")&&["style_save","preferences"].includes(msg.op)){
            if(window.failSave)throw {code:"conflict"};
            if(msg.revision!==(window.revision||"demo"))throw {code:"conflict"};
            if(msg.op==="style_save")Object.assign(style,msg.changes);
            else window.memory=msg.changes;
            window.revision=msg.revision+"+";
            return {saved:true,version:window.revision};
          }
          if (msg.type.endsWith("/personal")&&msg.op==="analysis"){
            if(window.failSave)throw {code:"denied"};
            window.analysis=msg.changes;
            return {saved:true};
          }
          if (msg.type.endsWith("/personal")&&msg.op?.startsWith("maintenance_")){
            if(msg.op==="maintenance_save")window.maint=msg.changes;
            return {saved:true};
          }
          if (msg.type.endsWith("/personal")) return {admin:true,owner:true,
            presence_help:{reason:"role",sources:["person.owner","device_tracker.personal_fixture"]},
            maintenance:{
            revision:"once",options:window.maint||{clock:"00:00"},timezone:"Europe/Berlin",
            configured:true,owner:true,start_path:false,phase:"idle",last:{}
          },version:window.revision||"demo",name:"Owner",habit_settings:window.analysis||{},facts:[],jobs:[],settings:window.memory||{memory_read:true,memory_write:true},policy:{everyday:false},users:{owner:"Owner"},groups:{},functions:["on","off"]};
          if (msg.type.endsWith("/list"))
            return {
              items: rows,
              profile: msg.profile || "owner",
              profiles: {owner:"Owner",second:"Private"},
              model_config: {local_model:"TestModel",warm_timeout:30,cold_timeout:45,cold:true},
              style,
              stats: { indexed: size, granted: 0, stored_bytes: 0, model_calls: 0 },
            };
          if (msg.type.endsWith("/diagnosis")) return {stats: {
            version:"0.2.2",
            timing_summary: window.cleared ? null : {
              recorded: 3, lag_limit_ms: 50,
              local: {n:1,p50_ms:250,p95_ms:250,max_ms:250,limit_ms:250,inclusive:false,over:1},
              switch: {n:1,p50_ms:3000,p95_ms:3000,max_ms:3000,limit_ms:3000,inclusive:true,over:0},
              model: {n:1,p50_ms:500.3,p95_ms:500.3,max_ms:500.3},
            },
            diagnostic_trace:window.cleared ? [] : [
              {sequence:1,intent:"measurement",metric:"temperature",scope:"home",candidates:1,result:"local_answer",duration_ms:250,local_ms:250,model_calls:0},
              {sequence:2,intent:"control",scope:"home",candidates:1,result:"local_answer",duration_ms:3000,local_ms:15,model_calls:0},
              {sequence:3,intent:"general",scope:"home",candidates:0,result:"model_answer",duration_ms:500.3,model_calls:1}
            ]
          }};
          if (msg.type.endsWith("/trace")) {
            window.cleared = msg.mode === "clear";
            return {enabled: msg.enabled};
          }
          if (msg.type.endsWith("/style_preview")) return { sample: "Fixture " + msg.style.humor };
          if (msg.type.endsWith("/preview")) {
            const subset =
              ["selected","visible","device"].includes(msg.scope)
                ? rows.filter((r) => msg.ids.includes(r.id))
                : rows;
            return {
              token: "fixture-plan",
              changed: subset.filter((r) => r.bulk).length,
              excluded: subset.filter((r) => !r.bulk).length,
              purposes: msg.purpose ? [msg.purpose] : [],
              sample: subset
                .filter((r) => r.bulk)
                .slice(0, 10)
                .map((r) => r.id),
              mode: msg.mode,
            };
          }
          if (msg.type.endsWith("/commit")) return {};
          throw Error("Unexpected command");
        },
      };
    },size);
    const panel = page.locator("friday-local-rights");
    await panel.getByRole("heading", {name:"Übersicht"}).waitFor();
    assert.equal(await panel.locator(".tabs button").count(),6);
    await panel.getByRole("button",{name:"KI & Sprache",exact:true}).click();
    await panel.getByText("TestModel", {exact:false}).waitFor();
    await panel.locator("summary").first().click();
    await panel.getByText("Normal 30 s · Kaltstart 45 s",{exact:false}).waitFor();
    const auto=panel.getByLabel("Automatische KI-Wartung");
    const reload=panel.getByRole("button",{name:"Modell neu laden",exact:true});
    const saveMaintenance=panel.getByRole("button",{name:"Wartung speichern"});
    assert.equal(await auto.isChecked(),false);
    assert.ok(await reload.isDisabled());
    await auto.check();
    assert.ok(await saveMaintenance.isDisabled());
    await panel.getByLabel("Ich bestätige, dass dieser lokale").check();
    assert.ok(await saveMaintenance.isDisabled());
    await auto.uncheck();
    assert.ok(await saveMaintenance.isDisabled());
    assert.ok(await reload.isDisabled());
    await panel.getByLabel("Nur FRIDAY verwendet diesen Server.").check();
    assert.ok(await saveMaintenance.isEnabled());
    assert.ok(await reload.isDisabled());
    await auto.check();
    assert.equal(await panel.locator("input[type=time]").inputValue(),"00:00");
    assert.ok(await panel.getByLabel("Server nach Inaktivität vollständig beenden").isDisabled());
    await capture("modellsicherheit");
    await saveMaintenance.click();
    await panel.getByRole("dialog").getByRole("button",{name:"Bestätigen"}).click();
    await reload.click();
    await panel.getByRole("dialog").getByRole("button",{name:"Abbrechen"}).click();
    assert.equal(await page.evaluate(()=>messages.filter(m=>m.op==="maintenance_reload").length),0);
    await reload.click();
    await panel.getByRole("dialog").getByRole("button",{name:"Bestätigen"}).click();
    assert.deepEqual(await page.evaluate(()=>messages.find(m=>m.op==="maintenance_reload").changes),{confirm:true});
    assert.deepEqual(await page.evaluate(()=>window.maint),{force:false,exclusive:true,clock:"00:00",stop:false,restart:false,confirm:true,automatic:true});

    await panel.getByRole("button",{name:"Geräte & Zugriff",exact:true}).click();
    await panel.getByRole("heading", { name: "Geräte und Freigaben" }).waitFor();

    await panel.getByRole("button",{name:"Personen & Geräte",exact:true}).click();
    const guidance=panel.locator("section.card").filter({hasText:"Eigene Anwesenheit"});
    await guidance.getByText("person.owner · device_tracker.personal_fixture",{exact:true}).waitFor();
    await guidance.getByText(/Personenbezogene Ortsmessung/).waitFor();
    assert.equal(await guidance.locator("a").getAttribute("href"),"/config/integrations/integration/friday_local");
    assert.equal(await page.evaluate(()=>messages.filter(m=>m.type.endsWith("/commit")).length),0);
    await capture("anwesenheit-hilfe");
    await guidance.getByRole("button",{name:"Geräte & Zugriff",exact:true}).click();
    await panel.getByLabel("Wirksame Rechte für").selectOption("second");
    await page.waitForFunction(()=>messages.some(m=>m.type.endsWith("/list") && m.profile==="second"));
    assert.equal(await panel.getByLabel("Wirksame Rechte für").inputValue(),"second");
    assert.equal(await panel.locator("tbody tr").count(),0);
    await panel.locator(".scroll summary").first().click();
    await panel.getByRole("button",{name:"Geeignete Entitäten zum Lesen freigeben"}).first().click();
    await panel.getByRole("dialog").getByRole("button",{name:"Abbrechen"}).click();
    assert.equal(await page.evaluate(()=>messages.find(m=>m.scope==="device").ids.length),2);
    await panel.getByRole("button",{name:"Entitätenliste",exact:true}).click();
    assert.equal(await panel.locator("tbody tr").count(), 40);
    assert.ok(await panel.getByRole("button", { name: "Änderungen prüfen und speichern", exact: true }).isDisabled());
    await panel.getByRole("button", { name: "Weiter", exact: true }).click();
    assert.equal(await panel.locator("nav span").textContent(), "Seite 2 / "+Math.ceil(size/40));
    await panel.getByText("Weitere Filter und Sortierung",{exact:true}).click();
    await panel.getByLabel("Bereich", { exact: true }).selectOption("Flur");
    await panel.getByLabel("Domain", { exact: true }).selectOption("sensor");
    assert.equal(await panel.locator("article > p").filter({hasText:"Treffer"}).textContent(), "100 Treffer · 0 ausgewählt");
    await panel.getByRole("button", { name: "Alle Treffer auswählen" }).click();
    assert.equal(await panel.locator("article > p").filter({hasText:"Treffer"}).textContent(), "100 Treffer · 100 ausgewählt");
    assert.ok(
      await panel.getByLabel("Aktion für die Auswahl").locator('option[value="control"]').evaluate(el=>el.disabled),
    );
    await panel.getByText("Sammelfreigaben und Entzug",{exact:true}).click();
    await panel.getByRole("button", { name: "Alle angezeigten lesen erlauben" }).click();
    let dialog = panel.getByRole("dialog");
    assert.match(await dialog.innerText(), /99 Änderungen \/ 1 ausgeschlossen/);
    const msg = await page.evaluate(() => messages.at(-1));
    assert.deepEqual([msg.scope, msg.mode, msg.ids.length], ["visible", "read", 100]);
    await dialog.getByRole("button", { name: "Abbrechen" }).click();
    await panel.getByRole("button", { name: "Auswahl leeren" }).click();
    await panel.getByLabel("Freigabequelle", {exact:true}).selectOption("manual");
    assert.equal(await panel.locator("tbody tr").count(),1);
    await panel.getByText(/Diagnose oder Konfiguration/).first().waitFor();
    await panel.getByLabel("Freigabequelle", {exact:true}).selectOption("");
    await panel.getByLabel("Domain", { exact: true }).selectOption("light");
    await panel.getByLabel("Entität suchen").fill("Alias 1");
    await panel.getByLabel("light.demo_1", { exact: true }).check();
    await panel.getByLabel("Aktion für die Auswahl").selectOption("control");
    assert.ok(!(await panel.getByLabel("Frischefrist (Minuten)").isVisible()));
    await panel.getByRole("button", { name: "Änderungen prüfen und speichern", exact: true }).click();
    await panel.getByRole("dialog").getByRole("button",{name:"Bestätigen"}).waitFor();
    assert.equal(await panel.getByRole("dialog").getByRole("checkbox").count(),0);
    await panel.getByRole("dialog").getByRole("button",{name:"Abbrechen"}).click();
    await panel.getByLabel("light.demo_1",{exact:true}).uncheck();
    await panel.getByLabel("Domain", { exact: true }).selectOption("switch");
    await panel.getByLabel("switch.demo_11",{exact:true}).check();
    await panel.getByLabel("Aktion für die Auswahl").selectOption("control");
    await panel.getByRole("button",{name:"Änderungen prüfen und speichern",exact:true}).click();
    assert.ok(!(await panel.getByRole("dialog").isVisible()));
    await panel.getByLabel("Gerätefunktion").selectOption("lighting");
    await panel.getByRole("button", { name: "Änderungen prüfen und speichern", exact: true }).click();
    dialog = panel.getByRole("dialog");
    assert.match(await dialog.innerText(), /Gerätefunktion · Beleuchtung/);
    assert.ok(await dialog.getByRole("button", { name: "Bestätigen" }).isDisabled());
    await dialog.getByRole("checkbox").check();
    await dialog.getByRole("button", { name: "Bestätigen" }).click();
    await panel.getByText("Freigaben gespeichert.", { exact: true }).waitFor();
    assert.equal(await page.evaluate(() => messages.filter((x) => x.type.endsWith("/commit")).length), 1);
    assert.deepEqual(await page.evaluate(() => messages.filter((x) => x.type.endsWith("/list")).map(x=>x.profile||"owner")), ["owner","second","second"]);
    await panel.getByLabel("Aktion für die Auswahl").selectOption("role");
    assert.ok(await panel.getByLabel("Frischefrist (Minuten)").isVisible());
    await panel.getByLabel("Sensorrolle", { exact: true }).selectOption("router");
    assert.equal(await panel.getByLabel("Frischefrist (Minuten)").inputValue(), "5");
    await panel.getByLabel("Sensorrolle", { exact: true }).selectOption("weather");
    assert.equal(await panel.getByLabel("Frischefrist (Minuten)").inputValue(), "60");
    await panel.getByLabel("Frischefrist (Minuten)").fill("0");
    await panel.getByRole("button", { name: "Änderungen prüfen und speichern", exact: true }).click();
    assert.ok(!(await panel.getByRole("dialog").isVisible()));
    assert.equal(
      await page.evaluate(() => messages.filter((x) => x.type.endsWith("/style_preview")).length),
      0,
    );
    await panel.getByRole("button",{name:"Persönlichkeit & Lernen",exact:true}).click();
    const styleSave=panel.getByRole("button",{name:"Stil speichern",exact:true});
    const memorySave=panel.getByRole("button",{name:"Gedächtniseinstellungen speichern",exact:true});
    assert.ok(await styleSave.isVisible() && await styleSave.isDisabled());
    assert.ok(await memorySave.isDisabled());
    await panel.getByText("Lokale Stilvorschau", { exact: true }).click();
    await panel.getByText("Fixture 35", { exact: true }).last().waitFor();
    await panel.getByLabel("Humor", { exact: true }).fill("75");
    await panel.locator("details output").filter({ hasText: "Fixture 75" }).waitFor();
    assert.ok(await styleSave.isEnabled());
    assert.equal(await page.evaluate(()=>messages.filter(x=>x.op==="style_save").length),0);
    await panel.getByLabel("Anrede",{exact:true}).fill("Captain");
    await panel.getByLabel("Name",{exact:true}).fill("Nova");
    await panel.getByLabel("Sie-Anrede",{exact:true}).uncheck();
    await panel.getByLabel("Gespeichertes verwenden",{exact:true}).uncheck();
    await panel.locator(".tabs").getByRole("button",{name:"Übersicht",exact:true}).click();
    await panel.getByRole("dialog").getByText(/Ungespeicherte Änderungen verwerfen/).waitFor();
    await panel.getByRole("dialog").getByRole("button",{name:"Abbrechen",exact:true}).click();
    await page.evaluate(()=>window.failSave=true);
    await styleSave.click();
    await panel.getByText(/Zwischenzeitlich hat sich etwas geändert/).waitFor();
    assert.equal(await panel.getByLabel("Anrede",{exact:true}).inputValue(),"Captain");
    assert.ok(await styleSave.isEnabled() && await memorySave.isEnabled());
    await page.evaluate(()=>window.failSave=false);
    await styleSave.click();
    await panel.getByText("Stil gespeichert.",{exact:true}).waitFor();
    assert.deepEqual(await page.evaluate(()=>messages.filter(x=>x.op==="style_save").at(-1).changes),
      {humor:75,length:40,formality:85,initiative:25,formal:false,honorific:"Captain",profile_name:"Nova"});
    assert.ok(await styleSave.isDisabled() && await memorySave.isEnabled());
    assert.ok(!await panel.getByLabel("Gespeichertes verwenden",{exact:true}).isChecked());
    await panel.getByLabel("Antwortumfang",{exact:true}).fill("95");
    await memorySave.click();
    await panel.getByText("Gedächtniseinstellungen gespeichert.",{exact:true}).waitFor();
    assert.ok(await styleSave.isEnabled() && await memorySave.isDisabled());
    await styleSave.click();
    await panel.getByText("Stil gespeichert.",{exact:true}).waitFor();
    await panel.getByRole("button",{name:"Aktualisieren",exact:true}).click();
    await panel.getByText("Stil gespeichert.",{exact:true}).waitFor({state:"detached"});
    assert.equal(await panel.getByLabel("Antwortumfang",{exact:true}).inputValue(),"95");
    assert.equal(await panel.getByLabel("Name",{exact:true}).inputValue(),"Nova");
    assert.ok(!await panel.getByLabel("Gespeichertes verwenden",{exact:true}).isChecked());
    assert.ok(await styleSave.isDisabled() && await memorySave.isDisabled());
    await page.setViewportSize({ width: 390, height: 844 });
    await styleSave.evaluate(el=>el.scrollIntoView({block:"center"}));
    await capture("stil-mobil");
    assert.ok(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= document.documentElement.clientWidth,
      ),
    );
    await page.evaluate(() => {
      const node = document.querySelector("friday-local-rights");
      node.hass = { ...node.ha, language: "en" };
    });
    await panel.locator(".tabs").getByRole("button",{name:"Devices & access",exact:true}).click();
    await panel.getByRole("heading", { name: "Devices and permissions" }).waitFor();
    if(process.env.FRIDAY_UI_CAPTURE_DIR){
      await page.evaluate(() => {const n=document.querySelector("friday-local-rights");n.hass={...n.ha,language:"de"};});
      await panel.getByRole("heading",{name:"Geräte und Freigaben"}).waitFor();
      await panel.locator("table").first().evaluate(el=>{el.scrollIntoView({block:"start"});window.scrollBy(0,-100);});
      await capture("rechte-mobil");
      await page.evaluate(()=>window.scrollTo(0,0));
      await page.evaluate(() => {
        const n = document.querySelector("friday-local-rights");
        n.showDetails({...n.rows[1], abilities:["on","off","brightness"], parameters:{supported_color_modes:["brightness"]}, features:[], available:true, evidence:"HA"});
      });
      await panel.getByRole("dialog").getByText("Farbmodi", {exact:false}).waitFor();
      await capture("faehigkeiten-mobil");await page.keyboard.press("Escape");
      await page.evaluate(() => {const n=document.querySelector("friday-local-rights");n.hass={...n.ha,language:"en"};});
      await panel.getByRole("heading",{name:"Devices and permissions"}).waitFor();
    }
    await panel.getByText("More filters and sorting",{exact:true}).click();
    await panel.getByLabel("Assignment", {exact:true}).selectOption("conflict");
    await panel.getByLabel("Area", {exact:true}).selectOption("");
    await panel.getByLabel("Domain", {exact:true}).selectOption("");
    await panel.locator("input[type=search]").fill("");
    assert.equal(await panel.locator("tbody tr").count(), 1);
    await panel.getByRole("button",{name:"Fixture 100",exact:true}).click();
    await panel.getByRole("dialog").getByRole("button",{name:"Close",exact:true}).click();
    assert.ok(await panel.locator(".scroll").evaluate(el=>el.scrollWidth>el.clientWidth));
    await panel.getByRole("button",{name:"System & diagnostics",exact:true}).click();
    await panel.locator("details summary").first().click();
    await panel.getByRole("button",{name:"Start one-hour test recording"}).click();
    await panel.getByText(/1 sources.+Answered locally/).waitFor();
    const timing = panel.locator(".timings");
    await panel.getByRole("heading",{name:"Recorded response times"}).waitFor();
    assert.equal(await timing.locator(".card").count(),3);
    assert.equal(await timing.locator(".outside").count(),1);
    assert.match(await timing.locator(".outside").innerText(),/Local processing/);
    await timing.getByText("< 250 ms",{exact:true}).waitFor();
    await panel.getByText(/For fewer than 20 samples/).waitFor();
    await panel.getByText(/additional Home Assistant delay/).waitFor();
    assert.ok(await timing.evaluate(el=>el.scrollWidth<=el.clientWidth));
    const download = page.waitForEvent("download");
    await panel.getByRole("button",{name:"Download diagnostic JSON"}).click();
    const file = await download;
    assert.equal(file.suggestedFilename(),"friday-local-diagnose.json");
    const exported = JSON.parse(await fs.readFile(await file.path(),"utf8"));
    assert.equal(exported.timing_summary.local.p95_ms,250);
    assert.equal(exported.timing_summary.recorded,exported.diagnostic_trace.length);
    assert.equal(exported.timing_summary.lag_ms,undefined);
    await panel.getByRole("button",{name:"Clear test recording"}).click();
    await timing.waitFor({state:"detached"});
    await page.evaluate(() => {const n=document.querySelector("friday-local-rights");n.hass={...n.ha,language:"de"};});
    await panel.getByRole("button",{name:"System & Diagnose",exact:true}).waitFor();
    await panel.locator("details summary").first().click();
    await panel.getByRole("button",{name:"Testaufzeichnung für eine Stunde starten"}).click();
    await panel.getByRole("heading",{name:"Antwortzeiten der Aufzeichnung"}).waitFor();
    await timing.getByText("500,3 ms",{exact:true}).first().waitFor();
    assert.equal(await timing.locator(".outside").count(),1);
    await timing.evaluate(el=>el.scrollIntoView({block:"start"}));
    await capture("antwortzeiten-mobil");
    await page.evaluate(() => {const n=document.querySelector("friday-local-rights");n.hass={...n.ha,language:"en"};});
    await panel.getByRole("button",{name:"System & diagnostics",exact:true}).waitFor();
    await page.emulateMedia({ colorScheme: "dark" });
    await page.evaluate(() => {
      document.body.style.setProperty("--primary-text-color", "#eee");
      document.body.style.setProperty("--card-background-color", "#23262b");
      document.body.style.setProperty("--primary-background-color", "#121418");
      document.body.style.setProperty("--secondary-text-color", "#bac6cf");
    });
    await panel.locator(".tabs").getByRole("button",{name:"Personality & learning"}).click();
    await panel.getByText(/^Existing source corrections/).click();
    await panel.getByRole("button",{name:"Fixture 18 · Archive room"}).click();
    await panel.getByRole("dialog").getByRole("button",{name:"Close",exact:true}).click();
    await panel.locator(".tabs").getByRole("button",{name:"Devices & access"}).click();
    await panel.getByLabel("Review status",{exact:true}).selectOption("true");
    assert.equal(await panel.locator("tbody tr").count(),1);
    await panel.getByLabel("Function",{exact:true}).selectOption("lighting");
    assert.equal(await panel.locator("tbody tr").count(),0);
    await panel.getByLabel("Function",{exact:true}).selectOption("");
    const security = panel.locator(".subnav").getByRole("button", { name: "Automatic device access" });
    await security.focus();
    await security.press("Enter");
    await panel.getByRole("heading", { name: "Automatic device access" }).waitFor();
    assert.equal(await panel.locator("article h1").evaluate(el=>el.getRootNode().activeElement===el),true);
    await capture("access-mobile");
    const homeRead = panel.getByRole("checkbox",{name:"Read household states automatically"});
    assert.equal(await homeRead.isChecked(),false);
    await homeRead.check();
    await panel.getByRole("button",{name:"Review changes"}).click();
    await panel.getByRole("dialog").getByText(/existing and future measurements/).waitFor();
    const rightsDraft=await page.evaluate(()=>window.messages.at(-1).changes);
    assert.equal(rightsDraft.household_read,true);
    assert.equal(rightsDraft.everyday,false);
    await panel.getByRole("button",{name:"Cancel",exact:true}).click();
    await homeRead.uncheck();
    await panel.getByRole("checkbox",{name:"Automatic device access"}).check();
    await panel.getByRole("checkbox",{name:"Include existing devices"}).check();
    await panel.getByRole("button",{name:"Review changes"}).click();
    await panel.getByLabel("Filter preview").selectOption("controls");
    assert.equal(await panel.locator("dialog li").count(),1);
    await panel.getByRole("button",{name:"Cancel",exact:true}).click();
    await panel.locator(".tabs").getByRole("button",{name:"Personality & learning"}).click();
    await panel.getByRole("dialog").getByText(/Discard unsaved/).waitFor();
    await panel.getByRole("button",{name:"Confirm",exact:true}).click();
    await panel.getByRole("button",{name:"Routines",exact:true}).click();
    await capture("analysis-mobile");
    assert.equal(await panel.getByRole("checkbox").count(),4);
    await panel.getByRole("checkbox",{name:"Allow for all eligible accounts · Devices"}).check();
    await panel.getByRole("checkbox",{name:"Enable for my account · Devices"}).check();
    await page.evaluate(()=>window.failSave=true);
    for(const failed of [true,false]){
      await panel.getByRole("button",{name:"Review analysis permissions"}).click();
      await panel.getByRole("button",{name:"Confirm and save",exact:true}).click();
      await panel.getByText(failed?/Invalid input/:/^Saved\.$/).waitFor();
      assert.equal(await panel.getByRole("checkbox",{name:"Enable for my account · Devices"}).isChecked(),true);
      await page.evaluate(()=>window.failSave=false);
    }
    assert.deepEqual(await page.evaluate(()=>window.analysis),{policy:["devices"],personal:["devices"],excluded:[],keep_legacy:false});
    await page.evaluate(async () => {
      window.analysis.can_forget=true;
      window.analysis.rows=[{source:"Hall relay",category:"duration",daytype:"weekday",from:"2026-03-01",until:"2026-03-30",samples:17,median:8,daily:11.5}];
      await document.querySelector("friday-local-rights").refresh();
    });
    await panel.getByText("Median 8 min",{exact:true}).waitFor();
    await panel.getByText(/Mean per valid day 11.5 min/).waitFor();
    await page.evaluate(async () => {
      window.analysis.rows=[];
      await document.querySelector("friday-local-rights").refresh();
    });
    assert.equal(await panel.getByText(/Hall relay/).count(),0);
    await panel.getByRole("button",{name:"Delete my stored routines"}).click();
    await panel.getByRole("dialog").getByText(/including hidden entries/).waitFor();
    await panel.getByRole("button",{name:"Cancel",exact:true}).click();

    await page.evaluate(async () => {
      const node = document.querySelector("friday-local-rights");
      node.hass = {...node.ha, callWS: async m=>{
        if(m.type!=="friday_local/personal") throw Error("Unexpected administrative request");
        return {admin:false,version:"private",name:"Guest account",devices:[{device:"personal-device",identity:"registered",name:"Companion Alpha",primary:true,person:true,kind:"phone",roles:{battery:["Battery"]}}],habit_settings:{opt_in:false,categories:["light"],excluded:[],rows:[]},facts:[{id:"f",type:"note",text:"My own note",modified:1}],job_rights:{timer:true,timer_reason:"choose_target",reminder:false,reminder_reason:"notify_missing"},jobs:[{id:"t",kind:"timer",name:"Meal",status:"paused",remaining:62},{id:"r",kind:"reminder",name:"Parcel",status:"sent",destination:"private",reason:"fallback"}],settings:{memory_read:true,memory_write:true}};
      }};
      await node.refresh();
    });
    assert.equal(await panel.locator(".tabs button").count(),4);
    await panel.locator(".tabs").getByRole("button",{name:"Devices & access",exact:true}).click();
    await panel.getByRole("heading",{name:"Companion Alpha"}).waitFor();
    assert.equal(await panel.getByText(/device_tracker.personal_fixture/).count(),0);
    assert.equal(await panel.getByText("Personal presence",{exact:true}).count(),0);
    if(process.env.FRIDAY_UI_CAPTURE_DIR){
      await page.evaluate(() => {const n=document.querySelector("friday-local-rights");n.hass={...n.ha,language:"de"};});
      await panel.getByRole("heading",{name:"Personen & Geräte"}).waitFor();
      await capture("persoenliche-geraete-mobil");
      await page.evaluate(() => {const n=document.querySelector("friday-local-rights");n.hass={...n.ha,language:"en"};});
      await panel.getByRole("heading",{name:"People & devices"}).waitFor();
    }
    await panel.getByRole("button", {name:"Personality & learning",exact:true}).click();
    await panel.getByRole("button",{name:"Routines",exact:true}).click();
    assert.ok(await panel.getByRole("checkbox",{name:"Enable for my account · Arrival"}).isDisabled());
    await panel.getByRole("button", {name:"Personality & learning",exact:true}).click();
    await panel.getByText("My own note",{exact:true}).waitFor();
    await panel.getByRole("button", {name:"Timers & tasks",exact:true}).click();
    await panel.getByText("Meal",{exact:true}).waitFor();
    await panel.getByText(/Multiple devices match/).waitFor();
    await panel.getByText(/notification action is missing/).waitFor();
    const parcel=panel.locator("section.card").filter({hasText:"Parcel"});
    await parcel.getByText(/Voice was skipped/).waitFor();
    await parcel.getByText(/Private phone/).waitFor();
    assert.equal(await parcel.getByRole("button").count(),0);
    assert.equal(await panel.getByRole("button", {name:"Automatic device access",exact:true}).count(),0);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth));
    assert.deepEqual(pageErrors, []);
    console.log(
      "Passed: Chromium " +
        browser.version() +
        "; "+size+" entities, pagination, filters, aliases, scope/exclusions, permission confirmation, one commit, purpose selection, role freshness defaults, live local style preview, save, conflict, independent drafts and refresh, timing summary, download, clearing, DE/EN and 390px mobile layout.",
    );
  } finally {
    await browser.close();
  }
}
main().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
