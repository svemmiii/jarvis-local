/* Render the same synthetic household in two panel versions.
 * FRIDAY_UI_CAPTURE_DIR=./shots node tests/ui/comparison.cjs /path/to/source
 * This fixture makes no connection to a home or external site.
 */
const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
const path = require("node:path");
const { chromium } = require("playwright-core");
const assets = path.resolve(process.argv[2] || ".", "custom_components/friday_local/www");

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
      const folder=process.env.FRIDAY_UI_CAPTURE_DIR||"shots";
      if(folder){await fs.mkdir(folder,{recursive:true});await page.screenshot({path:path.join(folder,name+".png")});}
    };
    await page.goto("http://friday.test/");
    await page.evaluate(async () => {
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
      const rows = Array.from({ length: 1000 }, (_, i) => {
        const domain = i % 2 ? "light" : "sensor";
        return {
          id: domain + ".demo_" + i,
          name: "Fixture " + i,
          aliases: ["Alias " + i],
          device: "Device " + Math.floor(i/2),
          device_id: i < 998 ? "dev-" + Math.floor(i/2) : "",
          area: i < 200 ? "Flur" : "Küche",
          kind: i % 2 ? "" : "temperature",
          inferred_role: i % 2 ? "" : "temperature",
          assignment: i === 100 ? "conflict" : "assigned",
          custom_room: i === 18 ? "Archive room" : "",
          identity: "fixture-"+i,
          platform: "fixture",
          domain,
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
          if (msg.type.endsWith("/personal")) return {admin:true,version:"demo",name:"Owner",facts:[],jobs:[],settings:{memory_read:true,memory_write:true},policy:{everyday:true},users:{owner:"Owner"},groups:{},functions:["on","off"]};
          if (msg.type.endsWith("/list"))
            return {
              items: rows,
              profile: msg.profile || "owner",
              profiles: {owner:"Owner",second:"Private"},
              model_config: {local_model:"TestModel",warm_timeout:30,cold_timeout:45,cold:true},
              style,
              stats: { adoption:"pending",effective_read:715,effective_control:105,readable_devices:335,controllable_devices:89,unregistered_controls:2,indexed:1000, granted: 0, stored_bytes: 0, model_calls: 0 },
            };
          if (msg.type.endsWith("/diagnosis")) return {stats: {version:"0.2.0",diagnostic_trace:[{sequence:1,intent:"measurement",metric:"temperature",scope:"home",candidates:1,result:"local_answer",duration_ms:3,model_calls:0}]}};
          if (msg.type.endsWith("/trace")) return {enabled: msg.enabled};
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
    });
    const panel = page.locator("friday-local-rights");
    await panel.getByRole("heading", {name:"Übersicht"}).waitFor();
    for (const [k,w,h] of [["desktop",1280,920],["mobil",390,844]]){
      await page.setViewportSize({width:w,height:h});
      for (const dark of [false,true]){
        await page.evaluate(dark=>{document.body.style.cssText=dark?"--primary-text-color:#eee;--card-background-color:#23262b;--primary-background-color:#121418;--secondary-text-color:#bac6cf;--secondary-background-color:#1b2129;--divider-color:#4c5868;--primary-color:#119ac5;--text-primary-color:#fff":""},dark);
        await page.evaluate(()=>window.scrollTo(0,0));
        await capture(k+(dark?"-dark":"-light"));
        assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth));
      }
    }
    assert.deepEqual(pageErrors, []);
  } finally {await browser.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
