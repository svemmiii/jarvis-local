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
  build() {
    const t = this.t;
    const main = element("main");
    this.shadowRoot.replaceChildren(element("style", css), main);
    main.append(element("h1", t.title));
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
      ...["lighting", "comfort_fan", "decoration"].map((k) => [k, t["purpose_" + k]]),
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
    const draw = () => {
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
    tools.append(toggle, button(t.refresh, () => update().catch(() => this.warn())), button(t.export_trace, async () => {
      try {
        await update();
        const data = {version:this.stats.version, diagnostic_trace:this.stats.diagnostic_trace || []};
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
    if (this.styleDefaults) this.styleSection(main);
    this.table();
    if (this.stats.index_over_limit) this.feedback.textContent = t.indexlimit;
  }
  roleName(role) {
    return this.t["role_"+role] || this.ha.localize?.("component.sensor.entity_component."+role+".name") || role.replaceAll("_"," ");
  }
  showDetails(row) {
    const t = this.t, d = element("dialog"), close = () => d.close();
    d.append(element("h2",row.name), element("small",row.id));
    const details = [row.domain,row.platform,row.device,row.floor,row.kind,row.unit,row.form && (t["form_"+row.form] || row.form)].filter(Boolean);
    d.append(element("p",details.join(" · ")));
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
      decoration: ["switch"],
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
        t["level" + r.level] + (r.bulk ? "" : " · " + t.restricted),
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
