/* Native Home Assistant panel. All permission previews and commits are checked server-side. */
const facets = ["area", "function", "rights", "needs_review", "device", "platform", "domain", "kind", "origin", "labels", "assist", "assignment"];
const element = (tag, text) => {
  const instance = document.createElement(tag);
  if (text !== undefined) instance.textContent = text;
  return instance;
};
function button(label, action) {
  const b = element("button", label);
  b.type = "button";
  b.onclick = action;
  return b;
}
function field(parent, label, input) {
  const container = element("label");
  input.setAttribute("aria-label", label);
  container.append(element("span", label), input);
  parent.append(container);
  return container;
}
function select(options) {
  const control = element("select");
  for (const [value, label] of options) control.add(new Option(label, value));
  return control;
}
function toggle(parent, label, value, note="") {
  const box=element("input");
  box.type="checkbox";
  box.checked=!!value;
  const line=field(parent,label,box);
  line.className="choice";
  if(note) line.append(element("small",note));
  return box;
}
function showTimings(parent, stats, t, lang) {
  parent.replaceChildren();
  const summary = stats.timing_summary;
  if (!summary?.recorded) return;
  const format = new Intl.NumberFormat(lang, {maximumFractionDigits: 3});
  const ms = value => format.format(value) + " ms";
  const cards = element("div");
  cards.className = "timings";
  let small = false;
  for (const key of ["local", "switch", "model"]) {
    const row = summary[key];
    if (!row?.n) continue;
    small ||= row.n < 20;
    const card = element("div");
    card.className = "card";
    card.append(element("strong", t["timing_" + key]), element("small", t.timing_measurements + " · " + row.n));
    const list = element("dl");
    const add = (label, value) => list.append(element("dt", label), element("dd", value));
    add("p50", ms(row.p50_ms));
    add("p95", ms(row.p95_ms));
    add(t.timing_max, ms(row.max_ms));
    card.append(list);
    if (row.limit_ms != null) {
      add(t.timing_target, (row.inclusive ? "≤ " : "< ") + ms(row.limit_ms));
      add(t.timing_over, row.over + " / " + row.n);
      if (row.inclusive ? row.p95_ms > row.limit_ms : row.p95_ms >= row.limit_ms) {
        card.append(element("strong", t.timing_above));
        card.classList.add("outside");
      }
    }
    cards.append(card);
  }
  if (!cards.childElementCount) return;
  parent.append(element("h2", t.timing_title), cards, element("p", t.timing_source));
  if (small) parent.append(element("small", t.timing_small));
  parent.append(element("p", t.timing_lag.replace("{limit}", format.format(summary.lag_limit_ms))));
}
const css = `
:host{display:block;min-width:0;max-width:100%;overflow-x:hidden;color:var(--primary-text-color);font:inherit}
summary{cursor:pointer;overflow-wrap:anywhere;min-height:32px}.device-row{display:flex;gap:8px;align-items:center;flex-wrap:wrap;padding:4px 0}.device-row small{overflow-wrap:anywhere}main{max-width:1180px;margin:auto;padding:16px;box-sizing:border-box}
h1{font-size:1.55rem;margin:0 0 16px}
section,nav{display:flex;align-items:end;gap:8px;flex-wrap:wrap;margin:12px 0}
label{display:grid;gap:3px;font-size:.88rem;max-width:100%}
[hidden]{display:none!important}
input,select,button{box-sizing:border-box;max-width:100%;font:inherit;color:inherit;background:var(--card-background-color,#fff);border:1px solid var(--divider-color,#999);border-radius:5px;padding:7px}
button{cursor:pointer}button:disabled{opacity:.55;cursor:default}
input[type=search]{width:min(360px,78vw)}
input[type=checkbox]{accent-color:var(--primary-color)}
.scroll{overflow-x:auto;max-width:100%;overscroll-behavior-x:contain}.scroll:focus{outline:2px solid var(--primary-color)} details{margin:12px 0} pre{white-space:pre-wrap;overflow-wrap:anywhere} @media(max-width:600px){main{padding:10px} td,th{padding:5px}.scroll table{min-width:640px} nav{align-items:center}}table{border-collapse:collapse;width:100%;font-size:.9rem}
td,th{text-align:start;padding:7px;border-bottom:1px solid var(--divider-color,#ddd)}
small{display:block;color:var(--secondary-text-color)}
dialog{max-width:min(540px,85vw);overflow-wrap:anywhere;color:inherit;background:var(--card-background-color,#fff)}
output{display:block;min-height:1.2em}
* {box-sizing:border-box}
main{max-width:1120px;padding:clamp(12px,3vw,32px);overflow-wrap:anywhere}
header{display:flex;align-items:center;gap:14px;flex-wrap:wrap}
header strong{flex:1;font-size:1.3rem;letter-spacing:.03em}
header span,small{color:var(--secondary-text-color,#637181)}
article{border:1px solid var(--divider-color,#d7e1e4);padding:clamp(12px,2.4vw,25px);background:var(--ha-card-background,var(--card-background-color,#fff));border-radius:var(--ha-card-border-radius,16px)}
article h1{font-size:1.32rem;line-height:1.4;margin-bottom:16px}
.tabs{align-items:stretch;margin:20px 0 0}
.tabs button{background:transparent;border-color:transparent;text-align:start}
button:hover,a:hover{color:var(--primary-color)}
button[aria-current=page],button[aria-pressed=true]{background:var(--primary-color,#007aa0);color:var(--text-primary-color,#fff)}
button,input,select{min-height:40px;padding:8px 12px;border-radius:10px}
button,input,select,label,section,div,article{min-width:0}
input[type=checkbox]{min-height:20px;width:20px;height:20px}
summary,button{cursor:pointer}
summary{padding-block:10px;font-weight:500}
a{display:block;color:var(--primary-color,#03799f);margin:18px 0 0}
:focus-visible{outline:2px solid var(--primary-color,#007aa0);outline-offset:3px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(150px,100%),1fr));gap:10px}
.cards div,.card{border-radius:12px;padding:14px;background:var(--secondary-background-color,color-mix(in srgb,var(--card-background-color,#fff) 93%,var(--primary-color,#007aa0)))}
.cards strong{display:block;font-size:1.24rem;margin-top:8px}
.timings{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(250px,100%),1fr));gap:10px}
.timings dl{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:6px 12px;font-size:.92rem;margin:14px 0}
.timings dd{margin:0;text-align:end;font-variant-numeric:tabular-nums}
.timings small{margin-top:5px}
.timings .outside{box-shadow:inset 4px 0 0 var(--warning-color,#d88700)}
dialog p{white-space:pre-line;line-height:1.55}
dialog{border:1px solid var(--divider-color);border-radius:16px;padding:20px}
dialog button+button{margin-inline-start:8px}
.card span,.card small{flex:1 1 11rem}
.choice{display:grid;grid-template-columns:24px minmax(0,1fr);align-items:center;gap:4px 10px;margin:12px 0}
.choice input{grid-area:1/1;margin:0}.choice span{font-weight:550;font-size:1rem}
.choice small{grid-column:2;line-height:1.45;font-size:.88rem}
.choice:has(:disabled) span{color:var(--secondary-text-color,#637181)}
.subnav{border-bottom:1px solid var(--divider-color,#d7e1e4);padding-bottom:14px;align-items:stretch}
.subnav button{font-size:.92rem}
[role=status]:not(:empty){margin:12px 0;border-inline-start:3px solid var(--primary-color,#007aa0);padding:8px 12px}
.style-controls{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(204px,100%),1fr));gap:16px;align-items:center}
.style-controls label:has(input[type=range]){grid-template-columns:1fr auto;align-items:center}
.style-controls input[type=range]{grid-area:2/1/3/3;width:100%;margin:0;padding:0;accent-color:var(--primary-color,#007aa0)}
.style-controls label>span:last-child{font-variant-numeric:tabular-nums;font-weight:600}
.save-row{align-items:center;margin:14px 0 22px}
.save-row output{font-size:.92rem;min-height:0}
.save-row button:enabled{color:var(--text-primary-color,#fff);background:var(--primary-color,#007aa0);border-color:transparent}
h2{font-size:1.14rem;margin:20px 0 8px}article p{line-height:1.45}
dialog{max-height:88vh;overflow-y:auto} .choice+.choice{margin-top:16px}
article>small{line-height:1.5}button{overflow-wrap:anywhere}
dialog ol{padding-inline-start:23px}
@media(max-width:600px){.subnav{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}.tabs{display:grid;grid-template-columns:1fr 1fr;gap:3px}.tabs button{font-size:.87rem}.cards{grid-template-columns:repeat(2,minmax(0,1fr))}section label{flex:1 1 125px}.scroll details{max-width:100%}.device-row{flex-wrap:wrap}.device-row button{white-space:normal;overflow-wrap:anywhere}dialog{width:93vw}input[type=search]{width:100%}}
`;
class FridayRights extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this.grouped = true;
    this.openGroups = new Set();
    this.selected = new Set();
    this.rows = [];
    this.filters = {};
    this.search = "";
    this.sort = "name";
    this.ascending = true;
    this.page = 0;
    this.loadId = 0;
    this.drafts = new Set();
    this.onLeave=e=>{if(this.draft){e.preventDefault();e.returnValue=true;}};
  }
  connectedCallback(){window.addEventListener("beforeunload",this.onLeave);}
  disconnectedCallback(){clearTimeout(this.maintenanceTimer);window.removeEventListener("beforeunload",this.onLeave);}
  navigate(action) {
    if(this.saving)return;
    if(this.draft) this.confirm(this.t.discard,action);
    else action();
  }
  go(id) {
    this.navigate(()=>{this.tab=id;this.build();this.shadowRoot.querySelector("h1")?.focus();});
  }
  watch(form) {
    const changed=()=>{this.drafts.add(form);this.live.textContent=this.t.dirty;};
    form.addEventListener("input",changed);
    form.addEventListener("change",changed);
    return changed;
  }
  get draft(){return this.drafts.size>0;}
  // Keep the other editors on the page intact. Only advance the revision
  // returned for the acknowledged write, never replay a stale draft.
  inlineEditor(form,op,label,baseline,read,accept,success){
    const t=this.t,bar=element("section"),note=element("output");
    bar.className="save-row";
    note.setAttribute("role","status");
    let original={...baseline};
    const sync=()=>{
      const values=read();
      const changed=Object.keys(values).some(key=>values[key]!==original[key]);
      if(changed)this.drafts.add(form);
      else this.drafts.delete(form);
      save.disabled=!changed;
      note.textContent=changed?t.dirty:"";
      this.live.textContent=this.draft?t.dirty:"";
    };
    const save=button(label,async()=>{
      if(this.saving||save.disabled)return;
      const changes={...read()},view=this.personal;
      this.saving=true;
      save.disabled=true;
      form.inert=true;
      note.textContent=t.saving;
      try{
        const result=await this.call("personal",{op,revision:view.version,changes});
        if(!form.isConnected||view!==this.personal)return;
        if(!result?.saved||!result.version)throw Error();
        view.version=result.version;
        original=changes;
        accept(changes);
        this.drafts.delete(form);
        note.textContent=success;
        this.live.textContent=this.draft?t.dirty:"";
      }catch(e){
        save.disabled=false;
        note.textContent=e?.code==="conflict"?t.stale_view:e?.code==="denied"?t.validation:t.save_error;
      }finally{
        this.saving=false;
        form.inert=false;
      }
    });
    save.disabled=true;
    bar.append(save,note);
    form.append(bar);
    form.addEventListener("input",sync);
    form.addEventListener("change",sync);
  }
  set hass(value) {
    this.ha = value;
    const lang = (value.language || value.locale?.language || "de").startsWith("de") ? "de" : "en";
    if (lang !== this.lang) {
      this.lang = lang;
      this.init(lang);
    }
  }
  async init(lang) {
    try {
      const result = await fetch("/friday_local_assets/" + lang + ".json");
      if (!result.ok) throw Error();
      const translations = await result.json();
      if (lang !== this.lang) return;
      this.t = translations;
      await this.refresh();
    } catch {
      const message = this.t?.error || (lang === "de" ? "Laden fehlgeschlagen." : "Loading failed.");
      this.shadowRoot.replaceChildren(
        element("p", message),
        button(lang === "de" ? "Erneut versuchen" : "Retry", () => this.init(this.lang)),
      );
    }
  }
  call(command, args = {}) {
    return this.ha.callWS({ type: "friday_local/" + command, ...args });
  }
  async refresh() {
    const id = ++this.loadId;
    const personal=await this.call("personal");
    if (this.loadId!==id) return;
    this.personal=personal;
    if(!personal.admin){
      this.rows=[];this.stats={};this.profile=null;this.profiles={};this.selected.clear();
      this.modelConfig=null;this.styleDefaults=null;this.identities=new Map();this.build();return;
    }
    const data = await this.call("list",this.profile ? {profile:this.profile} : {});
    if (this.loadId !== id) return;
    this.profiles=data.profiles;
    this.profile=data.profiles?.[data.profile] ? data.profile : null;
    this.modelConfig=data.model_config;
    this.rows = data.items;
    this.stats = data.stats;
    this.styleDefaults = data.style;
    this.traceEnabled = !!data.trace_enabled;
    this.roles = data.roles || [];
    const available=new Map(this.rows.map(r=>[r.id,r.identity]));
    this.selected=new Set([...this.selected].filter(id=>available.has(id)&&available.get(id)===this.identities?.get(id)));
    this.identities=available;
    this.build();
  }
  shell() {
    const t=this.t, data=this.personal;
    const frame=element("main");
    this.shadowRoot.replaceChildren(element("style",css),frame);
    this.drafts.clear();
    const top=element("header");
    top.append(element("strong","FRIDAY Local"),element("span",data.name || "Home Assistant"),
      button(t.refresh,()=>this.navigate(()=>this.refresh().catch(e=>this.problem(e)))));
    const menu=element("nav");
    menu.className="tabs";
    menu.setAttribute("aria-label",t.navigation);
    const tabs={
      overview:["overview"],
      catalog:data.admin?["catalog","security","people","families"]:["people"],
      memory:["memory","habits"],
      ...(data.admin?{ai:["ai"]}:{}),
      jobs:["jobs"],
      ...(data.admin?{advanced:["advanced"]}:{}),
    };
    const selected=Object.keys(tabs).find(id=>tabs[id].includes(this.tab)) || "overview";
    if(!tabs[selected].includes(this.tab))this.tab=tabs[selected][0];
    for(const [id,pages] of Object.entries(tabs)){
      const b=button(t["tab_"+id],()=>this.go(pages[0]));
      if(id===selected)b.setAttribute("aria-current","page");
      menu.append(b);
    }
    const body=element("article");
    body.append(element("h1",this.tab==="catalog"?t.title:this.tab==="memory"?t.memories:t["tab_"+this.tab]));
    body.firstChild.tabIndex=-1;
    if(tabs[selected].length>1) {
      const nav=element("nav");nav.className="subnav";
      nav.setAttribute("aria-label",t["tab_"+selected]);
      for(const id of tabs[selected]){
        const b=button(id==="catalog"?t.inventory:id==="memory"?t.memories:t["tab_"+id],()=>this.go(id));
        b.setAttribute("aria-pressed",String(this.tab===id));nav.append(b);
      }
      body.append(nav);
    }
    this.live=element("output");
    this.live.setAttribute("role","status");
    frame.append(top,menu,this.live,body);
    return body;
  }
  problem(e) {
    const key=e?.code;
    this.live.textContent=(["conflict","targets_changed"].includes(key)?this.t.stale_view:
      this.t["maint_"+key]|| (key==="denied"?this.t.validation:key==="habits_off"?this.t.require_admin:this.t.error))
      +(this.draft?" "+this.t.dirty:"");
  }
  async change(op,args={},form=null,discard=false) {
    if(this.saving)return;
    if(!discard && [...this.drafts].some(other=>other!==form)){
      this.confirm(this.t.other_drafts,()=>this.change(op,args,form,true));
      return;
    }
    const page=this.shadowRoot.querySelector("main");
    this.saving=true;
    page.inert=true;
    let saved=false;
    try {
      await this.call("personal",{op,revision:this.personal.version,...args});
      saved=true;
      if(op.startsWith("maintenance_"))await this.refreshMaintenance();
      else await this.refresh();
      this.live.textContent=this.t.personal_saved;
    } catch(e) {
      if(saved)this.live.textContent=this.t.save_reload_error;
      else this.problem(e);
    } finally {this.saving=false;page.inert=false;}
  }
  confirm(text,action,label=this.t.confirm) {
    const dialog=element("dialog");
    dialog.append(element("p",text),button(this.t.cancel,()=>dialog.close()),button(label,()=>{dialog.close();action();}));
    this.shadowRoot.append(dialog);
    dialog.onclose=()=>dialog.remove();
    dialog.showModal();
  }
  settingsLink(main) {
    const link=element("a",this.t.ha_settings);
    link.href="/config/integrations/integration/friday_local";
    link.onclick=(e)=>{if(this.draft){e.preventDefault();this.navigate(()=>location.assign(link.href));}};
    main.append(link);
  }
  landing(main) {
    const t=this.t,d=this.personal;
    main.append(element("p",t.welcome+" "+(d.name||"Home Assistant")));
    const cards=element("div");
    cards.className="cards";
    const stats=d.admin?[[t.stat_effective_read,this.stats.effective_read],[t.stat_effective_control,this.stats.effective_control],[t.readable_devices,this.stats.readable_devices],[t.controllable_devices,this.stats.controllable_devices],[t.unregistered_controls,this.stats.unregistered_controls],[t.sensors,this.rows.filter(r=>r.effective&&r.domain==="sensor").length],[t.tab_ai,t["status_"+this.stats.model_state]||this.stats.model_state||t.model_off]]:[];
    stats.push([t.fact_total,d.facts.length],[t.tab_jobs,d.jobs.filter(j=>["active","paused","waiting","arrival"].includes(j.status)).length]);
    for (const [label,value] of stats) {
      const card=element("div");
      card.append(element("small",label),element("strong",String(value??"–")));
      cards.append(card);
    }
    const task=(label,note,target)=>{
      const row=element("section");row.className="card";
      row.append(element("span",note),button(label,()=>this.go(target)));main.append(row);
    };
    if(d.admin){
      if(this.profile && this.profiles?.[this.profile] && this.profiles[this.profile]!==d.name)main.append(element("p",t.view_profile+" · "+this.profiles[this.profile]));
      if(this.stats.adoption==="pending")task(t.adopt_existing,t.adoption_pending+" · "+t.one_review,"security");
      else main.append(element("p",d.policy.everyday?t.policy_on:t.policy_off));
      if(this.stats.index_over_limit)task(t.tab_advanced,t.indexlimit,"advanced");
      if(this.stats.invalid_grants)task(t.inventory,t.review+" · "+this.stats.invalid_grants,"catalog");
      if(d.device_approvals?.length)task(t.tab_people,t.pending_request,"people");
      if(this.stats.model_state==="offline")task(t.tab_ai,t.status_offline,"ai");
    }
    if(d.device_issues?.length||d.devices?.some(r=>!r.kind)){
      task(t.tab_people,t.device_review,"people");
    }
    main.append(cards);
  }
  memoryView(main) {
    const t=this.t,d=this.personal;
    if(d.admin && this.styleDefaults)this.styleSection(main);
    main.append(element("h2",t.memory_title),element("p",t.memory_hint));
    const prefs=element("div");
    const read=toggle(prefs,t.memory_read,d.settings.memory_read,t.use_memory);
    const write=toggle(prefs,t.memory_write,d.settings.memory_write,t.use_notes);
    this.inlineEditor(prefs,"preferences",t.save_memory,d.settings,
      ()=>({memory_read:read.checked,memory_write:write.checked}),
      changes=>Object.assign(d.settings,changes),t.memory_saved);
    main.append(prefs);
    if(!d.facts.length)main.append(element("p",t.empty_memory));
    for (const row of d.facts) {
      const box=element("section");
      box.className="card";
      const text=element("input");
      text.maxLength=500;
      text.value=row.text.split(" → ")[0];
      text.disabled=!row.text||row.type==="short";
      field(box,t["fact_"+row.type]||t.tab_memory,text);
      this.watch(box);
      box.append(element("small",row.text||t.review));
      if(!text.disabled)box.append(button(t.save,()=>this.confirm(text.value,()=>this.change("edit",{key:row.id,value:text.value},box))));
      box.append(button(t.erase,()=>this.confirm(t.erase_confirm,()=>this.change("forget",{key:row.id},box))));
      main.append(box);
    }
    if(d.admin){
      const inherited=(this.rows||[]).filter(r=>r.custom_alias||r.custom_room||r.role);
      if(inherited.length){
        const group=element("details");group.append(element("summary",t.configured_mappings+" ("+inherited.length+")"),element("p",t.mapping_scope));
        const list=element("div");let count=0;
        const more=button(t.mapping_more,()=>draw());
        const draw=()=>{for(const r of inherited.slice(count,count+25))list.append(button([r.name,r.custom_alias,r.custom_room,r.role?this.roleName(r.role):""].filter(Boolean).join(" · "),()=>this.navigate(()=>this.showDetails(r))));count+=25;more.hidden=count>=inherited.length;};
        draw();group.append(list,more);main.append(group);
      }
      this.settingsLink(main);
    }
  }
  jobsView(main) {
    const d=this.personal,t=this.t;
    main.append(element("p",t.jobs_hint));
    if(d.job_rights){
      for(const kind of ["timer","reminder"]){
        const access=d.job_rights[kind]?t.create_allowed:t.create_denied;
        const reason=d.job_rights[kind+"_reason"];
        const route=t["route_"+reason]||t[reason]||t.route_no_destination;
        const info=element("section");info.className="card";
        info.append(element("strong",t["job_"+kind]+" · "+access),element("span",route));
        main.append(info);
      }
    }
    if(!d.jobs.length)main.append(element("p",t.no_tasks));
    for (const row of d.jobs) {
      const group=element("section");
      group.className="card";
      const remaining=row.remaining==null?"":Math.floor(row.remaining/60)+" min "+row.remaining%60+" s";
      const date=row.due?new Date(row.due*1000).toLocaleString(this.lang):"";
      group.append(element("strong",row.name||t["job_"+row.kind]||row.kind),element("span",[t["job_"+row.status]||row.status,t["feat_"+row.action],date,remaining,t["dest_"+row.destination]].filter(Boolean).join(" · ")));
      if(row.origin)group.append(element("small",t["origin_"+row.origin]));
      if(row.overdue)group.append(element("small",t.job_overdue));
      if(row.reason&&t["route_"+row.reason])group.append(element("small",t["route_"+row.reason]));
      if(row.kind==="timer"&&["active","paused"].includes(row.status)){
        const op=row.status==="active"?"pause":"resume";
        group.append(button(t[op],()=>this.change(op,{key:row.id})));
      }
      if(["waiting","arrival","active","paused"].includes(row.status))group.append(button(t.cancel,()=>this.confirm(t.cancel_confirm,()=>this.change(row.kind==="plan"?"cancel_plan":"delete",{key:row.id}))));
      main.append(group);
    }
  }
  policyView(main) {
    const d=this.personal,t=this.t;
    main.append(element("p",t.policy_hint),element("p",[t["adoption_"+this.stats.adoption],t.auto_only+" "+(this.stats.auto_only??0),t.overlap+" "+(this.stats.overlap??0)].filter(Boolean).join(" · ")));
    const changes={};
    const settings=element("div");
    const changed=this.watch(settings);
    const fields={};
    const modes=["everyday","adopt_existing","wide_read"];
    if(d.owner)modes.unshift("household_read");
    for (const key of modes) {
      const input=fields[key]=toggle(settings,t[key],d.policy[key],t[key+"_hint"]);
      input.onchange=()=>{changes[key]=input.checked;sync();};
    }
    const sync=()=>{
      fields.wide_read.disabled=fields.adopt_existing.disabled=!fields.everyday.checked;
      if(!fields.everyday.checked){fields.wide_read.checked=false;changes.wide_read=false;}
    };
    sync();
    main.append(settings);
    const advanced=element("details");
    advanced.append(element("summary",t.exceptions),element("p",t.exceptions_hint));
    const add=(key,values)=>{
      const opts=new Map(values);
      const group=element("section");
      const input=select([["",t.choose],...opts]);
      const chosen=new Set(d.policy[key]||[]);
      const chips=element("div");
      const draw=()=>{
        chips.replaceChildren();
        for(const v of chosen)chips.append(button((opts.get(v)||v)+" ×",()=>{changed();chosen.delete(v);changes[key]=[...chosen];draw();}));
      };
      field(group,key==="read_only"?t.personal_read_only:t[key],input);
      group.append(button(t.exclude,()=>{if(input.value){changed();chosen.add(input.value);changes[key]=[...chosen];draw();input.value="";}}),chips);
      draw();
      advanced.append(group);
    };
    const loadExceptions=()=>{
    add("blocked_users",Object.entries(d.users));
    add("read_only",Object.entries(d.users));
    add("blocked_groups",Object.entries(d.groups));
    add("blocked_functions",d.functions.map(k=>[k,t["feat_"+k]||k]));
    const domains=this.rows.map(r=>[r.domain,r.domain]);
    add("blocked_domains",domains);
    add("no_control",domains);
    add("blocked_entities",this.rows.map(r=>[r.id,r.name+" · "+r.id]));
    add("blocked_devices",this.rows.filter(r=>r.device_id).map(r=>[r.device_id,r.device||r.device_id]));
    };
    advanced.ontoggle=()=>{if(advanced.open){advanced.ontoggle=null;loadExceptions();}};
    main.append(advanced);
    main.append(button(t.policy_preview,()=>this.reviewPolicy({everyday:!!fields.everyday.checked,...changes},settings)));
    main.append(element("small",t.manage_accounts));
    this.settingsLink(main);
  }
  async reviewPolicy(changes,form){
    const t=this.t;
    try{
      const snapshot=await this.call("personal",{op:"preview",revision:this.personal.version,changes});
      const d=element("dialog");
      d.append(element("h2",t.policy_preview),element("p",snapshot.policy.everyday?t.policy_on:t.policy_off));
      if(snapshot.policy.household_read)d.append(element("p",t.household_read_hint));
      if("research_enabled" in changes)d.append(element("p",t.research_enabled+" · "+(changes.research_enabled?t.yes:t.no)));
      else {
        const keys=["readable","controllable","existing","recent","added","controls","removed","unchanged","denied","locked","protected","review"];
        d.append(element("p",t.preview_note));
        const values=keys.map(k=>[k,t["count_"+k]+" · "+(snapshot[k]||0)]);
        const filter=select([["",t.all],...values]);
        field(d,t.preview_filter,filter);
        d.append(element("p",values.map(v=>v[1]).join(" / ")));
        this.previewList(d,snapshot.items||[],filter);
      }
      d.append(element("small",t.caution),button(t.cancel,()=>d.close()),button(t.confirm_save,()=>{d.close();this.change("commit",{key:snapshot.token},form);}));
      this.shadowRoot.append(d);d.onclose=()=>d.remove();d.showModal();
    }catch(e){this.problem(e);}
  }
  previewList(d,items,filter){
    const t=this.t, byId=new Map(this.rows.map(r=>[r.id,r.name]));
    const out=element("div");
    let offset=0;
    const draw=()=>{
      const rows=items.filter(row=>!filter.value||row[3].includes(filter.value));
      out.replaceChildren();
      const list=element("ol");list.start=offset+1;
      for(const [id,before,after] of rows.slice(offset,offset+20)){
        const li=element("li",byId.get(id)||id);
        li.append(element("small",[id,after==null?"":t["level"+before]+" → "+t["level"+after]].filter(Boolean).join(" · ")));
        list.append(li);
      }
      const prev=button(t.previous,()=>{offset-=20;draw();});
      const next=button(t.next,()=>{offset+=20;draw();});
      prev.disabled=offset===0;next.disabled=offset+20>=rows.length;
      out.append(list,prev,next,element("small",rows.length+" "+t.results));
    };
    filter.onchange=()=>{offset=0;draw();};
    d.append(out);draw();
  }
  habitsView(main){
    const t=this.t,h=this.personal.habit_settings||{},admin=this.personal.admin;
    const form=element("div"), limits={}, own={};
    const keys=["devices","personal"];
    form.append(element("p",t.analysis_help));
    for(const key of keys){
      const section=element("div");section.className="card";
      section.append(element("strong",t["analysis_"+key]),element("p",t["analysis_"+key+"_hint"]));
      if(admin)limits[key]=toggle(section,t.limit_all+" · "+t["scope_"+key],h.policy?.includes(key));
      const control=own[key]=toggle(section,t.only_me+" · "+t["scope_"+key],h.personal?.includes(key));
      const note=element("small",admin?t.require_limit:t.require_admin);
      const sync=()=>{
        control.disabled=!(limits[key]?.checked??h.policy?.includes(key));
        if(control.disabled)control.checked=false;
        note.hidden=!control.disabled;
      };
      if(admin)limits[key].onchange=sync;
      sync();section.append(note);form.append(section,element("br"));
    }
    const excluded=element("input");excluded.value=(h.excluded||[]).join(", ");
    excluded.placeholder="2026-01-03, 2026-01-04";field(form,t.habit_dates,excluded);
    let legacy;
    if(h.opt_in&&h.categories?.length){
      legacy=toggle(form,t.legacy_keep,true,t.legacy_help+" "+h.categories.map(c=>t["habit_"+c]).join(", "));
    }
    const save=button(t.review_analysis,()=>{
      const changes={personal:keys.filter(k=>own[k].checked),excluded:excluded.value.split(",").map(x=>x.trim()).filter(Boolean),keep_legacy:!!legacy?.checked};
      if(admin)changes.policy=keys.filter(k=>limits[k].checked);
      const labels=values=>values.map(k=>t["analysis_"+k]).join(", ")||t.disabled_label;
      const lines=[admin?t.limit_all+" · "+labels(changes.policy):"",t.only_me+" · "+labels(changes.personal),legacy?t.legacy_keep+" · "+(changes.keep_legacy?t.yes:t.no):"",changes.excluded.join(", "),t.analysis_help];
      this.confirm(lines.filter(Boolean).join("\n"),()=>this.change("analysis",{changes},form),t.confirm_save);
    });
    this.watch(form);form.append(element("section"));form.lastChild.append(save,button(t.tab_catalog,()=>this.go(admin?"catalog":"people")));main.append(form);
    for(const row of h.rows||[]){
      const card=element("section");card.className="card";
      const title=row.category==="duration"?t.habit_stat_duration:t["habit_"+row.category];
      const format=n=>Number(n).toLocaleString(this.lang,{maximumFractionDigits:2});
      const metric=n=>{
        if(row.category==="duration")return format(n)+" min";
        if(row.category==="frequency")return format(n);
        return String(Math.floor(n/60)%24).padStart(2,"0")+":"+String(n%60).padStart(2,"0");
      };
      card.append(element("strong",[row.source,title,t["habit_"+row.daytype]].filter(Boolean).join(" · ")));
      card.append(element("small",[t.habit_statistic,row.from+" – "+row.until,t.samples+" "+row.samples].join(" · ")));
      if(Number.isFinite(row.median))card.append(element("span",t.habit_median+" "+metric(row.median)));
      if(Number.isFinite(row.daily))card.append(element("span",t.habit_daily+" "+metric(row.daily)));
      main.append(card);
    }
    if(h.can_forget&&!h.rows?.length)main.append(element("p",t.habit_unavailable));
    if(h.can_forget||h.rows?.length)main.append(button(t.forget_habits,()=>this.navigate(()=>this.confirm(t.habit_invalidate,()=>this.change("forget_habits")))));
  }
  async refreshMaintenance() {
    // Status updates do not need a full inventory of up to 10,000 entities.
    const id=++this.loadId;
    const personal=await this.call("personal");
    if(id!==this.loadId||this.tab!=="ai")return;
    if(!personal.admin)return this.refresh();
    this.personal=personal;
    this.build();
  }
  maintenanceView(main) {
    const m=this.personal.maintenance,t=this.t;
    if(!this.personal.admin||!m)return;
    const cfg=m.options, last=m.last||{}, form=element("div");
    const showTime=at=>new Date(at*1000).toLocaleString(this.lang,{timeZone:m.timezone,dateStyle:"medium",timeStyle:"short"});
    form.append(element("h2",t.maint));
    main.append(form);
    const reason=last.reason||"",deferred=reason.startsWith("deferred_");
    if (reason) {
      const result=t["maint_"+reason.replace(/^deferred_/,"")]||t.maint_error;
      form.append(element("p",[showTime(last.at),deferred?t.maint_deferred:"",result,typeof last.seconds==="number"?last.seconds+" s":""].filter(Boolean).join(" · ")));
    }
    if(!m.configured){form.append(element("p",t.maint_unsupported));return;}
    if(m.next)form.append(element("small",t.maint_next+" "+showTime(m.next)+" · "+m.timezone));
    const active=m.phase!=="idle";
    if(active) {
      form.append(element("p",t["maint_"+m.phase]||t.maint_checking));
      this.maintenanceTimer=setTimeout(()=>{
        if(this.isConnected && this.tab==="ai" && !this.draft && !this.shadowRoot.querySelector("dialog[open]"))
          this.refreshMaintenance().catch(e=>this.problem(e));
      },2500);
    }
    const auto=toggle(form,t.maint_auto,cfg.automatic,t.maint_hint);
    if(active)auto.disabled=true;
    const details=element("details");
    details.append(element("summary",t.maint_options));
    const confirm=toggle(details,t.maint_provider,cfg.confirm,t.maint_provider_hint);
    const exclusive=toggle(details,t.maint_exclusive,cfg.exclusive,t.maint_exclusive_hint);
    const clock=element("input");
    clock.type="time";clock.value=cfg.clock;clock.required=true;
    field(details,t.maint_clock+" · "+m.timezone,clock);
    const force=toggle(details,t.maint_force,cfg.force,t.maint_force_hint);
    const restart=toggle(details,t.maint_restart,cfg.restart,t.maint_restart_hint);
    const stop=toggle(details,t.maint_stop,cfg.stop,m.legacy?t.maint_legacy:t.maint_stop_hint);
    if(!m.start_path||!m.owner)details.append(element("small",t.maint_no_start));
    form.append(details);
    if(active)details.querySelectorAll("input").forEach(input=>input.disabled=true);
    const save=button(t.maint_save,()=>{
      if(!clock.disabled&&!clock.reportValidity())return;
      const changes={confirm:confirm.checked,automatic:auto.checked,exclusive:confirm.checked&&exclusive.checked,
        force:auto.checked&&force.checked,restart:!restart.disabled&&restart.checked,
        stop:!stop.disabled&&stop.checked,clock:clock.value||"00:00"};
      this.confirm(!changes.confirm?t.maint_off:changes.stop?t.maint_stop_warn:
        changes.automatic?t.maint_auto_warn:t.maint_manual_warn,()=>this.change("maintenance_save",{key:m.revision,changes},form),t.confirm_save);
    });
    const reload=button(t.maint_reload,()=>this.navigate(()=>this.confirm(t.maint_reload_warn,
      ()=>this.change("maintenance_reload",{key:m.revision,changes:{confirm:true}}))));
    reload.disabled=!cfg.confirm||!cfg.exclusive||active;
    const buttons=element("section");
    buttons.append(save,reload);
    if(m.pending||m.phase==="checking") buttons.append(button(t.maint_cancel,()=>this.navigate(()=>this.change("maintenance_cancel",{key:m.revision}))));
    form.append(buttons);
    const update=()=>{
      if(active){save.disabled=true;return;}
      exclusive.disabled=!confirm.checked;
      clock.disabled=force.disabled=!auto.checked;
      restart.disabled=!auto.checked||!m.start_path||!m.owner;
      stop.disabled=restart.disabled||!restart.checked;
      save.disabled=active||auto.checked&&!confirm.checked||confirm.checked&&!exclusive.checked;
      reload.disabled=!cfg.confirm||!cfg.exclusive||!confirm.checked||!exclusive.checked;
    };
    auto.onchange=()=>{if(auto.checked)details.open=true;};
    confirm.onchange=()=>{if(!confirm.checked){auto.checked=false;exclusive.checked=false;}};
    this.watch(form);
    form.addEventListener("change",update);
    update();
    if(!cfg.confirm||!cfg.exclusive)form.append(element("small",t.maint_setup));
  }
  build() {
    clearTimeout(this.maintenanceTimer);
    const t = this.t;
    const main=this.shell();
    if(this.tab==="habits")return this.habitsView(main);
    if(this.tab==="families"){
      const t=this.t, rows=this.personal.relations||[];
      main.append(element("p",t.relations_hint));
      const preview=async changes=>{
        try{
          const result=await this.call("personal",{op:"relation_preview",revision:this.personal.version,changes});
          const row=result.relation;
          const refs=row?[...row.members.map(r=>r.entity||rows.find(x=>x.id===r.group)?.name),row.supply?.entity].filter(Boolean).join(", "):"";
          this.confirm([t["relation_"+changes.type],row?.name,refs,(row?.type==="requires_power"?t.power_side_effect:"")].filter(Boolean).join(" · "),()=>this.change("relation_commit",{key:result.token},changes.members?form:null),t.confirm_save);
        }catch(e){this.problem(e);}
      };
      for(const row of rows){
        const card=element("section");
        card.append(element("h3",row.name),element("p",t["relation_"+row.type]),element("p",row.members.map(r=>r.entity||rows.find(x=>x.id===r.group)?.name).join(", ")));
        if(row.supply){card.append(element("p",row.supply.entity),button(row.auxiliary?t.relation_disable:t.relation_authorize,()=>preview({type:row.auxiliary?"disable":"authorize",id:row.id})));}
        card.append(button(t.relation_remove,()=>preview({type:"remove",id:row.id})));main.append(card);
      }
      const form=element("section"), name=element("input"), members=element("select");
      name.maxLength=64;members.multiple=true;members.size=6;
      for(const opt of [...this.rows.filter(r=>r.domain==="light"&&r.effective===2 || r.platform==="group"&&["light","group"].includes(r.domain)&&r.effective>=1).map(r=>[r.id,r.name]),...rows.filter(r=>r.type==="group").map(r=>[r.id,r.name])])members.add(new Option(opt[1],opt[0]));
      const kind=select([["group",t.relation_group],["requires_power",t.relation_requires_power]]);
      const supply=select([["",t.choose],...this.rows.filter(r=>r.domain==="switch"&&r.effective===2&&r.purpose==="lighting").map(r=>[r.id,r.name])]);
      field(form,t.relation_type,kind);field(form,t.relation_name,name);field(form,t.relation_members,members);field(form,t.relation_supply,supply);
      form.append(button(t.policy_preview,()=>preview({name:name.value,type:kind.value,members:[...members.selectedOptions].map(o=>o.value),supply:supply.value})));
      const evidence=element("p");form.append(button(t.relation_evidence,async()=>{try{const [member]=members.selectedOptions;const result=await this.call("personal",{op:"relation_evidence",changes:{supply:supply.value,light:member?.value}});evidence.textContent=[result.candidate?t.evidence_candidate:t.evidence_sparse,t.evidence_support+" "+result.support,t.evidence_counter+" "+result.counter,t.evidence_days+" "+result.days].join(" · ");}catch(e){this.problem(e);}}),evidence);
      const delay=element("input");delay.type="number";delay.min="5";delay.max="30";delay.value=this.personal.power_wait_seconds||20;
      this.watch(form);
      const wait=element("details");wait.append(element("summary",t.more),element("p",t.supply_hint));
      field(wait,t.wait_seconds,delay);wait.append(button(t.save_wait,()=>this.change("power_wait",{changes:{seconds:Number(delay.value)}},wait)));
      this.watch(wait);main.append(form,wait);return;
    }
    if(this.tab==="people"){
      const t=this.t;
      main.append(element("p",this.personal.name),element("p",t.people_hint));
      const d=this.personal;
      if(d.owner && d.presence_help){
        const hint=d.presence_help;
        const guide=element("section");
        guide.className="card";
        guide.append(element("h3",t.presence_title),element("p",t["presence_help_"+hint.reason]));
        if(hint.sources?.length)guide.append(element("p",hint.sources.join(" · ")));
        if(d.admin){
          guide.append(button(t.tab_catalog,()=>this.go("catalog")));
          this.settingsLink(guide);
        }
        main.append(guide);
      }
      if(d.automatic===false||d.adopted===false){
        main.append(element("p",d.admin?t.need_access:t.require_admin));
        if(d.admin)main.append(button(t.tab_security,()=>this.go("security")));
      }
      const bind=(row,remove=false)=>{
        const changes={identity:row.identity};
        if(remove)changes.remove=true;
        if(row.account)changes.account=row.account;
        const label=[remove?t.unlink:t.bind_device,row.name,row.account&&d.users?.[row.account],t.link_effect].filter(Boolean).join(" · ");
        this.confirm(label,()=>this.change("bind_device",{key:row.device,changes}));
      };
      for(const row of [...(d.device_issues||[]),...(d.device_approvals||[])]){
        const issue=element("section");issue.className="card";
        issue.append(element("strong",[row.name,row.account&&d.users?.[row.account]].filter(Boolean).join(" · ")),
          element("span",row.account?t.approve_owner:t["issue_"+row.reason]));
        if(row.device){
          if(row.reason==="confirm_owner"||row.account)issue.append(button(t.bind_device,()=>bind(row)));
          if(row.reason==="awaiting_admin")issue.append(button(t.withdraw,()=>bind(row,true)));
        }
        main.append(issue);
      }
      for(const row of this.personal.devices||[]){
        const card=element("section"), kind=select([["",t.unknown],["phone",t.phone],["tablet",t.tablet]]);
        kind.value=row.kind||row.suggested||"";
        card.className="card";
        this.watch(card);
        card.append(element("h3",row.name),element("p",row.person?t.device_person:t.device_companion));
        if(!row.kind)card.append(element("small",t.type_needed));
        field(card,t.device_kind,kind);
        const primary=element("input"), notify=element("input");
        primary.type=notify.type="checkbox"; primary.checked=row.primary; notify.checked=row.notify;
        field(card,t.device_primary,primary);
        if(!row.manual)field(card,t.device_notify,notify);
        else card.append(element("small",t.manual_notify),button(t.unlink,()=>bind(row,true)));
        const roles=element("details");roles.append(element("summary",t.device_roles));
        for(const [role,names] of Object.entries(row.roles)) roles.append(element("p",(t["personal_"+role]||role)+" · "+names.join(", ")));
        if(!Object.keys(row.roles||{}).length)roles.append(element("p",t.sensor_help));
        for(const reason of row.sensor_issues||[])roles.append(element("p",t["issue_sensor_"+reason]));
        card.append(roles,button(t.save_device,()=>this.change("personal_device",{key:row.device,changes:{identity:row.identity,kind:kind.value,primary:primary.checked,notify:notify.checked}},card)));
        main.append(card);
      }
      if(!d.devices?.length&&!d.device_issues?.length)main.append(element("p",t.no_personal_devices));
      if(d.admin){main.append(element("p",t.manage_accounts));this.settingsLink(main);}
      return;
    }
    if(this.tab==="overview")return this.landing(main);
    if(this.tab==="memory")return this.memoryView(main);
    if(this.tab==="jobs")return this.jobsView(main);
    if(this.tab==="security")return this.policyView(main);
    if(this.tab==="ai"){
      const m=this.modelConfig||{};
      main.append(element("p",[m.local_model||t.model_off,this.personal.model_mode?t.auto:t.manual,t["status_"+this.stats.model_state]||this.stats.model_state].filter(Boolean).join(" · ")),element("p",t.model_hint));
      const limits=element("details");
      limits.append(element("summary",t.limits),element("p",t.warm_limit+" "+m.warm_timeout+" s · "+t.cold_limit+" "+m.cold_timeout+" s"));
      main.append(limits,element("p",t.voice_path));
      const form=element("div");
      const research=toggle(form,t.research_enabled,this.personal.policy.research_enabled,t.research_hint);
      this.watch(form);
      form.append(button(t.policy_preview,()=>this.reviewPolicy({research_enabled:research.checked},form)));
      main.append(form);
      this.maintenanceView(main);
      this.settingsLink(main);
      return;
    }
    if(this.tab==="catalog"){
    if (this.profiles && Object.keys(this.profiles).length) {
      const field=element("label",t.view_profile+" ");
      const picker=element("select");
      for (const [id,label] of Object.entries(this.profiles)) picker.add(new Option(label,id,false,id===this.profile));
      picker.onchange=()=>{this.profile=picker.value;this.selected.clear();this.refresh().catch(()=>{this.profile=null;this.refresh()});};
      field.append(picker);
      main.append(field,element("p",t.selection_note));
    }
    if(this.stats.adoption==="pending")main.append(button(t.adopt_existing,()=>this.go("security")));
    if (this.stats.effective_read !== undefined) {
      main.append(element("p", ["devices","indexed","saved_read","effective_read","effective_control","protected","invalid_grants","ha_limited"].map(k => t["stat_"+k]+" "+this.stats[k]).join(" · ")));
    }
    const views = element("nav");
    for (const [label, grouped] of [[t.devices_view,true],[t.entities_view,false]]) {
      const choice = button(label, () => {this.grouped=grouped;this.page=0;this.build();});
      choice.setAttribute("aria-pressed", String(this.grouped === grouped));
      views.append(choice);
    }
    main.append(views);
    const filters = element("section");
    const advanced=element("details"),moreFilters=element("section");
    advanced.append(element("summary",t.more_filters),moreFilters);
    const q = element("input");
    q.type = "search";
    q.value = this.search;
    q.oninput = () => {
      this.search = q.value;
      this.page = 0;
      this.table();
    };
    field(filters, t.query, q);
    for (const key of facets) {
      let options;
      if (key === "rights") options = [0, 1, 2].map((n) => [String(n), t["level" + n]]);
      else if(key==="function")options=[...new Set(this.rows.map(r=>r.function||r.inferred_role||r.domain))].sort().map(v=>[v,t["purpose_"+v]||this.roleName(v)]);
      else if(key==="needs_review")options=[["true",t.to_review],["false",t.checked]];
      else if (key === "origin") options = ["automatic","manual","both","locked"].map(v=>[v,t["origin_"+v]]);
      else if (key === "assignment") options = ["assigned","unknown","conflict"].map(v => [v,t["assignment_"+v]]);
      else if (key === "assist")
        options = [
          ["true", t.yes],
          ["false", t.no],
        ];
      else
        options = [
          ...new Set(
            this.rows.flatMap((r) => (key === "labels" ? r.labels.split(", ") : [r[key]])).filter(Boolean),
          ),
        ]
          .sort()
          .map((v) => [v, v]);
      const picker = select([["", t.all], ...options]);
      picker.value = this.filters[key] || "";
      this.filters[key] = picker.value;
      picker.onchange = () => {
        this.filters[key] = picker.value;
        this.page = 0;
        this.table();
      };
      field(["area","function","rights","needs_review"].includes(key)?filters:moreFilters, t[key], picker);
    }
    const sorting = select(
      ["name", "id", "area", "device", "domain", "rights", "shared"].map((k) => [k, t[k]]),
    );
    sorting.value = this.sort;
    sorting.onchange = () => {
      this.sort = sorting.value;
      this.page = 0;
      this.table();
    };
    field(moreFilters, t.sort, sorting);
    const order = button(this.ascending ? t.asc : t.desc, () => {
      this.ascending = !this.ascending;
      order.textContent = this.ascending ? t.asc : t.desc;
      this.table();
    });
    moreFilters.append(order);
    main.append(filters,advanced);
    const bulk = element("section");
    for (const [label, scope, mode] of [
      ["bulk", "all", "read"],
      ["visible", "visible", "read"],
      ["import", "assist", "read"],
      ["revoke", "revoke_all", "revoke"],
    ]) {
      bulk.append(button(t[label], () => this.preview(scope, mode)));
    }
    const bulkBox=element("details");
    bulkBox.append(element("summary",t.many),element("p",t.many_help),bulk);main.append(bulkBox);
    const edit = element("section");
    const modes = [
      "read",
      "control",
      "classify",
      "read_only",
      "inherit",
      "block",
      "share_read",
      "share_control",
      "unshare",
      "role",
      "revoke",
    ];
    this.mode = select(modes.map((v) => [v, t[v === "role" ? "role_action" : v]]));
    field(edit, t.mode, this.mode);
    this.rolePicker = select([
      ["", t.auto],
      ...[...new Set([...Object.keys(t).filter(k => k.startsWith("role_") && k !== "role_action").map(k => k.slice(5)), ...this.roles])].map(k => [k,this.roleName(k)]),
    ]);
    const roleField = field(edit, t.role, this.rolePicker);
    this.purposePicker = select([
      ["", t.choose_purpose],
      ...["lighting", "comfort_fan", "decoration","media","remote"].map((k) => [k, t["purpose_" + k]]),
    ]);
    this.purposePicker.required = true;
    this.purposeHelp=element("small");
    const purposeField = field(edit, t.purpose, this.purposePicker);
    this.ttl = element("input");
    this.ttl.type = "number";
    this.ttl.min = "1";
    this.ttl.max = "1440";
    this.ttl.value = "30";
    this.ttl.required = true;
    const ttlField = field(edit, t.ttl, this.ttl);
    this.rolePicker.onchange = () => {
      this.ttl.value = String({ router: 5, weather: 60 }[this.rolePicker.value] || 30);
    };
    this.mode.onchange = () => {
      roleField.hidden = ttlField.hidden = this.mode.value !== "role";
      purposeField.hidden = !["control","classify"].includes(this.mode.value);
      this.purposeHelp.hidden=purposeField.hidden;
      this.purposePicker.value="";
      if(this.grid)this.defaultPurpose();
    };
    this.mode.onchange();
    this.previewSelected = button(t.policy_preview, () => this.preview("selected", this.mode.value));
    edit.append(this.previewSelected);
    main.append(edit,this.purposeHelp,element("small",t.off));
    const bar = element("section");
    bar.append(
      button(t.select, () => {
        for (const r of this.filtered()) this.selected.add(r.id);
        this.table();
      }),
      button(t.clear, () => {
        this.selected.clear();
        this.table();
      }),
      button(t.refresh, () => this.refresh().catch(() => this.warn())),
    );
    main.append(bar);
    this.feedback = element("output");
    this.feedback.setAttribute("aria-live", "polite");
    main.append(this.feedback);
    this.count = element("p");
    main.append(this.count);
    this.grid = element("div");
    this.grid.className = "scroll";
    this.grid.tabIndex = 0;
    this.grid.setAttribute("aria-label", t.title);
    main.append(this.grid);
    this.nav = element("nav");
    main.append(this.nav);
    this.table();
    if (this.stats.index_over_limit) this.feedback.textContent = t.indexlimit;
    return;
    }
    this.feedback=this.live;
    main.append(element("p","FRIDAY Local · "+(this.stats.version||"–")), element("p",t.system_path));
    this.settingsLink(main);
    const diag = element("details");
    diag.append(
      element("summary", t.diagnosis),
      element(
        "p",
        t.diag +
          " · " +
          [this.stats.indexed, this.stats.granted, this.stats.stored_bytes, this.stats.model_calls].join(
            " / ",
          ),
      ),
    );
    const tools = element("section");
    const toggleStatus=element("p",this.traceEnabled?t.trace_enabled_note:t.trace_disabled_note);
    const trace = element("pre");
    const timings = element("div");
    timings.setAttribute("aria-live","polite");
    const traceStatus=element("p");tools.append(traceStatus);
    const draw = () => {
      showTimings(timings, this.stats, t, this.lang);
      traceStatus.textContent=[t.trace_seconds+" "+(this.stats.trace_test_seconds||0),t.trace_dropped+" "+(this.stats.trace_dropped||0)].join(" · ");
      trace.textContent = (this.stats.diagnostic_trace || []).map(x =>
        [x.sequence, x.original_intent&&x.resolved_intent&&x.original_intent!==x.resolved_intent?
          (t["decision_"+x.original_intent]||x.original_intent)+" → "+(t["decision_"+x.resolved_intent]||x.resolved_intent):"",
          x.context&&x.context!=="none"?t.context_kind+" "+(t["decision_"+x.context]||x.context):"",
          x.recorder_called==null?"":t.record_query+" "+(x.recorder_called?t.yes:t.no),
          x.history_coverage==null?"":t.data_coverage+" "+x.history_coverage+" %",
          x.selection?(t["choice_"+x.selection]||x.selection):"",x.adoption_pending?t.adoption_pending:"",
          t["decision_"+x.intent] || x.intent, x.metric ? (t["topic_"+x.metric] || this.roleName(x.metric)) : "", t["scope_"+x.scope] || x.scope, x.candidates == null ? "" : x.candidates+" "+t.sources, t["result_"+x.result] || x.result, x.duration_ms+" ms", x.model_calls+" "+t.calls,
          x.utc,x.request_id,x.error_phase && (t["stage_"+x.error_phase]||x.error_phase),x.profile && t["profile_"+x.profile],x.channel && t["channel_"+x.channel],
          x.history_pairs == null ? "" : x.history_pairs+" "+t.pairs,
          x.effective_read == null ? "" : (x.effective_read+"/"+x.stored_read+" "+t.effective_right),
          x.classifier_confidence == null ? "" : Math.round(x.classifier_confidence*100)+" %",
          x.stage && ((t["stage_"+x.stage] || x.stage)+(x.budget_s != null ? " / "+x.budget_s+" s" : "")),
          x.timeout_kind ? (t.timeout_limit+" "+(t["stage_"+x.timeout_kind] || t["timeout_"+x.timeout_kind] || x.timeout_kind)+" "+(x.phase_limit_s ?? "")+" s") : "",
          x.generation_budget_s == null ? "" : t.generation_budget+" "+x.generation_budget_s+" s",
          x.local_ms == null ? "" : t.local_processing+" "+x.local_ms+" ms",
          x.timer == null ? "" : [t.timer_access+" "+(x.timer?"✓":"–"),t.reminder_access+" "+(x.reminder?"✓":"–"),t.delivery_access+" "+(x.timer_delivery?"✓":"–")+"/"+(x.reminder_delivery?"✓":"–")].join(" · "),
          x.prompt_tokens == null ? "" : t.reported_tokens+" "+x.prompt_tokens+"/"+x.completion_tokens,
          x.target_count == null ? "" : t.dispatch_status+" "+x.confirmed+"/"+x.unconfirmed+"/"+x.failed,
          x.input_estimate == null ? "" : t.token_estimate+" "+x.input_estimate,
          x.excluded && Object.entries(x.excluded).map(([reason,n]) => (t["exclude_"+reason] || reason)+" "+n).join(", "),
          (x.stages || []).map(stage => t["stage_" + stage] || stage).join(" → "),
          x.transport_error && (t["transport_"+x.transport_error] || x.transport_error),
          x.http_status == null ? "" : "HTTP "+x.http_status,
          x.provider_error || "",t["error_"+x.error]||x.error||"",x.api_ms ? "API "+x.api_ms+" ms" : "",
          x.cold==null ? "" : t.warm_limit+" "+x.warm_timeout+" s / "+t.cold_limit+" "+x.cold_timeout+" s ("+(x.cold?t.enabled_label:t.disabled_label)+")",
          x.status_source && t["status_"+x.status_source],x.dispatch_ms==null?"":t.dispatch_time+" "+x.dispatch_ms+" ms"
        ].filter(v=>v != null && v!=="").join(" · ")
      ).join("\n") || t.empty_trace;
    };
    const update = async () => {
      const result = await this.call("diagnosis");
      this.stats = result.stats;
      draw();
    };
    draw();
    for(const mode of ["test","stop","clear"]){tools.append(button(t["trace_"+mode],async()=>{try{await this.call("trace",{mode});await update();this.live.textContent=t["trace_"+mode];}catch{this.warn();}}));}
    tools.append(toggleStatus, button(t.refresh, () => update().catch(() => this.warn())), button(t.export_trace, async () => {
      try {
        await update();
        const data = {
          version:this.stats.version,
          trace_dropped:this.stats.trace_dropped||0,
          timing_summary:this.stats.timing_summary||null,
          diagnostic_trace:this.stats.diagnostic_trace || [],
        };
        const url = URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:"application/json"}));
        const link = element("a");
        link.href = url;
        link.download = "friday-local-diagnose.json";
        link.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      } catch { this.warn(); }
    }));
    diag.append(tools,timings,trace);
    main.append(diag);

  }
  roleName(role) {
    return this.t["role_"+role] || this.ha.localize?.("component.sensor.entity_component."+role+".name") || role.replaceAll("_"," ");
  }
  showDetails(row) {
    const t = this.t, d = element("dialog"), close = () => d.close();
    d.append(element("h2",row.name), element("small",row.id));
    const details = [row.domain,row.platform,row.device,row.floor,row.kind,row.unit,row.form && (t["form_"+row.form] || row.form)].filter(Boolean);
    d.append(element("p",details.join(" · ")));
    const role=row.function||row.role||row.inferred_role;
    d.append(element("p",t.function+" · "+(role?(t["purpose_"+role]||this.roleName(role)):t.unknown)
      +" · "+(t["basis_"+row.function_basis]||t.auto)));
    if(row.area)d.append(element("p",t.area+" · "+row.area));
    const links=(this.personal.relations||[]).filter(r=>r.supply?.entity===row.id||r.members.some(m=>m.entity===row.id));
    if(links.length)d.append(element("p",t.tab_families+" · "+links.map(r=>r.name).join(", ")));
    if(this.personal.devices?.some(r=>r.device===row.device_id))d.append(button(t.tab_people,()=>{d.close();this.go("people");}));
    if(this.tab==="catalog"){
      const choose=button(t.edit_access,()=>{
        if(!save.disabled){note.textContent=t.dirty;return;}
        this.selected=new Set([row.id]);this.mode.value="read";this.mode.onchange();
        this.table();d.close();this.mode.focus();
      });d.append(choose);
    }
    if(!row.level)d.append(element("small",t.read_first));
    if(row.origin)d.append(element("p",[t["origin_"+row.origin],row.rule==="read_only"&&t.only_read,row.block_bulk&&t.block].filter(Boolean).join(" · ")));
    if(row.read_reason)d.append(element("p",t["why_"+row.read_reason]));
    if(row.household)d.append(element("small",t.household_read));
    if(row.domain==="binary_sensor"&&["door","opening"].includes(row.kind))d.append(element("p",t.window_usage));
    if(row.abilities){
      d.append(element("p",[row.available?t.online:t.unavailable,...row.abilities.map(k=>t["feat_"+k]||k),...(row.features||[])].join(" · ")));
      for(const [k,v] of Object.entries(row.parameters||{})) d.append(element("small",(t["attr_"+k]||k.replaceAll("_"," "))+" · "+v));
    }
    if(row.ha_limited)d.append(element("p",t.stat_ha_limited));
    if (row.effective !== undefined) d.append(element("p", t.saved_right + " " + t["level"+row.level]+" · "+t.effective_right+" "+t["level"+row.effective]));
    if(row.needs_review)d.append(element("p",row.domain==="switch"&&!row.function&&!row.stale_grant?t.purpose_help:t.review));
    const fields = element("section"),note=element("output");
    const values={};
    const save=button(t.save_mapping,async()=>{
      try{
        save.disabled=true;
        await this.call("mapping",{entity:row.id,identity:row.identity,field:"mapping",value:values.alias.value,room:values.room.value,revision:this.personal.version});
        d.close();await this.refresh();this.live.textContent=t.personal_saved;
      }catch(e){note.textContent=e?.code==="conflict"?t.stale_view:t.validation;save.disabled=false;}
    });
    save.disabled=true;
    for(const [key,label,value] of [["alias",t.alias,row.custom_alias],["room",t.area,row.custom_room]]){
      const input=values[key]=element("input");
      input.maxLength=64;input.value=value||"";input.placeholder=t.auto;
      input.disabled=!row.level||row.origin==="automatic";
      input.oninput=()=>{save.disabled=false;note.textContent=t.dirty;};
      field(fields,label,input);
    }
    const leave=()=>{if(save.disabled)close();else this.confirm(t.discard,close);};
    d.oncancel=e=>{if(!save.disabled){e.preventDefault();leave();}};
    if(row.origin==="automatic")d.append(element("small",t.explicit_map));
    d.append(fields,element("small",t.clear_mapping),note,save,button(t.close_details,leave));
    this.shadowRoot.append(d);
    d.addEventListener("close",()=>d.remove(),{once:true});
    d.showModal();
  }
  styleSection(main) {
    const t = this.t;
    const details = element("details");
    const settings = { ...this.styleDefaults };
    const form = element("div");
    const controls = element("section");
    controls.className="style-controls";
    const sample = element("output");
    sample.setAttribute("aria-live", "polite");
    let timer,
      revision = 0;
    const update = () => {
      clearTimeout(timer);
      const current = ++revision;
      if (!details.open || !details.isConnected) return;
      timer = setTimeout(async () => {
        if (!details.open || !details.isConnected) return;
        try {
          const result = await this.call("style_preview", { language: this.lang, style: { ...settings } });
          if (current === revision && details.open) sample.textContent = result.sample;
        } catch {
          if (current === revision) sample.textContent = t.style_error;
        }
      }, 180);
    };
    for (const key of ["humor", "length", "formality", "initiative"]) {
      const input = element("input");
      input.type = "range";
      input.min = "0";
      input.max = "100";
      input.step = "5";
      input.value = settings[key];
      const label = field(controls, t[key], input);
      const output = element("span", input.value);
      label.append(output);
      input.oninput = () => {
        settings[key] = Number(input.value);
        output.textContent = input.value;
        update();
      };
    }
    for (const key of ["formal", "honorific", "profile_name"]) {
      const input = element("input");
      if (key === "formal") {
        input.type = "checkbox";
        input.checked = !!settings[key];
      } else {
        input.maxLength = 30;
        input.value = settings[key] || "";
      }
      const label=field(controls, t[key], input);
      if(key==="formal")label.className="choice";
      input.oninput = () => {
        settings[key] = key === "formal" ? input.checked : input.value;
        update();
      };
    }
    details.append(element("summary",t.style_preview),element("p",t.sample_desc),sample);
    details.ontoggle=update;
    form.append(element("h2",t.style_title),element("p",t.edit_style),controls,details);
    this.inlineEditor(form,"style_save",t.save_style,this.styleDefaults,()=>settings,
      changes=>{this.styleDefaults=changes;},t.style_saved);
    main.append(form);
  }
  filtered() {
    const t=this.t;
    const needle = this.search.trim().toLocaleLowerCase();
    const sortKey = this.sort === "rights" ? "effective" : this.sort;
    const collator=new Intl.Collator(this.lang,{numeric:true});
    return this.rows
      .filter(
        (r) =>
          (!needle ||
            [r.id,r.name,r.device,r.area,r.domain,r.kind,r.platform,r.labels,r.custom_alias,r.origin,
              t["origin_"+r.origin],r.household&&t.household_read,t["why_"+r.read_reason],...(r.aliases||[])]
              .some(x=>x&&x.toLocaleLowerCase().includes(needle))) &&
          facets.every(
            (k) =>
              !this.filters[k] ||
              (k === "labels"
                ? r.labels.split(", ").includes(this.filters[k])
                : String(k==="function"?(r.function||r.inferred_role||r.domain):
                    k==="needs_review"?!!r.needs_review:k==="rights"?(r.effective??r.level):r[k]) === this.filters[k]),
          ),
      )
      .sort(
        (a, b) =>
          (this.ascending ? 1 : -1) *
          collator.compare(String(a[sortKey]),String(b[sortKey])),
      );
  }
  defaultPurpose(){
    if(!this.purposePicker||!this.mode||!this.purposeHelp)return;
    const rows=this.rows.filter(r=>this.selected.has(r.id)&&r.control&&!r.excluded);
    const auto=rows.length&&this.mode.value==="control"&&rows.every(r=>r.default_control);
    const known=new Set(rows.map(r=>r.default_control||r.function||""));
    const single=known.size===1?[...known][0]:"";
    this.purposePicker.required=!auto;
    this.purposePicker.parentElement.hidden=!!auto||!["classify","control"].includes(this.mode.value);
    this.purposePicker.value=auto?"":single;
    this.purposeHelp.textContent=auto?this.t.auto_purpose+" · "+[...known].map(k=>this.t["purpose_"+k]).join(", "):
       (this.mode.value==="classify"?this.t.classify_help:this.t.purpose_help);
  }
  selectionCount(length) {
    this.count.textContent =
      length + " " + this.t.results + " · " + this.selected.size + " " + this.t.selected;
    const selectedRows = this.rows.filter((r) => this.selected.has(r.id));
    const canControl = selectedRows.some((r) => r.control && !r.excluded);
    const canShareControl = selectedRows.some(
      (r) => r.control && !r.excluded && r.level === 2 && r.purpose,
    );
    const domains = new Set(selectedRows.filter((r) => r.control && !r.excluded).map((r) => r.domain));
    const compatible = {
      lighting: ["switch", "light"],
      comfort_fan: ["switch", "fan"],
      decoration: ["switch"], media:["media_player"], remote:["remote"],
    };
    for (const option of this.purposePicker.options) {
      option.disabled = !!option.value && !compatible[option.value].some((domain) => domains.has(domain));
    }
    if (this.purposePicker.selectedOptions[0]?.disabled) this.purposePicker.value = "";
    for (const option of this.mode.options) {
      if (option.value === "control") option.disabled = !canControl;
      if(option.value==="classify") option.disabled=!selectedRows.some(r=>r.control&&r.domain==="switch"&&r.level===1);
      if (option.value === "share_control") option.disabled = !canShareControl;
    }
    if (this.mode.selectedOptions[0]?.disabled) {
      this.mode.value = "read";
      this.mode.onchange();
    }
    this.defaultPurpose();
    this.previewSelected.disabled = this.selected.size === 0;
  }
  deviceTable(rows) {
    const t = this.t;
    const groups = new Map();
    for (const row of rows) {
      const area = row.area || t.assignment_unknown;
      const key = JSON.stringify([area, row.device_id || ""]);
      if (!groups.has(key)) {
        const name = row.device_id ? (row.device || row.device_id) : t.helpers;
        groups.set(key, {key, area, name, rows: []});
      }
      groups.get(key).rows.push(row);
    }
    const ordered = [...groups.values()].sort((a, b) =>
      a.area.localeCompare(b.area, this.lang) || a.name.localeCompare(b.name, this.lang));
    const pages = Math.max(1, Math.ceil(ordered.length / 40));
    this.page = Math.max(0, Math.min(this.page, pages - 1));
    this.selectionCount(rows.length);
    this.grid.replaceChildren();
    let area = "";
    for (const group of ordered.slice(this.page * 40, (this.page + 1) * 40)) {
      if (area !== group.area) {
        area = group.area;
        this.grid.append(element("h2", area));
      }
      const details = element("details");
      const summary = element("summary", group.name + " · " + group.rows.length);
      const contents = element("div");
      const fill = () => {
        contents.replaceChildren();
        const allow = button(t.device_read, () => this.preview("device", "read", group.rows.map(r => r.id)));
        allow.disabled = !group.rows.some(r => r.bulk && !r.block_bulk && !r.stale_grant);
        contents.append(allow);
        let offset = 0;
        const more = button(t.next, () => appendPage());
        const previous=button(t.previous,()=>{offset-=80;appendPage();});
        const appendPage = () => {
          contents.replaceChildren(allow);
          if(offset>0)contents.append(previous);
          for (const row of group.rows.slice(offset, offset + 40)) {
            const line = element("div");
            line.className = "device-row";
            const pick = element("input");
            pick.type = "checkbox";
            pick.checked = this.selected.has(row.id);
            pick.setAttribute("aria-label", row.id);
            pick.onchange = () => {
              if (pick.checked) this.selected.add(row.id);
              else this.selected.delete(row.id);
              this.selectionCount(rows.length);
            };
            const role = row.role || row.inferred_role;
            const labels = [
              row.function&&t["purpose_"+row.function],
              role && this.roleName(role),
              row.needs_review&&t.to_review,
              t["level" + (row.effective ?? row.level)],
              row.block_bulk && t.block,
              row.ha_limited && t.stat_ha_limited,
              row.household && t.household_read,
              row.read_reason && t["why_"+row.read_reason],
            ];
            line.append(pick, button(row.name, () => this.showDetails(row)),
              element("small", labels.filter(Boolean).join(" · ")));
            contents.append(line);
          }
          offset += 40;
          if (offset < group.rows.length) contents.append(more);
        };
        appendPage();
      };
      details.append(summary, contents);
      details.open = this.openGroups.has(group.key);
      if (details.open) fill();
      details.ontoggle = () => {
        if (details.open) {
          for(const node of this.grid.querySelectorAll("details[open]"))if(node!==details)node.open=false;
          this.openGroups.clear();this.openGroups.add(group.key);
          if (!contents.childElementCount) fill();
        } else {
          this.openGroups.delete(group.key);
          contents.replaceChildren();
        }
      };
      this.grid.append(details);
    }
    const previous = button(t.previous, () => { this.page--; this.table(); });
    const next = button(t.next, () => { this.page++; this.table(); });
    previous.disabled = this.page === 0;
    next.disabled = this.page + 1 === pages;
    this.nav.replaceChildren(previous, element("span", t.page + " " + (this.page + 1) + " / " + pages), next);
  }
  table() {
    if (this.grouped) return this.deviceTable(this.filtered());
    const t = this.t;
    const rows = this.filtered(),
      pages = Math.max(1, Math.ceil(rows.length / 40));
    this.page = Math.max(0, Math.min(this.page, pages - 1));
    this.selectionCount(rows.length);
    const table = element("table"),
      head = element("tr");
    for (const key of ["", "name", "area", "rights", "shared", "role", "assist"]) {
      const th = element("th", key ? t[key] : "");
      th.scope = "col";
      head.append(th);
    }
    table.createTHead().append(head);
    const body = table.createTBody();
    for (const r of rows.slice(this.page * 40, (this.page + 1) * 40)) {
      const tr = body.insertRow(),
        box = element("input");
      box.type = "checkbox";
      box.checked = this.selected.has(r.id);
      box.setAttribute("aria-label", r.id);
      box.onchange = () => {
        box.checked ? this.selected.add(r.id) : this.selected.delete(r.id);
        this.selectionCount(rows.length);
      };
      tr.insertCell().append(box);
      const cell = tr.insertCell();
      cell.append(button(r.name, () => this.showDetails(r)), element("small", r.id));
      if(r.read_reason)cell.append(element("small",t["why_"+r.read_reason]));
      if(r.household)cell.append(element("small",t.household_read));
      for (const info of [
        r.custom_room ? r.area + " · " + t.manual : r.area || t.assignment_unknown,
        t["level"+(r.effective??r.level)] + (r.origin?" · "+t["origin_"+r.origin]:"") + (r.bulk ? "" : " · " + t.restricted),
        t["level" + r.shared],
        r.role ? this.roleName(r.role) + " · " + t.manual + " · " + r.ttl + " min" : r.inferred_role ? this.roleName(r.inferred_role) + " · " + t.auto : r.form && r.form !== "current" ? t["form_" + r.form] : "—",
        r.assist ? t.yes : t.no,
      ])
        tr.insertCell().textContent = info;
    }
    this.grid.replaceChildren(table);
    const prev = button(t.previous, () => {
        this.page--;
        this.table();
      }),
      next = button(t.next, () => {
        this.page++;
        this.table();
      });
    prev.disabled = this.page === 0;
    next.disabled = this.page === pages - 1;
    this.nav.replaceChildren(prev, element("span", t.page + " " + (this.page + 1) + " / " + pages), next);
  }
  warn() {
    this.feedback.textContent = this.t.error;
  }
  async preview(scope, mode, groupIds = []) {
    if (this.previewBusy) return;
    const t = this.t;
    const ids =
      scope === "visible"
        ? this.filtered().map((r) => r.id)
        : scope === "selected"
          ? [...this.selected]
          : groupIds;
    if (scope === "selected" && !ids.length) {
      this.feedback.textContent = t.none;
      return;
    }
    const args = { scope, mode, ids };
    if(["selected","device","visible"].includes(scope)){
      args.identities=Object.fromEntries(ids.map(id=>[id,this.identities.get(id)]));
    }
    if (["control","classify"].includes(mode)) {
      if (!this.purposePicker.reportValidity()) return;
      if(this.purposePicker.value)args.purpose = this.purposePicker.value;
    }
    if (mode === "role") {
      if (!this.ttl.reportValidity()) return;
      args.role = this.rolePicker.value;
      args.minutes = Number(this.ttl.value);
    }
    this.previewBusy = true;
    try {
      this.feedback.textContent = t.busy;
      const p = await this.call("preview", args),
        d = element("dialog");
      this.feedback.textContent = "";
      d.append(
        element("h2", t.preview),
        element("p", t[scope + "_scope"] + " · " + t[mode === "role" ? "role_action" : mode]),
        element("p", p.changed + " " + t.change + " / " + p.excluded + " " + t.skipped),
        element("p", (p.total ?? ids.length) + " " + t.examined + " · " + (p.unchanged ?? 0) + " " + t.unchanged),
      );
      if (["control", "share_control","classify"].includes(mode) && p.purposes?.length) {
        d.append(element("p", t.purpose + " · " + p.purposes.map((k) => t["purpose_" + k]).join(", ")));
      }
      if(p.included_ids){
        const filter=select([["included",t.included],["excluded",t.skipped]]);
        field(d,t.preview_filter,filter);
        this.previewList(d,[...p.included_ids.map(id=>[id,null,null,["included"]]),...p.excluded_ids.map(id=>[id,null,null,["excluded"]])],filter);
      }else if (p.sample.length) {
        d.append(element("small", t.sample));
        const ul = element("ul");
        p.sample.forEach((id) => ul.append(element("li", id)));
        d.append(ul);
      }
      const ok = button(t.confirm_save, async () => {
        ok.disabled = true;
        try {
          await this.call("commit", { token: p.token });
          d.close();
          await this.refresh();
          this.feedback.textContent = t.saved;
        } catch {
          d.close();
          this.warn();
        }
      });
      if (["control", "share_control"].includes(mode)&&this.purposePicker.required) {
        const box = element("input");
        box.type = "checkbox";
        field(d, t.check, box);
        ok.disabled = true;
        box.onchange = () => {
          ok.disabled = !box.checked || !p.changed;
        };
      }
      if (!p.changed) ok.disabled = true;
      const bar = element("section");
      bar.append(
        button(t.cancel, () => d.close()),
        ok,
      );
      d.append(bar);
      d.addEventListener("close", () => d.remove(), { once: true });
      this.shadowRoot.append(d);
      d.showModal();
    } catch {
      this.warn();
    } finally {
      this.previewBusy = false;
    }
  }
}
if (!customElements.get("friday-local-rights")) customElements.define("friday-local-rights", FridayRights);
