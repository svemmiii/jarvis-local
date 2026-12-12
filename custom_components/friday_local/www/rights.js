/* Native Home Assistant panel. All permission previews and commits are checked server-side. */
const facets = ["area", "device", "platform", "domain", "kind", "labels", "assist", "rights", "assignment"];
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
.cards div,.card{border-radius:12px;padding:14px;background:var(--secondary-background-color,#f0f5f8)}
.cards strong{display:block;font-size:1.24rem;margin-top:8px}
dialog p{white-space:pre-line;line-height:1.55}
dialog{border:1px solid var(--divider-color);border-radius:16px;padding:20px}
dialog button+button{margin-inline-start:8px}
.card span,.card small{flex:1 1 11rem}
@media(max-width:600px){.tabs{display:grid;grid-template-columns:1fr 1fr;gap:3px}.tabs button{font-size:.87rem}.cards{grid-template-columns:repeat(2,minmax(0,1fr))}section label{flex:1 1 125px}.scroll details{max-width:100%}.device-row{flex-wrap:wrap}.device-row button{white-space:normal;overflow-wrap:anywhere}dialog{width:93vw}input[type=search]{width:100%}}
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
    if(!personal.admin){this.rows=[];this.stats={};this.build();return;}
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
    const available = new Set(this.rows.map((row) => row.id));
    this.selected = new Set([...this.selected].filter((id) => available.has(id)));
    this.build();
  }
  shell() {
    const t=this.t, data=this.personal;
    const frame=element("main");
    this.shadowRoot.replaceChildren(element("style",css),frame);
    const top=element("header");
    top.append(element("strong","FRIDAY Local"),element("span",data.name || "Home Assistant"),button(t.refresh,()=>this.refresh().catch(()=>this.problem())));
    const menu=element("nav");
    menu.className="tabs";
    const tabs=data.admin?["overview","catalog","people","families","memory","habits","ai","security","jobs","advanced"]:["overview","people","memory","habits","jobs"];
    if(!tabs.includes(this.tab)) this.tab="overview";
    for (const id of tabs) {
      const b=button(t["tab_"+id],()=>{this.tab=id;this.build();this.shadowRoot.querySelector("h1")?.focus();});
      if(id===this.tab)b.setAttribute("aria-current","page");
      menu.append(b);
    }
    const body=element("article");
    body.append(element("h1",this.tab==="catalog"?t.title:t["tab_"+this.tab]));
    body.firstChild.tabIndex=-1;
    this.live=element("output");
    this.live.setAttribute("role","status");
    frame.append(top,menu,this.live,body);
    return body;
  }
  problem(e) {
    this.live.textContent=e?.code==="conflict"?this.t.stale_view:this.t.error;
  }
  async change(op,args={}) {
    try {
      await this.call("personal",{op,revision:this.personal.version,...args});
      await this.refresh();
      this.live.textContent=this.t.personal_saved;
    } catch(e) {this.problem(e);}
  }
  confirm(text,action) {
    const dialog=element("dialog");
    dialog.append(element("p",text),button(this.t.cancel,()=>dialog.close()),button(this.t.confirm,()=>{dialog.close();action();}));
    this.shadowRoot.append(dialog);
    dialog.onclose=()=>dialog.remove();
    dialog.showModal();
  }
  settingsLink(main) {
    const link=element("a",this.t.ha_settings);
    link.href="/config/integrations/integration/friday_local";
    main.append(link);
  }
  landing(main) {
    const t=this.t,d=this.personal;
    main.append(element("p",t.welcome+" "+(d.name||"Home Assistant")));
    const cards=element("div");
    cards.className="cards";
    const stats=d.admin?[[t.stat_effective_read,this.stats.effective_read],[t.stat_effective_control,this.stats.effective_control],[t.readable_devices,this.stats.readable_devices],[t.controllable_devices,this.stats.controllable_devices],[t.sensors,this.rows.filter(r=>r.effective&&r.domain==="sensor").length],[t.tab_ai,t["status_"+this.stats.model_state]||this.stats.model_state||t.model_off]]:[];
    stats.push([t.tab_memory,d.facts.length],[t.tab_jobs,d.jobs.filter(j=>["active","paused","waiting","arrival"].includes(j.status)).length]);
    for (const [label,value] of stats) {
      const card=element("div");
      card.append(element("small",label),element("strong",String(value??"–")));
      cards.append(card);
    }
    main.append(cards);
    if(d.admin) {
      main.append(element("p",d.policy.everyday?t.policy_on:t.policy_off),button(t.tab_security,()=>{this.tab="security";this.build();}));
      if(this.stats.index_over_limit) main.append(element("p",t.indexlimit));
    }
  }
  memoryView(main) {
    const t=this.t,d=this.personal;
    main.append(element("p",t.memory_hint));
    const prefs=element("section");
    for (const key of ["memory_read","memory_write"]) {
      const input=element("input");
      input.type="checkbox";
      input.checked=d.settings[key];
      input.onchange=()=>{const v=input.checked;input.checked=!v;this.change("preferences",{changes:{[key]:v}});};
      field(prefs,t[key],input);
    }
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
      box.append(element("small",row.text||t.review));
      if(!text.disabled)box.append(button(t.save,()=>this.confirm(text.value,()=>this.change("edit",{key:row.id,value:text.value}))));
      box.append(button(t.erase,()=>this.confirm(t.erase_confirm,()=>this.change("forget",{key:row.id}))));
      main.append(box);
    }
    if(d.admin){
      const inherited=(this.rows||[]).filter(r=>r.custom_alias||r.custom_room||r.role);
      if(inherited.length){
        const group=element("details");group.append(element("summary",t.configured_mappings+" ("+inherited.length+")"),element("p",t.mapping_scope));
        const list=element("div");let count=0;
        const more=button(t.mapping_more,()=>draw());
        const draw=()=>{for(const r of inherited.slice(count,count+25))list.append(button([r.name,r.custom_alias,r.custom_room,r.role?this.roleName(r.role):""].filter(Boolean).join(" · "),()=>this.showDetails(r)));count+=25;more.hidden=count>=inherited.length;};
        draw();group.append(list,more);main.append(group);
      }
      this.settingsLink(main);
      if(this.styleDefaults)this.styleSection(main);
    }
  }
  jobsView(main) {
    const d=this.personal,t=this.t;
    main.append(element("p",t.jobs_hint));
    if(!d.jobs.length)main.append(element("p",t.no_tasks));
    for (const row of d.jobs) {
      const group=element("section");
      group.className="card";
      const remaining=row.remaining==null?"":Math.floor(row.remaining/60)+" min "+row.remaining%60+" s";
      const date=row.due?new Date(row.due*1000).toLocaleString(this.lang):"";
      group.append(element("strong",row.name||t["job_"+row.kind]||row.kind),element("span",[t["job_"+row.status]||row.status,t["feat_"+row.action],date,remaining,t["dest_"+row.destination]].filter(Boolean).join(" · ")));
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
    const settings=element("section");
    for (const key of ["everyday","adopt_existing","wide_read","research_enabled"]) {
      const input=element("input");
      input.type="checkbox";
      input.checked=!!d.policy[key];
      input.onchange=()=>{changes[key]=input.checked;};
      field(settings,t[key],input);
    }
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
        for(const v of chosen)chips.append(button((opts.get(v)||v)+" ×",()=>{chosen.delete(v);changes[key]=[...chosen];draw();}));
      };
      field(group,key==="read_only"?t.personal_read_only:t[key],input);
      group.append(button(t.exclude,()=>{if(input.value){chosen.add(input.value);changes[key]=[...chosen];draw();input.value="";}}),chips);
      draw();
      advanced.append(group);
    };
    add("blocked_users",Object.entries(d.users));
    add("read_only",Object.entries(d.users));
    add("blocked_groups",Object.entries(d.groups));
    add("blocked_functions",d.functions.map(k=>[k,t["feat_"+k]||k]));
    const domains=this.rows.map(r=>[r.domain,r.domain]);
    add("blocked_domains",domains);
    add("no_control",domains);
    add("blocked_devices",this.rows.filter(r=>r.device_id).map(r=>[r.device_id,r.device||r.device_id]));
    main.append(advanced);
    main.append(button(t.policy_preview,async()=>{
      try{
        const snapshot=await this.call("personal",{op:"preview",revision:d.version,changes:{everyday:!!d.policy.everyday,...changes}});
        this.confirm([snapshot.policy.everyday?t.policy_on:t.policy_off,...["added","controls","removed","unchanged","denied","ambiguous","protected"].map(k=>t["count_"+k]+" "+snapshot[k]),t.caution].join("\n"),()=>this.change("commit",{key:snapshot.token}));
      }catch(e){this.problem(e);}
    }));
    this.settingsLink(main);
  }
  build() {
    const t = this.t;
    const main=this.shell();
    if(this.tab==="habits"){
      const t=this.t,h=this.personal.habit_settings||{opt_in:false,excluded:[],categories:[],rows:[]};
      if(this.personal.admin){
        const cats=new Set(h.categories), section=element("section");
        section.append(element("h3",t.habit_categories));
        for(const key of ["arrival","light","duration"]){const c=element("input");c.type="checkbox";c.checked=cats.has(key);c.onchange=()=>c.checked?cats.add(key):cats.delete(key);field(section,t["habit_"+key],c);}
        section.append(button(t.save,()=>this.confirm(t.habit_categories,()=>this.change("habit_policy",{changes:{categories:[...cats]}}))));main.append(section);
      }
      const form=element("section"), consent=element("input"), exclusions=element("input");
      consent.type="checkbox";consent.checked=h.opt_in;exclusions.value=h.excluded.join(", ");
      field(form,t.habit_opt,consent);field(form,t.habit_dates,exclusions);
      form.append(button(t.save,()=>this.change("habit_options",{changes:{opt_in:consent.checked,excluded:exclusions.value.split(",").map(s=>s.trim()).filter(Boolean)}})));
      for(const row of h.rows)form.append(element("p",[row.source,t["habit_"+row.category],row.from,row.until,t.samples+" "+row.samples].join(" · ")));
      form.append(button(t.forget_habits,()=>this.confirm(t.forget_habits,()=>this.change("forget_habits"))));main.append(form);return;
    }
    if(this.tab==="families"){
      const t=this.t, rows=this.personal.relations||[];
      const preview=async changes=>{
        try{
          const result=await this.call("personal",{op:"relation_preview",revision:this.personal.version,changes});
          const row=result.relation;
          const refs=row?[...row.members.map(r=>r.entity||rows.find(x=>x.id===r.group)?.name),row.supply?.entity].filter(Boolean).join(", "):"";
          this.confirm([t["relation_"+changes.type],row?.name,refs,(row?.type==="requires_power"?t.power_side_effect:"")].filter(Boolean).join(" · "),()=>this.change("relation_commit",{key:result.token}));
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
      field(form,t.wait_seconds,delay);form.append(button(t.save,()=>this.change("power_wait",{changes:{seconds:Number(delay.value)}})));
      main.append(form);return;
    }
    if(this.tab==="people"){
      const t=this.t;
      main.append(element("p",this.personal.name),element("p",t.people_hint));
      for(const row of this.personal.devices||[]){
        const card=element("section"), kind=select([["",t.unknown],["phone",t.phone],["tablet",t.tablet]]);
        kind.value=row.kind;
        card.append(element("h3",row.name),element("p",row.person?t.device_person:t.device_companion));
        field(card,t.device_kind,kind);
        const primary=element("input"), notify=element("input");
        primary.type=notify.type="checkbox"; primary.checked=row.primary; notify.checked=row.notify;
        field(card,t.device_primary,primary);field(card,t.device_notify,notify);
        const roles=element("details");roles.append(element("summary",t.device_roles));
        for(const [role,names] of Object.entries(row.roles)) roles.append(element("p",(t["personal_"+role]||role)+" · "+names.join(", ")));
        card.append(roles,button(t.save,()=>this.change("personal_device",{key:row.device,changes:{identity:row.identity,kind:kind.value,primary:primary.checked,notify:notify.checked}})));
        main.append(card);
      }
      if(!this.personal.devices?.length)main.append(element("p",t.no_personal_devices));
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
      main.append(limits);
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
    const model=this.modelConfig;
    if (model) main.append(element("p",[model.local_model||t.model_off, t.warm_limit+" "+model.warm_timeout+" s", t.cold_limit+" "+model.cold_timeout+" s ("+(model.cold?t.enabled_label:t.disabled_label)+")"].join(" · ")));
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
      field(filters, t[key], picker);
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
    field(filters, t.sort, sorting);
    const order = button(this.ascending ? t.asc : t.desc, () => {
      this.ascending = !this.ascending;
      order.textContent = this.ascending ? t.asc : t.desc;
      this.table();
    });
    filters.append(order);
    main.append(filters);
    const bulk = element("section");
    for (const [label, scope, mode] of [
      ["bulk", "all", "read"],
      ["visible", "visible", "read"],
      ["import", "assist", "read"],
      ["revoke", "revoke_all", "revoke"],
    ]) {
      bulk.append(button(t[label], () => this.preview(scope, mode)));
    }
    main.append(bulk);
    const edit = element("section");
    const modes = [
      "read",
      "control",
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
      purposeField.hidden = this.mode.value !== "control";
    };
    this.mode.onchange();
    this.previewSelected = button(t.preview, () => this.preview("selected", this.mode.value));
    edit.append(this.previewSelected);
    main.append(edit, element("small", t.off));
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
    const toggle = button(this.traceEnabled ? t.trace_off : t.trace_on, async () => {
      try {
        const res = await this.call("trace", {enabled: !this.traceEnabled});
        this.traceEnabled = res.enabled;
        toggle.textContent = res.enabled ? t.trace_off : t.trace_on;
        await update();
      } catch { this.warn(); }
    });
    const trace = element("pre");
    const traceStatus=element("p");tools.append(traceStatus);
    const draw = () => {
      traceStatus.textContent=[t.trace_seconds+" "+(this.stats.trace_test_seconds||0),t.trace_dropped+" "+(this.stats.trace_dropped||0)].join(" · ");
      trace.textContent = (this.stats.diagnostic_trace || []).map(x =>
        [x.sequence, t["decision_"+x.intent] || x.intent, x.metric ? (t["topic_"+x.metric] || this.roleName(x.metric)) : "", t["scope_"+x.scope] || x.scope, x.candidates == null ? "" : x.candidates+" "+t.sources, t["result_"+x.result] || x.result, x.duration_ms+" ms", x.model_calls+" "+t.calls,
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
    tools.append(toggle, button(t.refresh, () => update().catch(() => this.warn())), button(t.export_trace, async () => {
      try {
        await update();
        const data = {version:this.stats.version,trace_dropped:this.stats.trace_dropped||0,diagnostic_trace:this.stats.diagnostic_trace || []};
        const url = URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:"application/json"}));
        const link = element("a");
        link.href = url;
        link.download = "friday-local-diagnose.json";
        link.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      } catch { this.warn(); }
    }));
    diag.append(tools,trace);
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
    if(row.origin)d.append(element("p",t["origin_"+row.origin]));
    if(row.abilities){
      d.append(element("p",[row.available?t.online:t.unavailable,...row.abilities.map(k=>t["feat_"+k]||k),...(row.features||[])].join(" · ")));
      for(const [k,v] of Object.entries(row.parameters||{})) d.append(element("small",(t["attr_"+k]||k.replaceAll("_"," "))+" · "+v));
    }
    if(row.ha_limited)d.append(element("p",t.stat_ha_limited));
    if (row.effective !== undefined) d.append(element("p", t.saved_right + " " + t["level"+row.level]+" · "+t.effective_right+" "+t["level"+row.effective]));
    if (row.needs_review) d.append(element("p",t.review));
    const fields = element("section");
    for (const [key,label,value] of [["alias",t.alias,row.custom_alias],["room",t.area,row.custom_room]]) {
      const input = element("input");
      input.maxLength = 64;
      input.value = value || "";
      input.placeholder = t.auto;
      input.disabled = !row.level;
      field(fields,label,input);
      const save = button(t.save, async () => {
        try {
          await this.call("mapping", {entity:row.id,identity:row.identity,field:key,value:input.value});
          d.close();
          await this.refresh();
        } catch { note.textContent = t.error; }
      });
      save.disabled = !row.level;
      fields.append(save);
    }
    const note = element("output");
    d.append(fields,element("small",t.clear_mapping),note,button(t.close_details,close));
    this.shadowRoot.append(d);
    d.addEventListener("close",()=>d.remove(),{once:true});
    d.showModal();
  }
  styleSection(main) {
    const t = this.t;
    const details = element("details");
    const settings = { ...this.styleDefaults };
    const controls = element("section");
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
      field(controls, t[key], input);
      input.oninput = () => {
        settings[key] = key === "formal" ? input.checked : input.value;
        update();
      };
    }
    details.append(element("summary", t.style_preview), element("p", t.sample_desc), controls, sample);
    details.ontoggle = update;
    main.append(details);
  }
  filtered() {
    const needle = this.search.trim().toLocaleLowerCase();
    const sortKey = this.sort === "rights" ? "level" : this.sort;
    return this.rows
      .filter(
        (r) =>
          (!needle ||
            [r.id, r.name, r.device || "", r.platform || "", r.custom_alias || "", ...(r.aliases || [])].some((x) => x.toLocaleLowerCase().includes(needle))) &&
          facets.every(
            (k) =>
              !this.filters[k] ||
              (k === "labels"
                ? r.labels.split(", ").includes(this.filters[k])
                : String(k === "rights" ? r.level : r[k]) === this.filters[k]),
          ),
      )
      .sort(
        (a, b) =>
          (this.ascending ? 1 : -1) *
          String(a[sortKey]).localeCompare(String(b[sortKey]), this.lang, { numeric: true }),
      );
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
      if (option.value === "share_control") option.disabled = !canShareControl;
    }
    if (this.mode.selectedOptions[0]?.disabled) {
      this.mode.value = "read";
      this.mode.onchange();
    }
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
        const appendPage = () => {
          more.remove();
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
              role && this.roleName(role),
              t["level" + (row.effective ?? row.level)],
              row.block_bulk && t.block,
              row.ha_limited && t.stat_ha_limited,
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
          this.openGroups.add(group.key);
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
    if (mode === "control") {
      if (!this.purposePicker.reportValidity()) return;
      args.purpose = this.purposePicker.value;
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
      if (["control", "share_control"].includes(mode) && p.purposes?.length) {
        d.append(element("p", t.purpose + " · " + p.purposes.map((k) => t["purpose_" + k]).join(", ")));
      }
      if (p.sample.length) {
        d.append(element("small", t.sample));
        const ul = element("ul");
        p.sample.forEach((id) => ul.append(element("li", id)));
        d.append(ul);
      }
      const ok = button(t.confirm, async () => {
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
      if (["control", "share_control"].includes(mode)) {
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
